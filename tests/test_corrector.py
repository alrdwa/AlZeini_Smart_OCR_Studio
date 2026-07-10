# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Unit Tests for OllamaTextCorrector.
"""

import unittest
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from text_corrector import OllamaTextCorrector

class TestTextCorrector(unittest.TestCase):
    def setUp(self):
        # Instantiate with invalid port to ensure offline/fallback mode is triggered safely
        self.corrector = OllamaTextCorrector(host="localhost", port=9999, model_name="dummy_model", temperature=0.1)

    def test_offline_mode_safeguards(self):
        """Verifies that the corrector behaves gracefully in offline mode (no connection)."""
        self.assertFalse(self.corrector.is_available)
        self.assertEqual(len(self.corrector.installed_models), 0)
        
        # Test that correction returns original text directly on connection failure
        test_txt = "Eng1ish text with typos."
        corrected = self.corrector.correct_text(test_txt)
        self.assertEqual(corrected, test_txt)

if __name__ == "__main__":
    unittest.main()
