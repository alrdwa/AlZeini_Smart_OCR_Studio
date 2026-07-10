# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Unit Tests for OCREngine.
Uses standard Python unittest framework. Run with: python3 -m unittest discover tests/
"""

import unittest
import os
import sys

# Add parent directory to sys.path to allow imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ocr_engine import OCREngine

class TestOCREngine(unittest.TestCase):
    def setUp(self):
        self.ocr = OCREngine(dpi=150, languages="ara+eng", fallback_to_tesseract=True)

    def test_initialization(self):
        """Checks if the engine initializes its configurations correctly."""
        self.assertEqual(self.ocr.dpi, 150)
        self.assertEqual(self.ocr.languages, "ara+eng")
        self.assertTrue(self.ocr.fallback_to_tesseract)

    def test_binaries_status(self):
        """Checks if binary detection variables are booleans."""
        self.assertIsInstance(self.ocr.has_ocrmypdf, bool)
        self.assertIsInstance(self.ocr.has_tesseract, bool)

if __name__ == "__main__":
    unittest.main()
