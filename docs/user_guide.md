# User Guide

This guide details the output folder structure, custom parameters in `config.yaml`, and testing methods.

---

## 📁 1. Output Folder Structure

When you process a document named `book.pdf`, the studio creates a folder `book_Reconstructed/` in the same directory. This folder contains:

* **`book_searchable.pdf`**: The PDF compiled with a searchable hidden text layer.
* **`book.docx`**: A structured Word file. It aligns Arabic texts to the right and handles RTL text flows.
* **`book.md`**: A clean Markdown representation with page markers.
* **`book.html`**: A responsive, self-contained HTML page with centered images and shaded tables.
* **`book_reconstructed.pdf`**: A clean PDF rebuilt from the structured text blocks using ReportLab.
* **`ocr_quality_report.json`**: Performance statistics containing RAM peaks, CPU usage, and layout element counts.
* **`document_memory.db`**: Local SQLite FTS5 database containing search indexes of the text.
* **`images/`**: A subdirectory containing every picture extracted from the document.

---

## ⚙️ 2. Editing `config.yaml`

The **[config.yaml](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/config.yaml)** file in the project root configures the defaults:

```yaml
ocr:
  dpi: 300                      # DPI for OCR images (300 is recommended for Arabic)
  languages: "ara+eng"          # Target OCR languages

parallel:
  enabled: true                 # Toggle parallel multiprocessing page OCR
  workers: "auto"               # Number of worker threads ("auto" or e.g., 4)

llm:
  correct: true                 # Toggle AI text correction
  host: "localhost"             # Ollama API host
  model: null                   # Default model (null auto-detects)

cache:
  enabled: true                 # Toggle layout and correction caching
```

---

## 🧪 3. Running Automated Tests

To verify that the code and dependencies function correctly on your machine, execute the test suite:

```bash
python3 -m unittest discover tests/
```

This runs the unit tests and the integration test (compiling a mock PDF, extracting layout, checking offline AI fallbacks, writing formats, and indexing SQLite).
