import re
import json
from typing import Dict, Optional

try:
    # pdfminer for PDF -> text
    from pdfminer.high_level import extract_text
except Exception:
    extract_text = None  # optional if running only on text samples

from dateutil import parser as dateparser

from .issuers import identify_issuer, parse_chase, parse_boa, parse_citi, parse_amex, parse_capone

ISSUER_PARSERS = {
    'chase': parse_chase,
    'bank of america': parse_boa,
    'citi': parse_citi,
    'amex': parse_amex,
    'capital one': parse_capone,
}


def text_from_pdf(path: str) -> str:
    if extract_text is None:
        raise RuntimeError('pdfminer.six not installed or available')
    return extract_text(path)


def _normalize_amount(s: Optional[str]) -> Optional[float]:
    if not s:
        return None
    # remove $ and commas
    clean = re.sub(r'[^0-9\.\-]', '', s)
    try:
        return float(clean)
    except Exception:
        return None


def _normalize_date(s: Optional[str]) -> Optional[str]:
    if not s:
        return None
    try:
        dt = dateparser.parse(s, fuzzy=True)
        return dt.date().isoformat()
    except Exception:
        return None


def _parse_period(period_str: Optional[str]) -> Dict[str, Optional[str]]:
    """Try to parse a statement period like 'Oct 01, 2025 - Oct 31, 2025' into start/end ISOs."""
    res = {'period_start_iso': None, 'period_end_iso': None}
    if not period_str:
        return res
    # common separators: '-', 'to'
    m = re.search(r"(.+?)\s*[\-–to]{1,3}\s*(.+)", period_str, re.IGNORECASE)
    if not m:
        # try splitting on newline or 'through'
        parts = re.split(r'(?:through|until)\s+', period_str, flags=re.IGNORECASE)
        if len(parts) >= 2:
            a, b = parts[0], parts[1]
        else:
            return res
    else:
        a, b = m.group(1).strip(), m.group(2).strip()
    try:
        da = dateparser.parse(a, fuzzy=True).date().isoformat()
        db = dateparser.parse(b, fuzzy=True).date().isoformat()
        res['period_start_iso'] = da
        res['period_end_iso'] = db
    except Exception:
        # best-effort: leave as None
        pass
    return res


def parse_text(text: str) -> Dict[str, Optional[str]]:
    """Main entry: parse raw extracted text and return data points.

    Returns original parsed strings plus normalized fields:
    - payment_due_date_iso
    - total_balance_amount (float)
    """
    # lightweight reflow to join lines that were wrapped during PDF->text extraction.
    def reflow_text(t: str) -> str:
        out_lines = []
        for raw in t.splitlines():
            line = raw.strip()
            if not line:
                continue
            if out_lines:
                prev = out_lines[-1]
                # if previous line ends with a hyphen, join without the hyphen
                if prev.endswith('-'):
                    out_lines[-1] = prev[:-1] + line
                    continue
                # if previous line doesn't end with sentence punctuation and current starts lowercase or digit, join
                if not re.search(r'[\.\!\?:;"\-]$', prev) and re.match(r'^[a-z0-9]', line):
                    out_lines[-1] = prev + ' ' + line
                    continue
            out_lines.append(line)
        return '\n'.join(out_lines)

    norm = reflow_text(text)
    issuer = identify_issuer(norm)
    result = {
        'issuer': issuer,
        'card_last4': None,
        'card_variant': None,
        'statement_period': None,
        'payment_due_date': None,
        'total_balance': None,
        # normalized
        'payment_due_date_iso': None,
        'total_balance_amount': None,
    }
    if issuer in ISSUER_PARSERS:
        try:
            parsed = ISSUER_PARSERS[issuer](norm)
            result.update({k: parsed.get(k) for k in list(result.keys()) if k in parsed})
            # normalized fields
            result['payment_due_date_iso'] = _normalize_date(parsed.get('payment_due_date'))
            result['total_balance_amount'] = _normalize_amount(parsed.get('total_balance'))
            # structured period start/end
            period_info = _parse_period(parsed.get('statement_period'))
            result.update(period_info)
        except Exception as e:
            # keep best-effort: return issuer and None for other fields
            result['parse_error'] = str(e)
    return result


def parse_file(path: str) -> Dict[str, Optional[str]]:
    """Parse a file (PDF or .txt). If .pdf, attempts PDF extraction."""
    if path.lower().endswith('.pdf'):
        text = text_from_pdf(path)
    else:
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
    return parse_text(text)


def main_cli():
    import argparse, sys
    parser = argparse.ArgumentParser(description='Parse credit card statement (PDF or text)')
    parser.add_argument('path', help='Path to a .pdf/.txt statement file or a directory when --dir is used')
    parser.add_argument('--output', '-o', help='Write output to file (JSON/JSONL/CSV depending on --format)')
    parser.add_argument('--dir', action='store_true', help='Treat path as a directory and process all .pdf/.txt files inside')
    parser.add_argument('--format', choices=['json', 'jsonl', 'csv'], default='json', help='Output format when using --dir or --output')
    args = parser.parse_args()
    # directory (batch) mode
    if args.dir:
        import os, glob, csv
        files = []
        for ext in ('*.pdf', '*.txt'):
            files.extend(glob.glob(os.path.join(args.path, ext)))
        files = sorted(files)
        results = []
        for fp in files:
            try:
                results.append(parse_file(fp))
            except Exception as e:
                results.append({'issuer': 'error', 'file': fp, 'parse_error': str(e)})

        # output handling
        if args.format == 'jsonl':
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    for r in results:
                        f.write(json.dumps(r) + '\n')
                print(f'Wrote JSONL to {args.output}')
            else:
                for r in results:
                    print(json.dumps(r))
        elif args.format == 'csv':
            # write CSV with selected columns
            cols = ['file', 'issuer', 'card_last4', 'card_variant', 'statement_period', 'period_start_iso', 'period_end_iso', 'payment_due_date', 'payment_due_date_iso', 'total_balance', 'total_balance_amount']
            if args.output:
                with open(args.output, 'w', newline='', encoding='utf-8') as f:
                    w = csv.DictWriter(f, fieldnames=cols)
                    w.writeheader()
                    for r, fp in zip(results, files):
                        row = {c: r.get(c) if c != 'file' else fp for c in cols}
                        w.writerow(row)
                print(f'Wrote CSV to {args.output}')
            else:
                w = csv.DictWriter(sys.stdout, fieldnames=cols)
                w.writeheader()
                for r, fp in zip(results, files):
                    row = {c: r.get(c) if c != 'file' else fp for c in cols}
                    w.writerow(row)
        else:
            # default json array
            out = json.dumps(results, indent=2)
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(out)
                print(f'Wrote JSON to {args.output}')
            else:
                print(out)
        return

    # single-file mode
    parsed = parse_file(args.path)
    out = json.dumps(parsed, indent=2)
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(out)
        print(f'Wrote JSON to {args.output}')
    else:
        print(out)


if __name__ == '__main__':
    main_cli()
