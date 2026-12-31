import pytest
pytest.importorskip("fastapi", reason="Install the api extra to run API tests")
from fastapi.testclient import TestClient
from app.main import app, get_service
from ai_bootcamp.rag import Answer, Citation

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('BOOTCAMP_API_KEY','local-test-key')
    class Fake:
        def ask(self,q):
            return Answer(answer='24 months [pump.pdf, p. 1]',citations=[Citation(id='c1',source='pump.pdf',page=1,quote='24 months from acceptance')])
    app.dependency_overrides.clear()
    # get_service is called inside the locked worker; patch the provider.
    monkeypatch.setattr('app.main.get_service',lambda:Fake())
    with TestClient(app) as c: yield c

def test_health_without_model_or_key(client):
    assert client.get('/health').json()=={'status':'ok'}

def test_docs_and_openapi(client):
    assert client.get('/docs').status_code==200
    schema=client.get('/openapi.json').json()
    assert '/ask' in schema['paths']
    assert 'APIKeyHeader' in schema['components']['securitySchemes']

@pytest.mark.parametrize('headers',[{}, {'X-API-Key':'wrong'}])
def test_auth_denies(client,headers):
    assert client.post('/ask',json={'question':'Warranty?'},headers=headers).status_code==401

def test_ask_returns_citations_and_request_id(client):
    r=client.post('/ask',json={'question':'Warranty?'},headers={'X-API-Key':'local-test-key'})
    assert r.status_code==200 and r.json()['citations'][0]['source']=='pump.pdf'
    assert r.headers['X-Request-ID']

@pytest.mark.parametrize('question',['','   ','x'*4001])
def test_invalid_question(client,question):
    assert client.post('/ask',json={'question':question},headers={'X-API-Key':'local-test-key'}).status_code==422

def test_unconfigured_key_fails_closed(client,monkeypatch):
    monkeypatch.delenv('BOOTCAMP_API_KEY')
    assert client.post('/ask',json={'question':'Warranty?'}).status_code==503

def test_backend_error_is_sanitized(client,monkeypatch):
    def unavailable(): raise RuntimeError('private-key-value')
    monkeypatch.setattr('app.main.get_service',unavailable)
    r=client.post('/ask',json={'question':'Warranty?'},headers={'X-API-Key':'local-test-key'})
    assert r.status_code==503 and 'private-key-value' not in r.text
