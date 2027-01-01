import json
from types import SimpleNamespace

import httpx
import pytest
from groq import Groq

from ai_bootcamp import groq_backend as backend
from ai_bootcamp.invoices import ROOT, Invoice, extract, vision


def completion(content=None, *, calls=None, finish='stop'):
    return {'id':'mock-completion','created':1,'object':'chat.completion','model':'mock-model',
        'choices':[{'index':0,'finish_reason':finish,'message':{'role':'assistant','content':content,'tool_calls':calls}}]}


def mock_client(handler):
    return Groq(api_key='local-test-only',max_retries=0,
        http_client=httpx.Client(transport=httpx.MockTransport(handler)))


def test_missing_key_fails_before_request(monkeypatch):
    monkeypatch.setattr(backend,'load_dotenv',lambda *a,**k:None)
    monkeypatch.delenv('GROQ_API_KEY',raising=False)
    with pytest.raises(RuntimeError,match='GROQ_API_KEY'):
        backend.get_client()


def test_json_completion_uses_groq_protocol(monkeypatch):
    def handler(request):
        body=json.loads(request.content)
        assert body['response_format']=={'type':'json_object'}
        assert body['model']=='local-model' and body['messages'][0]['role']=='user'
        return httpx.Response(200,json=completion('{"evidence": []}'))
    monkeypatch.setattr(backend,'get_client',lambda **kw:mock_client(handler))
    assert json.loads(backend.json_completion([{'role':'user','content':'JSON please'}],model='local-model'))=={'evidence':[]}


@pytest.mark.parametrize('finish,content',[('length','{}'),('stop',None)])
def test_incomplete_or_empty_json_rejected(monkeypatch,finish,content):
    monkeypatch.setattr(backend,'get_client',lambda **kw:mock_client(lambda r:httpx.Response(200,json=completion(content,finish=finish))))
    with pytest.raises(RuntimeError): backend.json_completion([{'role':'user','content':'test'}])


def test_vision_sends_png_to_groq_and_validates_schema(monkeypatch):
    truth=json.loads((ROOT/'day15/ground_truth.json').read_text())['invoice-13.pdf']
    def handler(request):
        body=json.loads(request.content)
        content=body['messages'][0]['content']
        assert content[0]['type']=='text' and 'schema' in content[0]['text'].lower()
        assert content[1]['type']=='image_url'
        assert content[1]['image_url']['url'].startswith('data:image/png;base64,')
        return httpx.Response(200,json=completion(json.dumps(truth)))
    monkeypatch.setenv('GROQ_API_KEY','local-test-only')
    monkeypatch.setattr(backend,'get_client',lambda **kw:mock_client(handler))
    assert vision(ROOT/'day15/invoices/invoice-13.pdf')==Invoice.model_validate(truth)


def test_vision_missing_key_preserves_existing_results(monkeypatch):
    from ai_bootcamp.invoices import run
    monkeypatch.setattr(backend,'load_dotenv',lambda *a,**k:None)
    monkeypatch.delenv('GROQ_API_KEY',raising=False)
    summary=ROOT/'day15/summary-auto.json'
    before=summary.read_bytes()
    with pytest.raises(RuntimeError,match='GROQ_API_KEY'):run('vision')
    assert summary.read_bytes()==before


def test_model_schema_failure_goes_to_review(monkeypatch):
    monkeypatch.setattr('ai_bootcamp.invoices.vision',lambda path:Invoice.model_validate({'invoice_id':'missing-fields'}))
    result=extract(ROOT/'day15/invoices/invoice-01.pdf','vision')
    assert result['status']=='needs_approval' and result['invoice'] is None


def test_real_groq_sdk_tool_round_trip_through_graph(monkeypatch):
    pytest.importorskip('langgraph')
    from ai_bootcamp import agent
    captured=[]
    def handler(request):
        body=json.loads(request.content);captured.append(body)
        assert all(t['type']=='function' for t in body['tools'])
        if body['messages'][-1]['role']=='tool':
            assert body['messages'][-1]['tool_call_id']=='calc-1'
            assert json.loads(body['messages'][-1]['content'])=='5'
            assert body['messages'][-2]['tool_calls'][0]['function']['name']=='calculator'
            payload=completion('5')
        else:
            payload=completion(calls=[{'id':'calc-1','type':'function','function':{'name':'calculator','arguments':'{"expression":"2+3"}'}}],finish='tool_calls')
        return httpx.Response(200,json=payload)
    monkeypatch.setattr(agent,'get_client',lambda **kw:mock_client(handler))
    graph=agent.build_agent()
    result=graph.invoke({'messages':[{'role':'user','content':'What is 2+3?'}],'steps':0,'trace':[]},
        {'configurable':{'thread_id':'groq-roundtrip'}})
    assert result['messages'][-1]['content'][0]['text']=='5'
    assert result['trace']==['agent','tool:calculator','agent'] and len(captured)==2


def test_groq_api_auth_errors_are_sanitized(monkeypatch):
    monkeypatch.setenv('GROQ_API_KEY','local-test-only')
    def handler(request):
        return httpx.Response(401,json={'error':{'message':'private-api-error-detail','type':'authentication_error'}})
    monkeypatch.setattr(backend,'get_client',lambda **kw:mock_client(handler))
    result=extract(ROOT/'day15/invoices/invoice-01.pdf','vision')
    assert result['issues']==['vision_api_error_401']
    assert 'private-api-error-detail' not in json.dumps(result)
