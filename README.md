# AlZeini Smart OCR Studio

<p align="center">
  <img src="assets/logo.png" alt="AlZeini Smart OCR Studio Logo" width="220px"/>
</p>

<p align="center">
  <b>AI-Powered local OCR & PDF Layout Reconstruction System</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue" alt="Python Version"/>
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License"/>
  <img src="https://img.shields.io/badge/Ubuntu-22.04%20%7C%2024.04-orange" alt="Ubuntu Support"/>
  <img src="https://img.shields.io/badge/Open%20Source-Yes-success" alt="Open Source Status"/>
</p>

---

AlZeini Smart OCR Studio is a local-first, professional open-source OCR and layout reconstruction engine designed to convert scanned PDFs and images into fully editable, reconstructed documents (Markdown, HTML, Word DOCX, and PDF) with structural styling, tables, and images preserved.

It is optimized to run locally on CPU-only machines (such as the **HP EliteBook 820 G1** running **Ubuntu 24.04**) using Tesseract OCR, PyMuPDF, and local AI (Gemma/Llama) via Ollama for post-processing and text correction.

---

## 🌟 Key Features

* **Parallel OCR Engine**: Processes page-level OCR concurrently using multi-processing thread workers, accelerating conversions by 2x to 3x.
* **Arabic & English Support**: Robust character recognition with full Unicode Arabic text shaping and bi-directional text reordering (BiDi).
* **AI-Assisted Typo Correction**: Page-level XML-tag grouped API requests (20x faster) to Ollama local LLMs (e.g. `gemma3:4b` or `qwen2.5-coder:7b`) to fix OCR scanning typos.
* **Document Layout Analyzer**: Identifies paragraphs, titles, tables, and images, and extracts them with coordinates, preventing text duplication.
* **Structured Document Memory**: Automatic SQLite FTS5 (Full-Text Search) virtual table indexing of extracted text, enabling local semantic-like searches.
* **Offline Fallbacks**: Graceful fallback execution when Ollama is offline or `ocrmypdf` is missing, ensuring no process interruption.
* **Multi-Format Reconstructor**: Rebuilds documents into Markdown (`.md`), HTML (`.html`), Word (`.docx` with RTL paragraphs), and PDF (`.pdf` using ReportLab and Amiri fonts).
* **Resource Auditing (Quality Report)**: Generates a JSON audit report of time elapsed, memory peaks, CPU averages, and layout statistics.

---

## 🛠️ Installation & Setup

1. **Install System Dependencies** (Ubuntu):
   ```bash
   sudo apt update
   sudo apt install -y tesseract-ocr tesseract-ocr-ara tesseract-ocr-eng ocrmypdf
   ```
2. **Install Python Packages**:
   ```bash
   pip install .
   ```

---

## 🚀 Quick Start

Run a complete document layout reconstruction with AI-assisted post-correction:
```bash
# Command line execution
alzeini-ocr input.pdf --correct

# For digital PDFs with pre-existing text layers (skips slow image rendering)
alzeini-ocr input.pdf --skip-ocr --correct
```

You can customize hosts, default models, DPI resolution, and cache directories in **[config.yaml](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/config.yaml)**.

---

## 📐 Pipeline Architecture

```
                 PDF Input
                     │
         [ Stage 1: Preflight Check ]
                     │
           [ Stage 2: Parallel OCR ]  ◄── Tesseract Multiprocessing / OCRmyPDF
                     │
          [ Stage 3: Layout Analysis ] ◄── pdfplumber Character Grids
                     │
          [ Stage 4: AI Correction ]  ◄── Local Ollama (Gemma) via XML Page Tags
                     │
         [ Stage 5: Document Memory ] ◄── Local SQLite FTS5 Indexing
                     │
         [ Stage 6: Reconstruction ]  ➔➔➔ Exports to: DOCX, MD, HTML, Rebuilt PDF
```

---

## 📈 Roadmap

### v1.3 (Upcoming Releases)
- **EPUB & LaTeX Exporters**: Expand reconstruction outputs.
- **PDF Comparison Engine**: Visual structural similarity scoring between old and new PDFs.
- **OCR Confidence Heatmap**: Graphical highlighting of low-confidence pages.

### v2.0 (Intelligent Document Platform)
- **Desktop Graphical Interface (GUI)**: Rich PySide6 window application.
- **FastAPI Web Integration**: Expose pipeline execution via endpoints.
- **Semantic Knowledge Layer**: Vector embeddings (nomic-embed-text) for cross-book Q&A.

---

## 🤝 Contributing

Contributions are welcome! Please review **[CONTRIBUTING.md](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/CONTRIBUTING.md)** and follow the **[CODE_OF_CONDUCT.md](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/CODE_OF_CONDUCT.md)** guidelines.

To run automated unit and integration tests:
```bash
python3 -m unittest discover tests/
```

---

## 📄 License

This project is licensed under the MIT License - see the **[LICENSE](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/LICENSE)** file for details.
