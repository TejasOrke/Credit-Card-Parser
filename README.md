# Credit Card Statement Parser

A small Python project that extracts key fields from credit-card statements (PDF or plain text) for 5 issuers using heuristics.

Supported issuers
- Chase
- Bank of America
- Citi
- American Express (Amex)
- Capital One

Extracted fields
- issuer
- card_last4
- card_variant (if present)
- statement_period (billing cycle start/end)
- payment_due_date
- total_balance

Quick summary
This repo contains a heuristics-based parser (regex + simple normalization), a CLI for single-file and batch parsing, a Streamlit demo UI, unit tests, and a short reporting workflow (markdown → PDF).

Requirements
- Python 3.11+ recommended (developed with Python 3.13)
- See `requirements.txt` for Python packages (pdfminer.six, python-dateutil, pytest, streamlit, etc.)

Getting started (recommended)
1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # PowerShell
# or: .\.venv\Scripts\activate.bat  # cmd.exe
```

2. Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If you run into binary build errors (for example, NumPy failing to compile on Windows), use the provided `Dockerfile` or run the Streamlit UI inside Docker (see below).

Run tests

```powershell
pytest -q
```

CLI usage
- Parse a single file and print JSON:

```powershell
python -m src.cli samples/boa.txt
```

- Write JSON output to a file:

```powershell
python -m src.cli samples/capone.txt --output out.json
```

- Batch parse a directory and write JSONL or CSV:

```powershell
python -m src.cli path\to\statements --dir --format jsonl --output all.jsonl
python -m src.cli path\to\statements --dir --format csv --output all.csv
```

Streamlit UI (local)
- If you prefer a GUI, the Streamlit app is at `src/ui.py`.
- Run locally after installing Streamlit:

```powershell
streamlit run src/ui.py
```

Streamlit UI (Docker)
- On Windows, installing Streamlit and NumPy can fail if build tools are missing. Use Docker instead:

```powershell
docker build -t cc-parser:latest .
docker run --rm -p 8501:8501 cc-parser:latest
# open http://localhost:8501
```

Report generation (submission PDF)
- A short submission report is in `docs/Submission_Report.md`. A PDF version can be generated using Pandoc (if installed) or the included helper script:

Local Pandoc (if installed):

```powershell
pandoc docs/Submission_Report.md -o docs/Submission_Report.pdf --pdf-engine=xelatex
```

Or use the included lightweight converter (no pandoc required):

```powershell
python tools/md_to_pdf.py docs/Submission_Report.md docs/Submission_Report.pdf
```

What to include in Git
- The repository already contains source code (`src/`), tests (`tests/`), samples (`samples/`), docs (`docs/`), and tooling (`tools/`).
- The `.gitignore` file (added to the repo) excludes virtual environments, caches, build artifacts, and other local files.

Notes and limitations
- The parser uses heuristic regular expressions. It works for the provided samples and many common layouts but is not a production-grade layout-aware parser.
- Date and currency normalization are provided, but you should add more tests and coverage for different statement formats before production use.
- If Streamlit fails to install on Windows due to NumPy builds, use the Docker workflow.

Contributing / Next steps
- Add more issuer rules and unit tests for additional statement samples.
- Replace the simple reflow heuristic with a layout-aware approach if you need high accuracy.

License
- This project is provided as-is for demo/assignment purposes.
