import asyncio
import json
import httpx
import pytest

pytest.importorskip("ragas")
pytest.importorskip("langchain_groq")

from langchain_core.prompt_values import StringPromptValue
from ai_bootcamp.evaluation import make_groq_judge


def test_ragas_three_completions_use_three_groq_requests():
    requests=[]
    def handler(request):
        body=json.loads(request.content)
        requests.append(body)
        # The actual Groq service rejects n > 1. Preserve that constraint.
        assert body.get('n',1)==1
        return httpx.Response(200,json={'id':'mock','created':1,'object':'chat.completion','model':'mock',
            'choices':[{'index':0,'finish_reason':'stop','message':{'role':'assistant','content':'{}'}}]})
    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as asynchronous:
            with httpx.Client(transport=httpx.MockTransport(handler)) as synchronous:
                judge=make_groq_judge(api_key='local-test-only',http_client=synchronous,
                    http_async_client=asynchronous,rate_limiter=None,max_retries=0)
                result=await judge.agenerate_text(StringPromptValue(text='Return JSON.'),n=3)
                assert len(result.generations)==1 and len(result.generations[0])==3
    asyncio.run(run())
    assert len(requests)==3
