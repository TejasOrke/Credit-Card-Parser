# Credit Card Statement Parser — Submission Report

Date: 2025-11-09
Author: (Your Name)
Project: Credit Card Statement Parser

---

## 1. Executive Summary

This document describes the Credit Card Statement Parser project prepared for submission. The project parses credit card statements (PDF or plain text) for five major issuers, extracts key fields, normalizes dates and amounts, and provides a small Streamlit UI and a CLI for batch processing.

The deliverables included:
- Parser code and issuer-specific heuristics (repository `src/`)
- Command-line interface (`python -m src.cli`) supporting single-file and batch directory processing
- Streamlit interactive UI (`src/ui.py`) for upload, preview and CSV/JSONL export
- Automated tests (pytest) and sample statements (`samples/`)
- This submission report with screenshots and usage instructions

---

## 2. Assignment Requirements Mapping

You asked for:
- Support statements from 5 different issuers
- Extract 5 key data points
- Handle real-world PDF statement formats

How the project maps to each requirement:
- Supported issuers: Chase, Bank of America, Citi, American Express (Amex), Capital One.
- Extracted data points per statement (when found):
  - issuer
  - card_last4
  - card_variant
  - statement_period (string) and parsed `period_start_iso` / `period_end_iso`
  - payment_due_date (human-readable) and `payment_due_date_iso` (ISO-8601 normalized)
  - total_balance (human-readable) and `total_balance_amount` (float normalized)
- Real-world PDF handling:
  - Uses `pdfminer.six` for PDF -> text extraction.
  - Basic reflow heuristics join wrapped lines and fix hyphenated splits produced by PDF-to-text.
  - Date parsing uses `python-dateutil` (fuzzy parsing) to handle many date formats.

---

## 3. Architecture and Key Components

- `src/parser.py` — orchestration, PDF extraction (pdfminer), normalization helpers, CLI entry (`main_cli`). Exposes `parse_text(text)` and `parse_file(path)`.
- `src/issuers.py` — issuer identification (`identify_issuer`) and per-issuer parsing functions (regex heuristics) that return field dictionaries.
- `src/cli.py` — a thin wrapper that calls into `parser.main_cli()`; supports single-file and `--dir` batch mode with JSON/JSONL/CSV output.
- `src/ui.py` — Streamlit UI: upload files, parse, show JSON and table, download JSONL/CSV.
- `tests/test_parser.py` — pytest tests exercising parser on sample texts in `samples/`.
- `requirements.txt` — pinned runtime/test deps (pdfminer.six, python-dateutil, pytest, streamlit, etc.).

---

## 4. How it works (high-level)

1. For PDFs, `pdfminer.six` extracts text.
2. Simple reflow is applied to join lines broken by PDF->text conversion (covers hyphenation and soft wraps).
3. `identify_issuer` picks an issuer based on keywords in the text.
4. The issuer-specific parser runs regex heuristics to extract fields.
5. Normalizers parse dates and amounts into structured values.
6. Output is returned as JSON with both raw and normalized fields. CLI and UI provide user-facing access.

---

## 5. How to run (environment and quick demo)

Prerequisites: Python 3.11+ (or use Docker/Conda for reproducible environment). Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run tests:

```powershell
python -m pytest -q
```

Run CLI on a single file:

```powershell
python -m src.cli samples/boa.txt
```

Run CLI in batch mode and export CSV:

```powershell
python -m src.cli C:\path\to\statements --dir --format csv --output out.csv
```

Start the interactive UI (Streamlit):

```powershell
streamlit run src/ui.py
# or
python -m streamlit run src/ui.py
```

If you prefer Docker (no local installs required):

```powershell
docker build -t parser-ui:latest .
docker run --rm -p 8501:8501 parser-ui:latest
# Open http://localhost:8501
```

---

## 6. UI Screenshots

Include screenshots showing the main UI page and table/download area. Save images into `docs/images/` and insert them below.

Main UI (upload area + sample chooser):

![UI Main](images/Screenshot 2025-11-09 142640.png)

Parsed results table and downloads:

![UI Table](images/Screenshot 2025-11-09 142737.png)

Additional UI view (multiple uploads):

![UI Extra](images/Screenshot 2025-11-09 142805.png)


**How to capture and include screenshots**
1. Start the Streamlit UI locally (`python -m streamlit run src/ui.py`).
2. Open http://localhost:8501 in Chrome/Edge.
3. Take a screenshot of the top area (uploader and sample chooser). Save as `docs/images/ui_main.png`.
4. Upload a sample or file, wait for parsing, take a screenshot of the JSON and table area and save as `docs/images/ui_table.png`.
5. Re-run commands below to convert this Markdown to PDF/DOCX for submission.

---

## 7. Test Results

All included unit tests pass locally at time of submission:

```
5 passed, 1 warning in 0.27s
```

(Tests are light and use sample text files; include additional real PDFs for stronger coverage.)

---

## 8. Limitations & Known Issues

- Regex heuristics are brittle; many statement designs require additional rules.
- PDF layout edge cases (multiple columns, rotated pages, or tables) may cause mis-extraction. The reflow heuristic helps but is not a full layout parser.
- Date parsing is fuzzy and may occasionally mis-interpret ambiguous strings.
- Streamlit UI is a demo interface; for production use consider authentication, file size limits, and asynchronous batch processing.

---

## 9. Next steps (recommended improvements)

- Expand issuer rules with more real PDF samples and unit tests.
- Add layout-aware PDF pre-processing (pdfplumber, or a layout-engine) to recover multi-column text.
- Export to a standard schema and validate parsed fields.
- Add GitHub Actions for test and lint on push.
- Pack the app into a container image and provide a helm chart or Azure Web App/GCP deployment manifest.

---

## 10. Submission checklist

- [ ] Include `docs/Submission_Report.md` in repository root (this file)
- [ ] Add `docs/images/ui_main.png` and `docs/images/ui_table.png` (screenshots)
- [ ] Export to PDF (instructions below)

### Convert to PDF or DOCX
If you have Pandoc installed, convert to PDF with:

```powershell
pandoc docs/Submission_Report.md -o Submission_Report.pdf --pdf-engine=xelatex
```

To convert to DOCX:

```powershell
pandoc docs/Submission_Report.md -o Submission_Report.docx
```

If you don't have Pandoc, you can open the Markdown in VS Code and export to PDF or use an online converter.

---

## Appendix: Key code pointers

- `src/parser.py` — main parsing flow and CLI
- `src/issuers.py` — issuer-specific regex rules
- `src/ui.py` — Streamlit demo UI
- `src/cli.py` — CLI wrapper
- `tests/test_parser.py` — sample-driven tests




*** End of report ***
