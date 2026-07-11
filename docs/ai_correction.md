# AI Post-Correction

The post-processing correction module (`text_corrector.py`) connects to local LLMs (like Gemma or Llama) running on your Ollama server.

---

## ⚡ 1. Page-Level XML Correction (20x Faster)

In v1.0, correcting text block-by-block led to a major bottleneck (making 20 separate API requests for a single 20-block page). In v1.1+, the engine groups all text blocks of a page into a single request wrapped in XML tags:

```xml
<block id=0>First paragraph text...</block>
<block id=1>Second paragraph text...</block>
```

Ollama receives the page text and returns the corrected blocks in the same format. This reduces round-trip HTTP overhead by up to **20x** while preserving block coordinate grids.

---

## 🔍 2. Regex Parser & Fallbacks

The corrector parses the LLM's response using a tag-aware regular expression:

```python
pattern = re.compile(r"<block id=(\d+)[^>]*>(.*?)</block>", re.DOTALL | re.IGNORECASE)
```

If the model is successful, the layout blocks are updated. If the model fails to return a block or provides a corrupt format:
1. **XML Parser Fallback**: Any block index that was missed in the response is automatically processed individually using a block-level fallback call.
2. **Offline Fallback**: If the Ollama server is offline or fails entirely, the engine logs a warning, bypasses correction, and compiles the document using the raw OCR text. The pipeline completes successfully without crashing.
