# Plugin Architecture

AlZeini Smart OCR Studio features an extensible plugin architecture to allow adding new OCR engines, LLM correctors, and document exporters without modifying the core pipeline code.

---

## 🧩 1. Base Interfaces

All plugins subclass the base interfaces defined in **[plugins/base.py](file:///home/mohamed-al-zeini/Documents/AI-Projects/AlZeini_Smart_OCR_Studio/plugins/base.py)**:

### 1.1 Custom OCR Engine (`BaseOCRPlugin`)
To add a new OCR engine (such as PaddleOCR, EasyOCR, or Google Cloud Vision):
```python
from plugins.base import BaseOCRPlugin

class MyOCRPlugin(BaseOCRPlugin):
    @property
    def name(self):
        return "my_custom_ocr"

    def is_available(self):
        # Check system packages/libraries
        return True

    def run_ocr(self, input_pdf_path, output_pdf_path, languages="ara+eng", dpi=300):
        # Perform OCR and compile a searchable PDF
        return True
```

### 1.2 Custom Exporter Format (`BaseExporterPlugin`)
To support new export formats (such as LaTeX or EPUB):
```python
from plugins.base import BaseExporterPlugin

class LaTeXExporter(BaseExporterPlugin):
    @property
    def format_extension(self):
        return "tex"

    def export(self, pages_blocks, output_dir, base_name, config=None):
        # Compile blocks to .tex format and write to disk
        return "/path/to/output.tex"
```
