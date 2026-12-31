import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import pytest
from ai_bootcamp.invoices import Invoice, ROOT, extract, validate_math

@pytest.fixture
def row(): return deepcopy(json.loads((ROOT/'day15/ground_truth.json').read_text())['invoice-01.pdf'])

def test_valid_intrastate_invoice(row):
    assert validate_math(Invoice.model_validate(row))==[]

def test_valid_interstate_invoice():
    row=json.loads((ROOT/'day15/ground_truth.json').read_text())['invoice-02.pdf']
    assert validate_math(Invoice.model_validate(row))==[]

@pytest.mark.parametrize('field,value,issue',[
    ('grand_total','1.00','grand_total'),('taxable_value','1.00','taxable_value'),
    ('cgst','0','cgst'),('igst','2','igst_must_be_zero'),
    ('supplier_gstin',None,'supplier_gstin_missing_or_malformed'),
    ('supplier_gstin','33ABCDE1234F1Z5','gstin_state_mismatch')])
def test_invalid_values_require_review(row,field,value,issue):
    row[field]=value
    assert issue in validate_math(Invoice.model_validate(row))

def test_line_total_mismatch(row):
    row['items'][0]['unit_price']='1'
    assert 'line_1_total' in validate_math(Invoice.model_validate(row))

def test_scanned_pdf_never_silently_treated_as_text(monkeypatch):
    monkeypatch.setattr('ai_bootcamp.invoices.shutil.which',lambda name:None)
    result=extract(ROOT/'day15/invoices/invoice-13.pdf')
    assert result['status']=='needs_approval' and result['issues']==['ocr_unavailable']

def test_fixture_bad_total_and_missing_gstin_queue():
    for n,issue in [(14,'grand_total'),(15,'supplier_gstin_missing_or_malformed')]:
        result=extract(ROOT/f'day15/invoices/invoice-{n:02}.pdf')
        assert result['status']=='needs_approval' and issue in result['issues']

def test_all_sample_field_labels_are_present():
    truth=json.loads((ROOT/'day15/ground_truth.json').read_text())
    assert len(truth)==len(list((ROOT/'day15/invoices').glob('*.pdf')))==15
    for name in truth:
        if name=='invoice-13.pdf': continue
        result=extract(ROOT/'day15/invoices'/name)
        assert result['invoice']==Invoice.model_validate(truth[name]).model_dump(mode='json')
