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

## Latest verified checks

- Native/automatic extraction, forced Tesseract OCR and live Groq vision each matched 240/240 fields across 15 synthetic invoices. Each queued the two deliberately invalid invoices.
- Live RAG retrieved expected evidence for 30/30 questions and emitted expected cited answers for 29/30. One altered quotation was rejected and returned as a refusal.
- All 30 Langfuse traces were retrieved through its API after export.
- Day 10 checks: 11/11; live API checks: 10/10; live agent conversations: 10/10.
- 59 regression tests passed, including the Groq/RAGAS multi-completion compatibility fix.
- RAGAS has three completed case score sets. The configured model reached its observed 100-request daily allowance; 27 cases remain. The partial means are explicitly labeled with their coverage.
- Quiz 2 was skipped at the user’s request.

See `logs/day10-15-live-checks.md` and `logs/day10-15-copy-paste.md` for the measured results. Resume checkpointed judging after adequate quota is available:

```sh
uv run --all-extras python scripts/run_live_checks.py judge
uv run --all-extras python scripts/write_live_report.py
```

The RAGAS wrapper sends separate Groq requests for independent completions (`bypass_n=True`), and its local limiter defaults to 0.14 requests/second. `GROQ_JUDGE_RPS` can be adjusted within your account’s actual limit. Judging stops and checkpoints when the service reports a daily quota error. It does not regenerate completed golden answers or scored judge cases on resume. The pinned RAGAS compatibility wrapper emits a deprecation warning.

Docs: https://console.groq.com/docs/vision and https://docs.langchain.com/oss/python/integrations/chat/groq
