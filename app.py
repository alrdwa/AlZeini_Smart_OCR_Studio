# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - CLI Entry Point (v1.2 Stable).
Parses arguments, initializes logging, and triggers the modular DocumentPipeline.
"""

import sys
import argparse
import logging
import time

import os
import yaml
from pipeline import DocumentPipeline

def setup_logging(log_file="ocr_studio.log", log_level_str="INFO"):
    """Configures system-wide logging to console and file."""
    level = getattr(logging, log_level_str.upper(), logging.INFO)
    
    # Create logger
    logger = logging.getLogger("ocr_studio")
    logger.setLevel(level)
    
    if logger.handlers:
        return logger
        
    formatter = logging.Formatter('[%(asctime)s] %(levelname)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    
    # File handler
    try:
        fh = logging.FileHandler(log_file, encoding='utf-8')
        fh.setFormatter(formatter)
        fh.setLevel(level)
        logger.addHandler(fh)
    except Exception as e:
        print(f"⚠️ Failed to initialize log file: {e}")
        
    # Console handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(formatter)
    ch.setLevel(level)
    logger.addHandler(ch)
    
    return logger

def load_config():
    """Loads configuration settings from config.yaml, falling back to defaults."""
    default_config = {
        "ocr": {"dpi": 300, "languages": "ara+eng", "fallback_to_tesseract": True},
        "llm": {"correct": True, "host": "localhost", "port": 11434, "model": None, "temperature": 0.1},
        "cache": {"enabled": True, "dir": ".cache"},
        "reconstruction": {"formats": ["md", "html", "docx", "pdf"]},
        "logging": {"level": "INFO", "log_file": "ocr_studio.log"}
    }
    
    config_path = "config.yaml"
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                loaded = yaml.safe_load(f)
                if loaded:
                    for section, values in loaded.items():
                        if section in default_config and isinstance(values, dict):
                            default_config[section].update(values)
                        else:
                            default_config[section] = values
        except Exception as e:
            print(f"⚠️ Error parsing config.yaml: {e}. Using defaults.")
    return default_config

def print_banner():
    banner = """
====================================================================
          🌐  AlZeini Smart OCR Studio (v1.2 Stable)  🌐
   AI-Powered local OCR & PDF Layout Reconstruction System
====================================================================
    """
    print(banner)

def parse_args():
    parser = argparse.ArgumentParser(
        description="AlZeini Smart OCR Studio: AI-powered document reconstruction system."
    )
    parser.add_argument("input_pdf", help="Path to the input PDF document.")
    parser.add_argument("-o", "--output-dir", help="Directory to save reconstructed output files.")
    parser.add_argument("--correct", action="store_true", help="Force smart AI correction (overrides config).")
    parser.add_argument("--no-correct", action="store_true", help="Force disable AI correction (overrides config).")
    parser.add_argument("--model", help="Specific local Ollama model to use for correction.")
    parser.add_argument("--formats", help="Comma-separated export formats (md,html,docx,pdf).")
    parser.add_argument("--skip-ocr", action="store_true", help="Skip Tesseract/OCRmyPDF preprocessing.")
    return parser.parse_args()

def main():
    config = load_config()
    
    # Initialize logger
    log_conf = config.get("logging", {})
    logger = setup_logging(
        log_file=log_conf.get("log_file", "ocr_studio.log"),
        log_level_str=log_conf.get("level", "INFO")
    )
    
    print_banner()
    args = parse_args()
    
    start_time = time.time()
    
    # Determine correction override
    force_correct = None
    if args.correct:
        force_correct = True
    elif args.no_correct:
        force_correct = False
        
    # Execute Pipeline
    pipeline = DocumentPipeline(
        input_pdf=args.input_pdf,
        output_dir=args.output_dir,
        config=config
    )
    
    result = pipeline.run(
        skip_ocr=args.skip_ocr,
        force_correct=force_correct,
        model_override=args.model,
        formats_override=args.formats
    )
    
    elapsed = time.time() - start_time
    
    if result.get("success"):
        logger.info("====================================================================")
        logger.info("🎉 Processing Completed Successfully!")
        logger.info(f"⏱️ Total time elapsed: {elapsed:.2f} seconds")
        logger.info(f"📁 Output files located in: {pipeline.output_dir}")
        logger.info(f"📊 Quality Audit Report: {result['quality_report']}")
        logger.info("====================================================================\n")
    else:
        logger.error(f"❌ Processing aborted due to failure: {result.get('error')}")
        sys.exit(1)

if __name__ == "__main__":
    main()
