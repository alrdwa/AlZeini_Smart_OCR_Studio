# AlZeini Smart OCR Studio

Welcome to **AlZeini Smart OCR Studio**—a local-first, professional open-source OCR and layout reconstruction engine designed to convert scanned PDFs and images into fully editable, reconstructed documents.

<p align="center">
  <img src="assets/logo.png" alt="AlZeini Smart OCR Studio Logo" width="220px"/>
</p>

## Why AlZeini Smart OCR Studio?

Traditional OCR tools only extract plain, unformatted text blocks. AlZeini Smart OCR Studio bridges the gap between raw optical character recognition and high-fidelity document production. It preserves formatting layouts, detects tables, extracts embedded images, cleans up scans, and writes styled outputs.

---

## Key Capabilities

* **Concurrent Execution**: Page-level OCR processing using parallel worker processes, reducing execution times by up to 3x.
* **Arabic & English Reshaping**: Advanced Unicode character reshaping and bi-directional layout ordering (BiDi) to format Arabic and bilingual text.
* **Local AI Post-Processing**: Page-level XML-tag API requests to Ollama local LLMs (e.g. Gemma or Qwen) to correct scanning errors deterministically.
* **Structured Document Memory**: Automatic SQLite FTS5 (Full-Text Search) virtual table indexing of extracted text, enabling instant local keyword searches.
* **Offline Safeguards**: Graceful fallback execution when Ollama is offline or system binaries are missing.

---

## Document Flow Lifecycle

1. **Preflight**: Validates the input PDF size, pages, and corruption status.
2. **OCR Preprocessing**: Adds a searchable text layer to scanned pages.
3. **Layout Analysis**: Groups lines of characters into paragraph geometries and tables.
4. **AI Text Correction**: Sends page blocks to Ollama local LLMs to repair OCR typos.
5. **Document Memory Indexing**: Indexes headings and paragraphs in SQLite FTS5.
6. **Multi-Format Reconstruction**: Generates DOCX, Markdown, HTML, and rebuilt PDFs.
