# OCR & Layout Pipeline

The processing pipeline is modularized within `pipeline.py` and coordinates the lifecycle of document reconstruction.

---

## 📐 Pipeline Flowchart

Below is the structural architecture of the document processing pipeline. The flowcharts are rendered dynamically using **Mermaid**:

```mermaid
graph TD
    A[PDF Input] --> B[Stage 1: Preflight Check]
    B --> C{Is Scanned PDF?}
    
    C -- Yes (Images Only) --> D[Stage 2: Parallel OCR]
    C -- No (Native Selectable) --> E[Stage 2: Skip OCR / Copy PDF]
    
    D --> F[Stage 3: Layout Analysis]
    E --> F
    
    F --> G[Isolate Tables & Bounding Boxes]
    F --> H[Group Characters into Lines/Paragraphs]
    F --> I[Extract Embedded Images to Subfolder]
    
    G --> J[Filter Table Text from Paragraphs]
    H --> J
    
    J --> K{AI Correction Enabled?}
    K -- Yes --> L[Stage 4: Ollama XML Correction]
    K -- No --> M[Stage 4: Skip Correction]
    
    L --> N[Stage 5: SQLite FTS5 Database Memory]
    M --> N
    
    N --> O[Stage 6: Multi-Format Reconstruction]
    O --> P[DOCX Exporter]
    O --> Q[Markdown Exporter]
    O --> R[HTML Exporter]
    O --> S[ReportLab PDF Exporter]
```

---

## 🛠️ Pipeline Stages

### Stage 1: Preflight Verification
Validates that the file exists, has a `.pdf` extension, is not empty (0 bytes), and verifies it is not corrupted by opening it with PyMuPDF and counting the pages.

### Stage 2: Parallel OCR Searchability
Runs `ocrmypdf` or triggers the Tesseract fallback. If the Tesseract fallback runs, the pages are converted to images at **300 DPI** and processed concurrently using Python's `ProcessPoolExecutor` (mapping pages to multiprocessing workers). The single-page PDFs are then merged into a single searchable document.

### Stage 3: Layout Analysis
Utilizes `pdfplumber` character geometry data and `PyMuPDF` to extract document structures:
1. **Table Isolation**: Extracts tables and records their bounding boxes (`table.bbox`). Any text characters falling inside table areas are ignored to prevent double extraction.
2. **Text Grouping**: Groups words into lines based on horizontal alignment, and groups lines into paragraphs based on vertical spacing.
3. **Heading Classification**: Paragraphs are classified as Headings (H1, H2, H3) if they consist of a single, short line with a character font size larger than the body text average.
4. **Image Extraction**: PyMuPDF extracts images and records their coordinates, writing the image files to disk.

---

## 💾 Caching & Cache Manager

To enable checkpoints and rapid subsequent runs, the pipeline caches:
1. **Layout Cache**: Saves extracted block geometries to `.cache/ocr/`.
2. **Correction Cache**: Saves AI corrected text blocks to `.cache/llm/`.

If a run is aborted, the pipeline automatically detects cached pages on the next run, loads them instantly, and resumes processing from the first un-cached page.
