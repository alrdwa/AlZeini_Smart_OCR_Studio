# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Cache & Checkpoint Manager.
Handles page-level caching of layout analysis and LLM corrected blocks
to allow resuming operations and avoid re-processing unmodified files.
"""

import os
import json
import hashlib
import logging

logger = logging.getLogger("ocr_studio")

class CacheManager:
    def __init__(self, cache_dir=".cache", enabled=True):
        self.enabled = enabled
        self.cache_dir = cache_dir
        self.ocr_dir = os.path.join(cache_dir, "ocr")
        self.llm_dir = os.path.join(cache_dir, "llm")
        
        if self.enabled:
            os.makedirs(self.ocr_dir, exist_ok=True)
            os.makedirs(self.llm_dir, exist_ok=True)

    def get_file_hash(self, file_path):
        """Calculates MD5 hash of the file to act as a unique identifier."""
        hasher = hashlib.md5()
        try:
            with open(file_path, 'rb') as f:
                buf = f.read(65536)
                while len(buf) > 0:
                    hasher.update(buf)
                    buf = f.read(65536)
            return hasher.hexdigest()
        except Exception as e:
            logger.error(f"Error calculating file hash: {e}")
            return "unknown_file_hash"

    def get_layout_cache(self, file_hash, page_num):
        """Retrieves page layout blocks from cache if available."""
        if not self.enabled:
            return None
            
        cache_file = os.path.join(self.ocr_dir, f"{file_hash}_p{page_num}.json")
        if os.path.exists(cache_file):
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    logger.debug(f"Loaded layout cache for page {page_num}")
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to read layout cache file: {e}")
        return None

    def save_layout_cache(self, file_hash, page_num, blocks):
        """Saves page layout blocks to cache."""
        if not self.enabled:
            return
            
        cache_file = os.path.join(self.ocr_dir, f"{file_hash}_p{page_num}.json")
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(blocks, f, ensure_ascii=False, indent=2)
                logger.debug(f"Saved layout cache for page {page_num}")
        except Exception as e:
            logger.warning(f"Failed to write layout cache file: {e}")

    def get_corrected_cache(self, file_hash, page_num, model_name):
        """Retrieves LLM corrected page blocks from cache if available."""
        if not self.enabled:
            return None
            
        # Clean model name to avoid invalid characters in filename
        clean_model = model_name.replace(":", "_").replace("/", "_")
        cache_file = os.path.join(self.llm_dir, f"{file_hash}_p{page_num}_{clean_model}.json")
        
        if os.path.exists(cache_file):
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    logger.debug(f"Loaded corrected text cache for page {page_num}")
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to read corrected cache file: {e}")
        return None

    def save_corrected_cache(self, file_hash, page_num, model_name, blocks):
        """Saves LLM corrected page blocks to cache."""
        if not self.enabled:
            return
            
        clean_model = model_name.replace(":", "_").replace("/", "_")
        cache_file = os.path.join(self.llm_dir, f"{file_hash}_p{page_num}_{clean_model}.json")
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(blocks, f, ensure_ascii=False, indent=2)
                logger.debug(f"Saved corrected text cache for page {page_num}")
        except Exception as e:
            logger.warning(f"Failed to write corrected cache file: {e}")
