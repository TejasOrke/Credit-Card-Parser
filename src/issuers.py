import re
from typing import Dict, Optional


def identify_issuer(text: str) -> str:
    lt = text.lower()
    if 'chase' in lt or 'chase bank' in lt:
        return 'chase'
    if 'bank of america' in lt or 'boa' in lt:
        return 'bank of america'
    if 'citi' in lt or 'citibank' in lt:
        return 'citi'
    if 'american express' in lt or 'amex' in lt:
        return 'amex'
    if 'capital one' in lt:
        return 'capital one'
    return 'unknown'


def first_group(pattern, text):
    m = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
    return m.group(1).strip() if m else None


# --- Parsers per issuer: simple regex heuristics ---

def parse_chase(text: str) -> Dict[str, Optional[str]]:
    out = {}
    out['card_last4'] = first_group(r'(?:Ending in|ending in|Account ending in)\s*(\d{4})', text)
    out['card_variant'] = first_group(r'Chase\s+([A-Za-z\s0-9]+?)\s+Card', text) or first_group(r'Cardtype:\s*(\w+)', text)
    out['statement_period'] = first_group(r'Statement Period[:\s]+([A-Za-z0-9 ,./\-]+)', text) or first_group(r'Period\s+([A-Za-z0-9 ,./\-]+)\s+Amount', text)
    out['payment_due_date'] = first_group(r'Payment Due Date[:\s]+([A-Za-z0-9, ]+)', text) or first_group(r'Amount Due By[:\s]+([A-Za-z0-9, ]+)', text)
    out['total_balance'] = first_group(r'New Balance[:\s\$]*([\d,]+\.\d{2})', text) or first_group(r'Total Balance[:\s\$]*([\d,]+\.\d{2})', text)
    return out


def parse_boa(text: str) -> Dict[str, Optional[str]]:
    out = {}
    out['card_last4'] = first_group(r'Card ending in[:\s]*(\d{4})', text) or first_group(r'Ending in\s*(\d{4})', text)
    out['card_variant'] = first_group(r'Bank of America\s+([A-Za-z\s0-9]+?)\s+Card', text)
    out['statement_period'] = first_group(r'Statement Date[:\s]+([A-Za-z0-9,./\- ]+)', text) or first_group(r'Statement Period[:\s]+([A-Za-z0-9 ,./\-]+)', text)
    out['payment_due_date'] = first_group(r'Payment Due Date[:\s]+([A-Za-z0-9, ]+)', text)
    out['total_balance'] = first_group(r'Total Due[:\s\$]*([\d,]+\.\d{2})', text) or first_group(r'Current Balance[:\s\$]*([\d,]+\.\d{2})', text)
    return out


def parse_citi(text: str) -> Dict[str, Optional[str]]:
    out = {}
    out['card_last4'] = first_group(r'Account Number[:\s]*\*+(\d{4})', text) or first_group(r'ending in (\d{4})', text)
    out['card_variant'] = first_group(r'Citi\s+([A-Za-z\s0-9]+?)\s+Card', text)
    out['statement_period'] = first_group(r'Statement Period[:\s]+([A-Za-z0-9 ,./\-]+)', text)
    out['payment_due_date'] = first_group(r'Payment Due Date[:\s]+([A-Za-z0-9, ]+)', text)
    out['total_balance'] = first_group(r'Total Balance[:\s\$]*([\d,]+\.\d{2})', text) or first_group(r'New Balance[:\s\$]*([\d,]+\.\d{2})', text)
    return out


def parse_amex(text: str) -> Dict[str, Optional[str]]:
    out = {}
    out['card_last4'] = first_group(r'Account ending in[:\s]*(\d{4})', text) or first_group(r'\*\*\*\s*(\d{4})', text)
    out['card_variant'] = first_group(r'American Express\s+([A-Za-z\s0-9]+?)\s+Card', text) or first_group(r'Cardmember since', text)
    out['statement_period'] = first_group(r'Statement Period[:\s]+([A-Za-z0-9 ,./\-]+)', text)
    out['payment_due_date'] = first_group(r'Payment Due Date[:\s]+([A-Za-z0-9, ]+)', text) or first_group(r'Due Date[:\s]+([A-Za-z0-9, ]+)', text)
    out['total_balance'] = first_group(r'Balance[:\s\$]*([\d,]+\.\d{2})', text) or first_group(r'Total Due[:\s\$]*([\d,]+\.\d{2})', text)
    return out


def parse_capone(text: str) -> Dict[str, Optional[str]]:
    out = {}
    out['card_last4'] = first_group(r'Ending in[:\s]*(\d{4})', text) or first_group(r'\*\*\*\*\s*(\d{4})', text)
    out['card_variant'] = first_group(r'Capital One\s+([A-Za-z\s0-9]+?)\s+Card', text)
    out['statement_period'] = first_group(r'Statement Period[:\s]+([A-Za-z0-9 ,\-]+)', text)
    out['payment_due_date'] = first_group(r'Payment Due Date[:\s]+([A-Za-z0-9, ]+)', text) or first_group(r'Due Date[:\s]+([A-Za-z0-9, ]+)', text)
    out['total_balance'] = first_group(r'Current Balance[:\s\$]*([\d,]+\.\d{2})', text) or first_group(r'Total Due[:\s\$]*([\d,]+\.\d{2})', text)
    # fix small bug: previous line missed text; ensure search in text
    if out['total_balance'] is None:
        out['total_balance'] = first_group(r'Current Balance[:\s\$]*([\d,]+\.\d{2})', text)
    return out
