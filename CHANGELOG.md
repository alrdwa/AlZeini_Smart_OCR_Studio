# Changelog

All notable changes to the AlZeini Smart OCR Studio project will be documented in this file.

## [1.2.0] - 2026-07-10
### Added
- **Parallel OCR**: Implemented Python `ProcessPoolExecutor` in `ocr_engine.py` for concurrent page rendering and Tesseract processing.
- **SQLite Document Memory**: Added `document_memory.py` leveraging SQLite FTS5 (Full-Text Search) virtual tables to index page headings/paragraphs for search.
- **Resource Auditing**: Implemented CPU average and peak memory (RAM) usage calculations using the OS `resource` module inside `quality_report.py`.
- **Parallel configuration parameters**: Configurable `parallel.enabled` and `parallel.workers` limits in `config.yaml`.
- **Integration Testing**: Created `tests/test_integration.py` running mock PDF generation and end-to-end processing.

## [1.1.0] - 2026-07-10
### Added
- **Page-Level AI Correction**: Consolidated block requests into single page-level Ollama calls using XML `<block id=X>` tagging, reducing round-trips by 20x.
- **Arabic Reshaping & BiDi**: Added tag-aware Arabic character shaper and BiDi reordering to fix RTL text layouts in ReportLab PDFs while keeping formatting tags intact.
- **Preflight Check**: Validation functions for PDF existence, file type, file size, and PyMuPDF structural checks.
- **Logging & tqdm**: Replaced prints with standard python `logging` writing to console and `ocr_studio.log`, and wrapped loops in progress bars.
- **Central Configuration**: Created `config.yaml` to specify default model settings, DPI, and formatting parameters.

## [1.0.0] - 2026-07-09
### Added
- **Core Layout Parser**: Integrated `pdfplumber` character geometry analyzer and PyMuPDF fallback page analyzers.
- **Document Reconstructor**: Implemented layout exports to Markdown (`.md`), HTML (`.html`), Word (`.docx`), and PDF (`.pdf`).
- **Ollama Client**: Block-by-block text post-processor.
