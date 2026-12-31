"""Local bootcamp API. Run: uv run --extra api uvicorn app.main:app"""
import logging
import os
import secrets
import threading
from functools import lru_cache
from time import perf_counter
from uuid import uuid4

from anthropic import APIError
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field, field_validator

from ai_bootcamp.rag import Answer, RagService

load_dotenv()
app=FastAPI(title='Bootcamp knowledge API',version='0.1.0')
header=APIKeyHeader(name='X-API-Key',auto_error=False)
logger=logging.getLogger('bootcamp.requests')
lock=threading.Lock()


class AskRequest(BaseModel):
    question: str = Field(min_length=1,max_length=4000)

    @field_validator('question')
    @classmethod
    def nonblank(cls,value):
        if not value.strip(): raise ValueError('Question must contain text')
        return value


def require_key(key: str | None = Depends(header)):
    expected=os.getenv('BOOTCAMP_API_KEY')
    if not expected:
        raise HTTPException(503,'Service API key is not configured')
    if key is None or not secrets.compare_digest(key,expected):
        raise HTTPException(401,'Invalid API key')


@lru_cache(maxsize=1)
def get_service():
    return RagService()


@app.middleware('http')
async def request_log(request: Request,call_next):
    request_id=str(uuid4())
    started=perf_counter()
    response=await call_next(request)
    response.headers['X-Request-ID']=request_id
    # No body, query parameters, auth headers, or exception payloads in logs.
    logger.info('request id=%s method=%s status=%s duration_ms=%.1f',
        request_id,request.method,response.status_code,(perf_counter()-started)*1000)
    return response


@app.get('/health')
def health():
    return {'status':'ok'}


@app.post('/ask',response_model=Answer,dependencies=[Depends(require_key)])
def ask(body: AskRequest):
    try:
        # Local Qdrant permits only one open client per storage path.
        with lock:
            return get_service().ask(body.question)
    except (RuntimeError,FileNotFoundError,APIError):
        raise HTTPException(503,'Knowledge backend unavailable; check server configuration') from None
