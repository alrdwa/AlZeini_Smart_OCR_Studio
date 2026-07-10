# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - AI Text Correction Engine (v1.1).
Implements page-level XML block correction for 20x speedup, with logging.
"""

import urllib.request
import urllib.error
import json
import socket
import logging
import re

logger = logging.getLogger("ocr_studio")

class OllamaTextCorrector:
    def __init__(self, host="localhost", port=11434, model_name=None, temperature=0.1):
        self.host = host
        self.port = port
        self.url = f"http://{host}:{port}/api/generate"
        self.model_name = model_name
        self.temperature = temperature
        self.is_available = self._check_connection()
        
        if self.is_available:
            self.installed_models = self._list_models()
            if not self.model_name:
                self.model_name = self._select_best_model()
            logger.info(f"AI Corrector initialized with model: '{self.model_name}'")
        else:
            self.installed_models = []
            logger.warning("Local Ollama server is not running or unreachable. AI Correction will be bypassed.")

    def _check_connection(self):
        """Verifies if the local Ollama server is active and responding."""
        try:
            with socket.create_connection((self.host, self.port), timeout=1.5):
                return True
        except (socket.timeout, ConnectionRefusedError, OSError):
            return False

    def _list_models(self):
        """Lists all installed models on the Ollama instance."""
        try:
            req = urllib.request.Request(f"http://{self.host}:{self.port}/api/tags")
            with urllib.request.urlopen(req, timeout=3.0) as response:
                data = json.loads(response.read().decode('utf-8'))
                return [m['name'] for m in data.get('models', [])]
        except Exception as e:
            logger.warning(f"Could not retrieve Ollama models list: {e}")
            return []

    def _select_best_model(self):
        """Selects the best available model for text correction on EliteBook 820 G1 (CPU)."""
        if not self.installed_models:
            return None
            
        priorities = [
            "gemma3:4b", 
            "qwen2.5-coder:7b", 
            "gemma3", 
            "llama3:8b", 
            "qwen2.5:latest", 
            "qwen2.5", 
            "llama3:latest", 
            "llama3",
            "phi:latest"
        ]
        
        for p in priorities:
            for m in self.installed_models:
                if m.startswith(p):
                    return m
                    
        return self.installed_models[0]

    def correct_page_blocks(self, blocks):
        """Corrects all text blocks of a single page in a single LLM request (XML format)."""
        if not self.is_available or not self.model_name or not blocks:
            return blocks
            
        # Filter and index text blocks
        text_blocks = []
        for idx, block in enumerate(blocks):
            if block["type"] in ["paragraph", "heading"] and block["text"].strip():
                text_blocks.append((idx, block))
                
        if not text_blocks:
            return blocks
            
        # Build XML request payload
        xml_content = ""
        for idx, block in text_blocks:
            # Strip any existing tags to avoid confusion
            clean_val = block['text'].strip().replace("<block", "&lt;block").replace("</block>", "&gt;/block&gt;")
            xml_content += f"<block id={idx}>{clean_val}</block>\n"
            
        prompt = (
            "You are an expert OCR correction assistant.\n"
            "Here is a list of text blocks from a page. Correct spelling, spacing, and character recognition errors (OCR typos) in each block.\n"
            "Rules:\n"
            "1. Correct English typos (e.g. 'Eng1ish' -> 'English', 'rn' -> 'm').\n"
            "2. Correct Arabic typos (e.g. fix broken letters, spacing 'اااسلام' -> 'الإسلام').\n"
            "3. Do NOT translate the text. Keep it in its original language (Arabic, English, or Mixed).\n"
            "4. Do NOT summarize or add explanations. Output ONLY the corrected blocks.\n"
            "5. Return the corrected blocks in the exact same XML format: <block id=X>Corrected text</block>\n\n"
            f"Blocks to correct:\n{xml_content}"
        )
        
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "top_p": 0.9
            }
        }
        
        try:
            req = urllib.request.Request(
                self.url,
                data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            # Higher timeout for page-level generation
            with urllib.request.urlopen(req, timeout=30.0) as response:
                result = json.loads(response.read().decode('utf-8'))
                response_text = result.get('response', '').strip()
                
                # Parse XML blocks from LLM response using regex
                pattern = re.compile(r"<block id=(\d+)[^>]*>(.*?)</block>", re.DOTALL | re.IGNORECASE)
                matches = pattern.findall(response_text)
                
                parsed_indices = set()
                for match_idx_str, corrected_val in matches:
                    b_idx = int(match_idx_str)
                    corrected_text = corrected_val.strip()
                    if 0 <= b_idx < len(blocks):
                        blocks[b_idx]["text"] = corrected_text
                        parsed_indices.add(b_idx)
                        
                # Check for missed blocks and run individual fallback
                missed_count = 0
                for idx, block in text_blocks:
                    if idx not in parsed_indices:
                        logger.debug(f"Block {idx} was missed in XML response. Running individual fallback...")
                        block["text"] = self.correct_text(block["text"])
                        missed_count += 1
                        
                if missed_count > 0:
                    logger.warning(f"Ollama page-level XML parser missed {missed_count} blocks. Individual fallback applied.")
                    
        except urllib.error.URLError as url_err:
            logger.error(f"Ollama server connection error during page correction: {url_err}")
            # Fallback to offline mode (retain original text)
        except Exception as e:
            logger.error(f"Page-level AI Correction failed: {e}. Executing block fallback...")
            # Fallback block-by-block
            for idx, block in text_blocks:
                block["text"] = self.correct_text(block["text"])
                
        return blocks

    def correct_text(self, text, lang="ara+eng"):
        """Fallback method: Corrects a single text block individually."""
        if not self.is_available or not self.model_name:
            return text
            
        if not text.strip() or len(text.strip()) < 4:
            return text
            
        prompt = (
            "You are an expert OCR text correction assistant.\n"
            "Identify and correct spelling, spacing, and letter recognition errors (OCR typos) in the text below.\n"
            "Rules:\n"
            "1. Correct English typos (e.g., 'Eng1ish' -> 'English').\n"
            "2. Correct Arabic typos (e.g., fix broken characters, fix spacing 'اااسلام' -> 'الإسلام').\n"
            "3. Do NOT translate the text. Keep it in its original language.\n"
            "4. Do NOT summarize or add explanations. Output ONLY the corrected text.\n"
            "5. Maintain all paragraph breaks, spacing, and numbers.\n\n"
            f"Text to correct:\n{text}"
        )
        
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "top_p": 0.9
            }
        }
        
        try:
            req = urllib.request.Request(
                self.url,
                data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=12.0) as response:
                result = json.loads(response.read().decode('utf-8'))
                corrected = result.get('response', '').strip()
                if corrected:
                    return corrected
        except Exception as e:
            logger.debug(f"Individual fallback correction failed: {e}")
            
        return text
