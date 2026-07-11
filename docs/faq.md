# FAQ & Troubleshooting

Answers to common questions and performance tuning issues.

---

## ❓ 1. Why does my Arabic text render backwards or disjointed in the output PDF?

ReportLab does not natively reshape Arabic characters or handle Right-to-Left (RTL) writing directions. 

**Solution**: Ensure `arabic-reshaper` and `python-bidi` are installed. The reconstruction engine automatically detects Arabic character ranges, reshapes them, and applies the BiDi reordering algorithm before rendering. If this fails, verify that the `Amiri` font is installed on your system.

---

## ❓ 2. How much RAM and CPU does the pipeline consume?

* **RAM**: A typical 100-page book consumes between **400 MB and 1.2 GB** of RAM during processing, which easily fits within the 8 GB/16 GB limits of the HP EliteBook 820 G1.
* **CPU**: Multiprocessing page OCR utilizes `os.cpu_count() - 1` cores, meaning it will load your CPU to around 80-90% during the OCR phase. If this is too heavy, you can limit the cores in `config.yaml`:
  ```yaml
  parallel:
    workers: 2 # Limit to 2 cores
  ```

---

## ❓ 3. Can I run the studio completely offline?

**Yes**. Both Tesseract OCR and the Ollama AI corrector run entirely locally on your machine. No documents are uploaded to cloud servers, ensuring full data privacy.
