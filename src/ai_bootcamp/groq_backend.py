"""Shared Groq configuration for the Day 10–15 runtime."""
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TEXT_MODEL = "openai/gpt-oss-20b"
DEFAULT_VISION_MODEL = "qwen/qwen3.8-27b"


def text_model():
    load_dotenv(ROOT / ".env")
    return os.getenv("GROQ_MODEL", DEFAULT_TEXT_MODEL).strip() or DEFAULT_TEXT_MODEL


def vision_model():
    load_dotenv(ROOT / ".env")
    return os.getenv("GROQ_VISION_MODEL", DEFAULT_VISION_MODEL).strip() or DEFAULT_VISION_MODEL


def require_key():
    load_dotenv(ROOT / ".env")
    if not os.getenv("GROQ_API_KEY", "").strip():
        raise RuntimeError("GROQ_API_KEY is required; set it in the ignored repository .env file.")


def get_client(*, timeout=45.0):
    require_key()
    return Groq(timeout=timeout, max_retries=2)


def json_completion(messages, *, model=None, max_tokens=4096):
    with get_client(timeout=60.0) as client:
        response = client.chat.completions.create(
            model=model or text_model(), messages=messages,
            temperature=0, max_completion_tokens=max_tokens,
            response_format={"type": "json_object"},
        )
    if not response.choices or response.choices[0].finish_reason != "stop":
        raise RuntimeError("Groq returned an incomplete JSON response.")
    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("Groq returned no JSON content.")
    return content
