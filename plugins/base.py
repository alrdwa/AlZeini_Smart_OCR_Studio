# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Plugin Architecture Base Interfaces.
Provides standard base classes for adding third-party OCR engines, Exporters, and LLM correctors.
"""

from abc import ABC, abstractmethod

class BaseOCRPlugin(ABC):
    """Base interface for custom OCR engines (e.g. PaddleOCR, EasyOCR, Cloud Vision)."""
    
    @property
    @abstractmethod
    def name(self):
        """Returns the unique name of the OCR plugin."""
        pass

    @abstractmethod
    def is_available(self):
        """Checks if the system dependencies for this OCR engine are installed and available."""
        pass

    @abstractmethod
    def run_ocr(self, input_pdf_path, output_pdf_path, languages="ara+eng", dpi=300):
        """
        Executes OCR on the input PDF and writes a searchable PDF.
        Returns:
            bool: True if successful, False otherwise.
        """
        pass


class BaseLLMPlugin(ABC):
    """Base interface for custom text correction LLMs (e.g. OpenRouter, Local llama.cpp, Claude API)."""
    
    @property
    @abstractmethod
    def name(self):
        """Returns the unique name of the LLM corrector plugin."""
        pass

    @abstractmethod
    def is_available(self):
        """Checks if the local or remote API connection is available."""
        pass

    @abstractmethod
    def correct_page_blocks(self, blocks):
        """
        Corrects a list of page layout blocks.
        Returns:
            list: List of corrected layout blocks.
        """
        pass


class BaseExporterPlugin(ABC):
    """Base interface for custom document exporters (e.g. EPUB, LaTeX, Excel sheets)."""
    
    @property
    @abstractmethod
    def format_extension(self):
        """Returns the target file format extension (e.g., 'epub', 'tex')."""
        pass

    @abstractmethod
    def export(self, pages_blocks, output_dir, base_name, config=None):
        """
        Processes page blocks and writes the exported file in the output directory.
        Returns:
            str: Path of the generated file.
        """
        pass
