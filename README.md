# 🌐 AlZeini Smart OCR Studio (v1.0)
### AI-Powered local OCR & PDF Layout Reconstruction System

AlZeini Smart OCR Studio is a local-first document production system designed to convert scanned PDFs and images into fully editable, reconstructed documents (Markdown, HTML, Word DOCX, and PDF) with structural styling, tables, and images preserved. 

It is optimized to run locally on CPU-only machines (such as the **HP EliteBook 820 G1** running **Ubuntu 24.04**) using Tesseract OCR, PyMuPDF, and lightweight local LLMs via Ollama (e.g. `gemma3:4b` or `qwen2.5-coder:7b`).

---

## 🛠️ System Prerequisites

To use this studio, install the system-level OCR binaries on Ubuntu:

```bash
# 1. Update package list
sudo apt update

# 2. Install Tesseract OCR and English/Arabic models
sudo apt install -y tesseract-ocr tesseract-ocr-ara tesseract-ocr-eng

# 3. (Optional but recommended) Install OCRmyPDF for professional cleaning
sudo apt install -y ocrmypdf
```

*Note: If `ocrmypdf` is missing, the studio will automatically trigger a custom fallback pipeline using PyMuPDF and Tesseract to generate searchable PDF pages and merge them.*

---

## 🚀 Installation & Quick Start

1. **Clone or Navigate to the folder**:
   ```bash
   cd "/home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio"
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Ollama models** (ensure Ollama is running):
   ```bash
   ollama list
   ```
   *The correction module automatically detects and selects the best model, preferring `gemma3:4b` or `qwen2.5-coder:7b` for CPU performance.*

---

## 💻 How to Run

Execute the main CLI orchestrator `app.py`:

```bash
# Basic run (extract layout and generate MD, HTML, DOCX, and PDF)
python3 app.py input.pdf

# Run with local AI text correction (OCR error cleanup)
python3 app.py input.pdf --correct

# Run with a specific Ollama model and choose export formats
python3 app.py input.pdf --correct --model gemma3:4b --formats md,docx
```

---

## 🗂️ Project Architecture

* **[ocr_engine.py](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/ocr_engine.py)**: Orchestrates the deskew, clean, and OCR process. Provides custom PyMuPDF rendering + Tesseract page-level fallback compilation.
* **[layout_analyzer.py](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/layout_analyzer.py)**: Extracts layout structure, bounding boxes, tables, and page-images.
* **[text_corrector.py](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/text_corrector.py)**: Communicates with local Ollama API for zero-shot OCR correction and layout preservation.
* **[document_reconstructor.py](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/document_reconstructor.py)**: Exports layout objects to Markdown (`.md`), HTML (`.html`), Word (`.docx`), and PDF (`.pdf`).
* **[app.py](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/app.py)**: The main command-line interface orchestrator.
* **[requirements.txt](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/requirements.txt)**: List of required Python packages.
