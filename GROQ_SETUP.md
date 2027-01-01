# Groq setup for Days 10–15

The current RAG answer selector, RAGAS judge, FastAPI backend, LangGraph planner and invoice vision extractor use Groq. The original Day 4 chat and Day 5 triager retain their historical Anthropic interface.

## Local configuration

Create or edit the ignored repository `.env` file locally:

```dotenv
GROQ_API_KEY=
GROQ_MODEL=openai/gpt-oss-20b
GROQ_VISION_MODEL=qwen/qwen3.8-27b
BOOTCAMP_API_KEY=
```

Fill in your own Groq key after the equals sign. It is not committed or printed. `BOOTCAMP_API_KEY` is a separate local credential protecting `/ask`. Langfuse project keys are also separate and only needed for hosted tracing. A Groq key does not authenticate to Langfuse.

The model IDs were checked against Groq documentation during this update. Model availability and account permissions can change; override the model variables if needed. The default vision model supports image input and JSON mode, with at most three images per request. Rendered PDF pages are sent as PNG data URLs. Do not send private documents without authorization. The bundled invoices are synthetic fixtures.

## Run from the repository root

```sh
uv sync --all-extras
uv run --all-extras pytest -q
uv run --extra invoices day15/extract.py
uv run --extra invoices day15/extract.py --engine ocr
uv run --extra invoices day15/extract.py --engine vision
uv run -m ai_bootcamp.rag "How long is the IP-200 warranty?"
uv run --extra eval -m ai_bootcamp.evaluation --live --ragas
uv run --extra agent -m ai_bootcamp.agent "What is the status of T-001?"
uv run --extra api uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Rebuild the Day 8 heading index on a fresh checkout before using RAG. This computer's saved project includes the local index. Tesseract 5.4.0 is installed at `C:\Program Files\Tesseract-OCR\tesseract.exe`; executable discovery handles a shell whose PATH has not refreshed. On another computer, install Tesseract or set `TESSERACT_CMD` to its absolute executable path.

## Verified in this update

- Automatic/native-text extraction: 15 PDFs, 240/240 field matches, 13 validated and two queued.
- Forced Tesseract OCR: 15 PDFs, 240/240 field matches, 13 validated and two queued.
- The review cases are the deliberately wrong grand total and missing supplier GSTIN.
- 58 tests passed, including Groq SDK requests against a local mock transport, image encoding, schema rejection, missing-key handling, sanitized API failures and a complete calculator tool loop through the real graph.
- The Groq-backed RAGAS judge constructs successfully without making a request. Its pinned RAGAS compatibility wrapper emits a deprecation warning.
- Live Groq vision, answer generation, tool selection and judge scoring are pending a real local key. No live-model score is claimed. JSON mode still goes through Pydantic validation and invoice arithmetic checks.

Raw OCR fields and image/vision JSON use the same validation and review routing. Missing keys fail before a vision benchmark writes files, preserving existing results.

Docs: https://console.groq.com/docs/vision and https://docs.langchain.com/oss/python/integrations/chat/groq
