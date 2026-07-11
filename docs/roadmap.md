# Roadmap

Our development strategy is structured into stages to steadily scale the capabilities of the studio.

---

## 📈 v1.3 Releases

* **EPUB & LaTeX Exporters**: Expand outputs to support professional reflowable ebooks and academic typesetting.
* **PDF Comparison Engine**: Visual structural similarity scoring between the original scanned PDF and the newly reconstructed document.
* **OCR Confidence Heatmap**: Graphical dashboard indicating page-level OCR confidence scores.

---

## 🚀 v2.0 Platform (AlZeini Intelligent Document Platform)

Transition the project into a comprehensive document intelligence suite:

1. **Desktop GUI Wrapper**: A PySide6 desktop interface supporting drag-and-drop file imports and conversion monitoring.
2. **FastAPI Web API**: Expose document processing endpoints to integrate the engine with other web platforms.
3. **Semantic Layer (RAG)**: Create a local Vector database using Ollama embeddings to enable cross-book question-answering and semantic search queries.
