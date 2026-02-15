# PDF Text-Only Converter

`pdf-condenser` is a small Streamlit utility that strips non-text content from PDFs by
rebuilding each page with extracted text only.

The app accepts one or more PDF files, converts them to text-only versions, and lets you
download each result or a ZIP archive containing all converted files.

## How it works

For each uploaded PDF page, the app:

- Opens the PDF with `PyMuPDF` (`fitz`)
- Extracts page text via `get_text("dict")`
- Re-draws text blocks onto a new blank PDF page with preserved page dimensions
- Outputs a cleaned PDF using `fitz` compression (`garbage=4, clean=True, deflate=True`)

Because only text spans are reinserted, embedded images and other non-text content are removed.

## Features

- Multi-file upload and batch conversion
- Single-click download for each processed PDF
- ZIP bundle download for multiple outputs
- Lightweight, dependency-light Python stack

## Requirements

Install dependencies:

```bash
pip install -r requirements.txt
```

Expected packages:

- `streamlit`
- `pymupdf` (PyMuPDF)

## Run locally

From the project root:

```bash
streamlit run app.py
```

Then open the URL shown by Streamlit in your browser.

## Notes and limits

- This conversion redraws text using a default font (`helv`), so exact font fidelity is not preserved.
- Text-only layout is approximated by extracted text coordinates, which can differ from the source for complex PDFs.
- Vector graphics and other non-text content are removed by design.
- Existing digital text quality is typically preserved for extraction-friendly PDFs.

## Project structure

- `app.py` — Streamlit app and conversion pipeline
- `requirements.txt` — runtime dependencies
- `README.md` — documentation
- `.gitignore` — local/ephemeral files to exclude from version control
