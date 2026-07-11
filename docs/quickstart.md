# Quick Start Guide

Once the installation steps are complete, you can begin transforming your documents immediately using the `alzeini-ocr` CLI entry point.

---

## 🚀 1. Basic Conversion

Convert a scanned PDF book into fully reconstructed Word, Markdown, HTML, and PDF formats, with AI post-correction enabled:

```bash
alzeini-ocr "/path/to/scanned_book.pdf" --correct
```

*This command renders the pages at 300 DPI, runs parallel Tesseract OCR, detects paragraph layouts and tables, corrects typos using your local Ollama server, builds the outputs, and indexes the text in SQLite.*

---

## ⚡ 2. Speed Run: Digital PDFs

If your PDF already has selectable text (is digital, not scanned), you can bypass the slow OCR rendering step entirely. This processes a 100-page book in seconds:

```bash
alzeini-ocr "/path/to/digital_book.pdf" --skip-ocr --correct
```

---

## 🎯 3. Select Target Formats & Models

To limit exports (e.g. only Word and Markdown) and target a specific Ollama model (e.g. `gemma3:4b`):

```bash
alzeini-ocr "/path/to/book.pdf" --correct --model gemma3:4b --formats docx,md
```

---

## 🚫 4. Disable AI Correction (Fastest)

If you only want text extraction, table alignment, and layout parsing without querying Ollama:

```bash
alzeini-ocr "/path/to/book.pdf" --no-correct
```
