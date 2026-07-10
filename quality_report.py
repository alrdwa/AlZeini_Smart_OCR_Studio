# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Pipeline Quality Report (v1.2 Stable).
Compiles execution statistics, memory peak, CPU average, and warnings audit in JSON.
"""

import os
import json
import time
import logging
import resource

logger = logging.getLogger("ocr_studio")

class QualityReport:
    def __init__(self, input_file, output_dir):
        self.input_file = input_file
        self.output_dir = output_dir
        self.stats = {
            "input_file": os.path.basename(input_file),
            "pages": 0,
            "processing_time_seconds": 0.0,
            "processing_time_formatted": "00:00:00",
            "memory_peak_mb": 0.0,
            "cpu_average_percent": 0.0,
            "ocr_engine": "none",
            "ocr_success": False,
            "languages_detected": [],
            "images_extracted": 0,
            "tables_extracted": 0,
            "corrected_blocks": 0,
            "cached_layout_pages": 0,
            "cached_llm_pages": 0,
            "failed_pages": 0,
            "warnings": []
        }
        self.start_time = time.time()
        self.detected_languages = set()

    def set_stat(self, key, val):
        """Updates a specific statistic."""
        if key in self.stats:
            self.stats[key] = val

    def increment_stat(self, key, amount=1):
        """Increments a specific statistic."""
        if key in self.stats:
            self.stats[key] += amount

    def add_warning(self, msg):
        """Appends a warning message to the report list."""
        self.stats["warnings"].append(msg)
        logger.warning(msg)

    def add_detected_language(self, lang_name):
        """Records a detected language name (ensures uniqueness)."""
        self.detected_languages.add(lang_name)

    def compile_and_save(self):
        """Compiles final metrics, collects system resource usages, and saves JSON report."""
        end_time = time.time()
        elapsed = max(0.001, end_time - self.start_time)
        
        # Format elapsed time
        hours, rem = divmod(elapsed, 3600)
        minutes, seconds = divmod(rem, 60)
        formatted_time = f"{int(hours):02d}:{int(minutes):02d}:{int(seconds):02d}"
        
        self.stats["processing_time_seconds"] = round(elapsed, 2)
        self.stats["processing_time_formatted"] = formatted_time
        
        # Gather peak memory and CPU time from OS resource usage
        try:
            ru = resource.getrusage(resource.RUSAGE_SELF)
            # ru_maxrss is in Kilobytes on Linux; divide by 1024 to get MB
            self.stats["memory_peak_mb"] = round(ru.ru_maxrss / 1024.0, 1)
            
            # Total CPU time = user space cpu time + kernel space cpu time
            cpu_time = ru.ru_utime + ru.ru_stime
            cpu_percent = (cpu_time / elapsed) * 100.0
            self.stats["cpu_average_percent"] = round(cpu_percent, 1)
        except Exception as e:
            logger.debug(f"Failed to fetch system resource metrics: {e}")
            
        self.stats["languages_detected"] = sorted(list(self.detected_languages))
        
        report_path = os.path.join(self.output_dir, "ocr_quality_report.json")
        try:
            with open(report_path, "w", encoding="utf-8") as f:
                json.dump(self.stats, f, ensure_ascii=False, indent=2)
            logger.info(f"Quality report generated successfully: {os.path.basename(report_path)}")
            return report_path
        except Exception as e:
            logger.error(f"Failed to save quality report: {e}")
            return None
