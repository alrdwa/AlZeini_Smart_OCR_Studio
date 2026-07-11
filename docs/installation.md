# Installation Guide

Setting up **AlZeini Smart OCR Studio** involves installing system-level OCR binaries and configuring your Python environment.

---

## 💻 1. Install System OCR Binaries

On Ubuntu/Debian, install Tesseract, the target language models (Arabic and English), and OCRmyPDF:

```bash
# Update package list
sudo apt update

# Install Tesseract OCR and languages
sudo apt install -y tesseract-ocr tesseract-ocr-ara tesseract-ocr-eng

# Install OCRmyPDF for advanced cleaning and optimization
sudo apt install -y ocrmypdf
```

*Note: If `ocrmypdf` is missing, the studio will automatically activate its internal fallback pipeline using PyMuPDF and Tesseract to compile searchable pages.*

---

## 🐍 2. Configure Python Environment

Ensure Python 3.9+ is installed. Navigate to the project root directory and run:

```bash
# Go to project directory
cd "/home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio"

# Install Python packages
pip install -r requirements.txt

# Install the package in editable mode
pip install -e .
```

---

## 🧠 3. Setup Local AI (Ollama)

For AI text correction, install and run **Ollama** locally:

1. Download and install Ollama from [ollama.com](https://ollama.com/).
2. Pull your preferred CPU-friendly local LLM:
   ```bash
   ollama pull gemma3:4b
   # or
   ollama pull qwen2.5-coder:7b
   ```
3. Ensure the Ollama server is running (usually runs automatically as a system service, or execute `ollama serve` in a terminal).
