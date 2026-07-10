# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Modular Document Processing Pipeline (v1.2 Stable).
Orchestrates loading, preflight, OCR, layout extraction, correction, reconstruction, and memory.
"""

import os
import shutil
import logging
from tqdm import tqdm
import fitz  # PyMuPDF

from ocr_engine import OCREngine
from layout_analyzer import LayoutAnalyzer
from text_corrector import OllamaTextCorrector
from document_reconstructor import DocumentReconstructor
from cache_manager import CacheManager
from quality_report import QualityReport
from document_memory import DocumentMemory

logger = logging.getLogger("ocr_studio")

class DocumentPipeline:
    def __init__(self, input_pdf, output_dir=None, config=None):
        self.input_path = os.path.abspath(input_pdf)
        self.config = config or {}
        
        # Setup directories
        self.base_name = os.path.splitext(os.path.basename(self.input_path))[0]
        if output_dir:
            self.output_dir = os.path.abspath(output_dir)
        else:
            self.output_dir = os.path.join(os.path.dirname(self.input_path), f"{self.base_name}_Reconstructed")
            
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Initialize Quality Report
        self.report = QualityReport(self.input_path, self.output_dir)
        
        # Initialize Cache Manager
        cache_conf = self.config.get("cache", {})
        self.cache = CacheManager(
            cache_dir=cache_conf.get("dir", ".cache"),
            enabled=cache_conf.get("enabled", True)
        )
        self.pdf_hash = self.cache.get_file_hash(self.input_path)
        
        logger.info(f"Pipeline initialized for file: {self.base_name}")
        logger.info(f"Output Directory: {self.output_dir}")
        logger.info(f"MD5 File Checksum: {self.pdf_hash}")

    def run(self, skip_ocr=False, force_correct=None, model_override=None, formats_override=None):
        """Executes the complete pipeline stages sequentially."""
        try:
            # Stage 1: Preflight Check
            page_count = self._stage_preflight()
            self.report.set_stat("pages", page_count)
            
            # Stage 2: OCR Searchability
            searchable_pdf = self._stage_ocr(skip_ocr)
            
            # Stage 3 & 4: Layout & AI Correction Page Loop
            all_pages_blocks = self._stage_layout_and_correction(searchable_pdf, page_count, force_correct, model_override)
            
            # Stage 5: Document Reconstruction
            generated_files = self._stage_reconstruction(all_pages_blocks, formats_override)
            
            # Stage 6: SQLite Document Memory Indexing
            self._stage_document_memory(all_pages_blocks)
            
            # Stage 7: Quality Audit Report Compilation
            report_path = self.report.compile_and_save()
            
            return {
                "success": True,
                "searchable_pdf": searchable_pdf,
                "generated_files": generated_files,
                "quality_report": report_path
            }
            
        except Exception as e:
            logger.error(f"Pipeline execution aborted due to critical failure: {e}")
            self.report.add_warning(f"Critical execution error: {e}")
            self.report.set_stat("failed_pages", self.report.stats["pages"])
            self.report.compile_and_save()
            return {"success": False, "error": str(e)}

    def _stage_preflight(self):
        """Preflight Stage: Checks file existence, dimensions, structure and corruption."""
        logger.info("--- Stage 1: Preflight Validation ---")
        
        if not os.path.exists(self.input_path):
            raise FileNotFoundError(f"PDF file not found: {self.input_path}")
            
        if not os.path.isfile(self.input_path):
            raise ValueError(f"Target path is not a file: {self.input_path}")
            
        if not self.input_path.lower().endswith(".pdf"):
            raise ValueError("Unsupported document format. Input must be a PDF.")
            
        if os.path.getsize(self.input_path) == 0:
            raise ValueError("Input file is empty (0 bytes).")
            
        try:
            doc = fitz.open(self.input_path)
            page_count = len(doc)
            doc.close()
            
            if page_count == 0:
                raise ValueError("PDF contains no readable pages.")
                
            logger.info("   Preflight validation passed successfully.")
            return page_count
        except Exception as e:
            raise ValueError(f"Target PDF file is corrupt or unreadable: {e}")

    def _stage_ocr(self, skip_ocr):
        """OCR Stage: Preprocesses files for searchability layer (using parallel workers)."""
        logger.info("--- Stage 2: OCR Searchability ---")
        searchable_pdf = os.path.join(self.output_dir, f"{self.base_name}_searchable.pdf")
        
        if skip_ocr:
            logger.info("   OCR preprocessing bypassed by command argument. Copying input PDF...")
            shutil.copy(self.input_path, searchable_pdf)
            self.report.set_stat("ocr_engine", "bypassed")
            self.report.set_stat("ocr_success", True)
        else:
            ocr_conf = self.config.get("ocr", {})
            self.report.set_stat("languages", ocr_conf.get("languages", "ara+eng").split("+"))
            
            ocr = OCREngine(
                dpi=ocr_conf.get("dpi", 300),
                languages=ocr_conf.get("languages", "ara+eng"),
                fallback_to_tesseract=ocr_conf.get("fallback_to_tesseract", True),
                config=self.config
            )
            
            success, engine_name = ocr.make_pdf_searchable(self.input_path, searchable_pdf)
            self.report.set_stat("ocr_engine", engine_name)
            self.report.set_stat("ocr_success", success)
            
            if not success:
                self.report.add_warning("OCR searchability engine failed on one or more pages.")
            
        return searchable_pdf

    def _stage_layout_and_correction(self, searchable_pdf, page_count, force_correct, model_override):
        """Layout & Correction Stage: Extracts structures page-by-page, queries Ollama, caches hits."""
        logger.info("--- Stage 3 & 4: Page Layout & AI Correction Loop ---")
        
        analyzer = LayoutAnalyzer(self.output_dir)
        
        llm_conf = self.config.get("llm", {})
        enable_correct = force_correct if force_correct is not None else llm_conf.get("correct", True)
        
        corrector = None
        model_name = "bypass"
        
        if enable_correct:
            model_name = model_override or llm_conf.get("model")
            corrector = OllamaTextCorrector(
                host=llm_conf.get("host", "localhost"),
                port=llm_conf.get("port", 11434),
                model_name=model_name,
                temperature=llm_conf.get("temperature", 0.1)
            )
            model_name = corrector.model_name if corrector.is_available else "bypass"
            
            if not corrector.is_available:
                self.report.add_warning("Local Ollama corrector server is offline. AI text correction bypassed.")
            
        all_pages_blocks = []
        
        doc_fitz = fitz.open(searchable_pdf)
        
        try:
            import pdfplumber
            with pdfplumber.open(searchable_pdf) as plumber_doc:
                for page_idx in tqdm(range(page_count), desc="Processing Layout & AI", unit="page"):
                    page_num = page_idx + 1
                    page_blocks = None
                    
                    # 1. Try to load corrected LLM cache (Resume checkpoint)
                    if enable_correct and corrector and corrector.is_available:
                        page_blocks = self.cache.get_corrected_cache(self.pdf_hash, page_num, model_name)
                        if page_blocks:
                            self.report.increment_stat("cached_llm_pages")
                            # Extract statistics from cached data
                            for block in page_blocks:
                                if block["type"] == "image":
                                    self.report.increment_stat("images_extracted")
                                elif block["type"] == "table":
                                    self.report.increment_stat("tables_extracted")
                                if block.get("text") and block["type"] in ["paragraph", "heading"]:
                                    self.report.increment_stat("corrected_blocks")
                                    # Language detection
                                    self._detect_languages_in_text(block["text"])
                                    
                    # 2. Try to load raw Layout Cache
                    if not page_blocks:
                        page_blocks = self.cache.get_layout_cache(self.pdf_hash, page_num)
                        if page_blocks:
                            self.report.increment_stat("cached_layout_pages")
                        else:
                            # 3. Cache Miss: Perform raw layout extraction
                            try:
                                page_plumber = plumber_doc.pages[page_idx]
                                page_fitz = doc_fitz[page_idx]
                                page_blocks = analyzer._analyze_page(page_idx, page_plumber, page_fitz)
                                self.cache.save_layout_cache(self.pdf_hash, page_num, page_blocks)
                            except Exception as parse_err:
                                logger.error(f"Error parsing page {page_num}: {parse_err}")
                                self.report.add_warning(f"Layout parsing failed on page {page_num}: {parse_err}")
                                self.report.increment_stat("failed_pages")
                                page_blocks = []
                                
                        # Increment stats and detect languages
                        for block in page_blocks:
                            if block["type"] == "image":
                                self.report.increment_stat("images_extracted")
                            elif block["type"] == "table":
                                self.report.increment_stat("tables_extracted")
                            elif block["type"] in ["paragraph", "heading"] and block.get("text"):
                                self._detect_languages_in_text(block["text"])
                                
                        # 4. Perform LLM correction if enabled
                        if enable_correct and corrector and corrector.is_available and page_blocks:
                            original_texts = {idx: b["text"] for idx, b in enumerate(page_blocks) if b["type"] in ["paragraph", "heading"]}
                            
                            page_blocks = corrector.correct_page_blocks(page_blocks)
                            self.cache.save_corrected_cache(self.pdf_hash, page_num, model_name, page_blocks)
                            
                            # Count corrected blocks (modified text) and detect languages on corrected text
                            for idx, block in enumerate(page_blocks):
                                if idx in original_texts:
                                    if block["text"] != original_texts[idx]:
                                        self.report.increment_stat("corrected_blocks")
                                    self._detect_languages_in_text(block["text"])
                                    
                    all_pages_blocks.append(page_blocks)
        finally:
            doc_fitz.close()
            
        return all_pages_blocks

    def _detect_languages_in_text(self, text):
        """Analyzes character contents to log detected languages."""
        if not text:
            return
            
        # Detect Arabic characters range
        if any(ord(char) in range(0x0600, 0x06FF) for char in text):
            self.report.add_detected_language("Arabic")
            
        # Detect standard English characters range
        if any(char.isalpha() and ord(char) < 128 for char in text):
            self.report.add_detected_language("English")

    def _stage_reconstruction(self, pages_blocks, formats_override):
        """Reconstruction Stage: Builds Markdown, HTML, Word, and PDF files."""
        logger.info("--- Stage 5: Document Reconstruction ---")
        
        recon_conf = self.config.get("reconstruction", {})
        formats_str = formats_override or ",".join(recon_conf.get("formats", ["md", "html", "docx", "pdf"]))
        formats_list = [f.strip().lower() for f in formats_str.split(",")]
        
        reconstructor = DocumentReconstructor(self.output_dir, config=self.config)
        generated_files = reconstructor.reconstruct(pages_blocks, self.base_name, formats=formats_list)
        
        return generated_files

    def _stage_document_memory(self, pages_blocks):
        """Document Memory Stage: Stores parsed text blocks into local SQLite FTS5 database."""
        mem_conf = self.config.get("memory", {})
        if not mem_conf.get("enabled", True):
            logger.info("--- Stage 6: SQLite Document Memory bypassed ---")
            return
            
        logger.info("--- Stage 6: SQLite Document Memory Indexing ---")
        db_name = mem_conf.get("db_name", "document_memory.db")
        db_path = os.path.join(self.output_dir, db_name)
        
        db = DocumentMemory(db_path)
        db.index_document(self.pdf_hash, self.base_name, pages_blocks)
