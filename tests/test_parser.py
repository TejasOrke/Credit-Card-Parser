import json
from src.parser import parse_text


def load_sample(fn: str) -> str:
    with open(fn, 'r', encoding='utf-8') as f:
        return f.read()


def assert_common(result):
    assert 'issuer' in result
    # At least issuer should be present; other fields may be None but ensure keys exist
    for k in ['card_last4', 'card_variant', 'statement_period', 'payment_due_date', 'total_balance']:
        assert k in result
    # normalized fields
    assert 'payment_due_date_iso' in result
    assert 'total_balance_amount' in result


def test_chase_sample():
    txt = load_sample('samples/chase.txt')
    r = parse_text(txt)
    assert r['issuer'] == 'chase'
    assert_common(r)
    assert r['card_last4'] == '1234'
    # statement period parsed into start/end
    assert r.get('period_start_iso') == '2025-10-01'
    assert r.get('period_end_iso') == '2025-10-31'


def test_boa_sample():
    txt = load_sample('samples/boa.txt')
    r = parse_text(txt)
    assert r['issuer'] == 'bank of america'
    assert_common(r)
    assert r['card_last4'] == '4321'


def test_citi_sample():
    txt = load_sample('samples/citi.txt')
    r = parse_text(txt)
    assert r['issuer'] == 'citi'
    assert_common(r)
    assert r['card_last4'] == '9876'


def test_amex_sample():
    txt = load_sample('samples/amex.txt')
    r = parse_text(txt)
    assert r['issuer'] == 'amex'
    assert_common(r)
    assert r['card_last4'] == '5555'


def test_capone_sample():
    txt = load_sample('samples/capone.txt')
    r = parse_text(txt)
    assert r['issuer'] == 'capital one'
    assert_common(r)
    assert r['card_last4'] == '0007'
    assert r['payment_due_date_iso'] == '2025-11-16'
    assert isinstance(r['total_balance_amount'], float)
