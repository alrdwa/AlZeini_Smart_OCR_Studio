# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Core OCR Engine (v1.2 Stable).
Orchestrates OCRmyPDF and Parallel Tesseract OCR using config parameters.
"""

import os
import subprocess
import shutil
import tempfile
import logging
from concurrent.futures import ProcessPoolExecutor
from tqdm import tqdm
import fitz  # PyMuPDF

logger = logging.getLogger("ocr_studio")

def _ocr_single_page(args):
    """Module-level worker function to render and OCR a single page of a PDF in parallel."""
    pdf_path, page_idx, dpi, languages, temp_dir = args
    page_num = page_idx + 1
    
    try:
        # Open document locally in this process
        doc = fitz.open(pdf_path)
        page = doc[page_idx]
        
        # 1. Render page to high-DPI image
        pix = page.get_pixmap(dpi=dpi)
        img_path = os.path.join(temp_dir, f"page_{page_num}.png")
        pix.save(img_path)
        
        # 2. Run Tesseract to generate a single-page searchable PDF
        out_prefix = os.path.join(temp_dir, f"page_{page_num}_searchable")
        cmd = [
            "tesseract",
            img_path,
            out_prefix,
            "-l", languages,
            "pdf"
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        doc.close()
        
        return f"{out_prefix}.pdf"
    except Exception as e:
        logger.error(f"Failed to process OCR for page {page_num}: {e}")
        return None

class OCREngine:
    def __init__(self, dpi=300, languages="ara+eng", fallback_to_tesseract=True, config=None):
        self.config = config or {}
        
        # Parse configurations
        ocr_conf = self.config.get("ocr", {})
        self.dpi = ocr_conf.get("dpi", dpi)
        self.languages = ocr_conf.get("languages", languages)
        self.fallback_to_tesseract = ocr_conf.get("fallback_to_tesseract", fallback_to_tesseract)
        
        self.parallel_conf = self.config.get("parallel", {"enabled": True, "workers": "auto"})
        
        self.has_ocrmypdf = shutil.which("ocrmypdf") is not None
        self.has_tesseract = shutil.which("tesseract") is not None
        
        logger.info("Scanning OCR system dependencies:")
        logger.info(f"   OCRmyPDF:  {'✅ Installed' if self.has_ocrmypdf else '❌ Not Found'}")
        logger.info(f"   Tesseract: {'✅ Installed' if self.has_tesseract else '❌ Not Found'}")
        
        if not self.has_tesseract and not self.has_ocrmypdf:
            logger.warning("No system OCR engine found. Text extraction will be limited to pre-existing selectable text layers.")

    def make_pdf_searchable(self, input_pdf, output_pdf):
        """Processes scanned PDF to clean up, deskew, and add searchable text layer."""
        if not os.path.exists(input_pdf):
            raise FileNotFoundError(f"Input PDF not found: {input_pdf}")
            
        logger.info(f"⚙️ Running searchability phase on '{os.path.basename(input_pdf)}'...")
        
        # Scenario A: OCRmyPDF is installed (Best quality)
        if self.has_ocrmypdf:
            try:
                logger.info("Executing OCRmyPDF pipeline...")
                cmd = [
                    "ocrmypdf",
                    "-l", self.languages,
                    "--deskew",
                    "--rotate-pages",
                    "--clean",
                    "--optimize", "2",
                    input_pdf,
                    output_pdf
                ]
                subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                logger.info(f"Searchable PDF created successfully via OCRmyPDF: {output_pdf}")
                return True, "ocrmypdf"
            except subprocess.CalledProcessError as e:
                err_msg = e.stderr.decode('utf-8', errors='ignore')
                logger.error(f"OCRmyPDF failed: {err_msg}. Trying Tesseract fallback...")
            except FileNotFoundError:
                logger.error("OCRmyPDF binary vanished during execution. Trying Tesseract fallback...")
                
        # Scenario B: OCRmyPDF is missing/failed, but Tesseract is available
        if self.has_tesseract and self.fallback_to_tesseract:
            try:
                logger.info("Executing Tesseract fallback pipeline...")
                success = self._run_tesseract_pdf_fallback(input_pdf, output_pdf)
                return success, "tesseract"
            except Exception as ex:
                logger.error(f"Tesseract fallback pipeline failed: {ex}")
                
        # Scenario C: No OCR tools succeeded
        logger.warning("No OCR tools succeeded. Copying input PDF directly.")
        shutil.copy(input_pdf, output_pdf)
        return False, "none"

    def _run_tesseract_pdf_fallback(self, input_pdf, output_pdf):
        """Converts scanned pages to images, runs Tesseract, and merges page PDFs."""
        doc = fitz.open(input_pdf)
        num_pages = len(doc)
        doc.close() # Close in parent thread, workers will open independently
        
        temp_dir = tempfile.mkdtemp(prefix="geea_ocr_")
        
        failed_pages = 0
        page_pdf_paths = []
        
        # Check if parallel OCR is enabled in config
        is_parallel_enabled = self.parallel_conf.get("enabled", True)
        
        try:
            if is_parallel_enabled:
                # Determine workers count
                workers_cfg = self.parallel_conf.get("workers", "auto")
                if workers_cfg == "auto":
                    max_workers = max(1, (os.cpu_count() or 2) - 1)
                else:
                    try:
                        max_workers = max(1, int(workers_cfg))
                    except ValueError:
                        max_workers = max(1, (os.cpu_count() or 2) - 1)
                        
                logger.info(f"Launching parallel Tesseract fallback utilizing {max_workers} processes (rendering at {self.dpi} DPI)...")
                
                worker_args = [
                    (input_pdf, page_idx, self.dpi, self.languages, temp_dir) 
                    for page_idx in range(num_pages)
                ]
                
                with ProcessPoolExecutor(max_workers=max_workers) as executor:
                    results = list(tqdm(
                        executor.map(_ocr_single_page, worker_args),
                        total=num_pages,
                        desc="OCR Pages",
                        unit="page"
                    ))
                    
                    for res in results:
                        if res:
                            page_pdf_paths.append(res)
                        else:
                            failed_pages += 1
            else:
                # Sequential processing
                logger.info(f"Parallel OCR disabled. Running sequential Tesseract OCR (rendering at {self.dpi} DPI)...")
                for page_idx in tqdm(range(num_pages), desc="OCR Pages", unit="page"):
                    res = _ocr_single_page((input_pdf, page_idx, self.dpi, self.languages, temp_dir))
                    if res:
                        page_pdf_paths.append(res)
                    else:
                        failed_pages += 1
                        
            if failed_pages > 0:
                logger.warning(f"OCR completed with {failed_pages} page failure(s).")
                
            # Merge all single-page searchable PDFs into one document
            logger.info("Merging searchable page PDFs...")
            merged_doc = fitz.open()
            for page_pdf in page_pdf_paths:
                if os.path.exists(page_pdf):
                    page_doc = fitz.open(page_pdf)
                    merged_doc.insert_pdf(page_doc)
                    page_doc.close()
                    
            merged_doc.save(output_pdf)
            merged_doc.close()
            logger.info(f"Searchable PDF compiled successfully: {output_pdf}")
            return failed_pages == 0
            
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
