# Contributing to AlZeini Smart OCR Studio

We welcome contributions from the community! Whether you are fixing typos, improving OCR quality, adding exporters, or integrating plugins, here is how you can help.

## Development Workflow

1. **Fork the Repository**: Create a personal copy on GitHub.
2. **Setup Environment**:
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```
3. **Write Tests**: If you are adding a new feature or fixing a bug, write corresponding tests in the `tests/` directory.
4. **Run Unit Tests**: Before submitting, ensure all tests pass:
   ```bash
   python3 -m unittest discover tests/
   ```
5. **Create a Pull Request**: Submit your changes back to the main repository.

## Adding Plugins
To add a new OCR engine, LLM corrector, or exporter format, subclass the base interfaces in `plugins/base.py` and register your class within the `plugins/` directory.
