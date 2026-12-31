from ai_bootcamp.hybrid import Retriever, tokenize
from rank_bm25 import BM25Okapi

def test_unicode_and_model_codes():
    assert tokenize('IP-200 E17 தமிழ்') == ['ip-200', 'e17', 'தமிழ்']

def test_rrf_deduplicates_and_preserves_exact_code_match():
    retriever=object.__new__(Retriever)
    retriever.chunks=[{'id':'a','text':'IP-200 E17 alarm'}, {'id':'b','text':'VT-500 warranty'}, {'id':'c','text':'service routine'}]
    retriever.bm25=BM25Okapi([tokenize(r['text']) for r in retriever.chunks])
    rows=retriever.hybrid('E17', [dict(retriever.chunks[1],score=.9), dict(retriever.chunks[0],score=.8)])
    assert rows[0]['id']=='a'
    assert len({r['id'] for r in rows})==len(rows)
