# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Integration Tests (v1.2 Stable).
Validates the complete pipeline cycle: Load -> OCR -> Layout -> Correction -> Reconstruction -> Memory -> Quality Audit.
"""

import unittest
import os
import sys
import shutil
import tempfile
import sqlite3

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from pipeline import DocumentPipeline
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

class TestPipelineIntegration(unittest.TestCase):
    def setUp(self):
        # Create temp folder for test files
        self.test_dir = tempfile.mkdtemp(prefix="ocr_integration_")
        self.mock_pdf = os.path.join(self.test_dir, "test_sample.pdf")
        
        # 1. Draw a mock 1-page PDF using ReportLab
        c = canvas.Canvas(self.mock_pdf, pagesize=letter)
        c.drawString(100, 700, "AlZeini Smart OCR Studio Integration Test.")
        c.drawString(100, 680, "This contains some english text.")
        # Arabic character ranges
        c.drawString(100, 660, "هذا سطر عربي مخصص للفحص البرمجي.")
        c.save()
        
        # 2. Setup mock configurations
        self.config = {
            "ocr": {"dpi": 72, "languages": "ara+eng", "fallback_to_tesseract": True},
            "parallel": {"enabled": False, "workers": 1},
            "llm": {"correct": True, "host": "localhost", "port": 9999, "model": None, "temperature": 0.1}, # Offline LLM
            "cache": {"enabled": True, "dir": os.path.join(self.test_dir, ".cache")},
            "memory": {"enabled": True, "db_name": "document_memory.db"},
            "reconstruction": {"formats": ["md", "html", "docx"], "arabic_font_name": "Helvetica"},
            "logging": {"level": "WARNING", "log_file": os.path.join(self.test_dir, "test.log")}
        }

    def test_complete_pipeline_execution(self):
        """Runs the entire pipeline end-to-end and validates generated artifacts."""
        output_dir = os.path.join(self.test_dir, "test_output")
        
        pipeline = DocumentPipeline(
            input_pdf=self.mock_pdf,
            output_dir=output_dir,
            config=self.config
        )
        
        # Run pipeline, skipping OCR engine calls to rely on native PDF text extraction
        res = pipeline.run(skip_ocr=True)
        
        # 1. Assert overall pipeline status
        self.assertTrue(res["success"])
        self.assertTrue(os.path.exists(output_dir))
        
        # 2. Check generated files
        self.assertTrue(os.path.exists(res["quality_report"]))
        self.assertTrue(os.path.exists(res["searchable_pdf"]))
        
        gen_files = res["generated_files"]
        self.assertIn("md", gen_files)
        self.assertIn("html", gen_files)
        self.assertIn("docx", gen_files)
        
        for fmt, path in gen_files.items():
            self.assertTrue(os.path.exists(path))
            
        # 3. Check SQLite Document Memory Database
        db_path = os.path.join(output_dir, "document_memory.db")
        self.assertTrue(os.path.exists(db_path))
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT book_title, page_num, text FROM document_elements")
        rows = cursor.fetchall()
        conn.close()
        
        # Verify that text blocks were indexed
        self.assertGreater(len(rows), 0)
        self.assertEqual(rows[0][0], "test_sample")
        self.assertEqual(rows[0][1], 1) # Page 1
        
        # 4. Check Cache entries
        cache_ocr_dir = os.path.join(self.config["cache"]["dir"], "ocr")
        self.assertTrue(os.path.exists(cache_ocr_dir))
        self.assertEqual(len(os.listdir(cache_ocr_dir)), 1) # Exactly 1 page layout cached

    def tearDown(self):
        # Clean up temp folder
        shutil.rmtree(self.test_dir, ignore_errors=True)

if __name__ == "__main__":
    unittest.main()
