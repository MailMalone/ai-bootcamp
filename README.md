# AI Bootcamp

This repository holds my AI Studio Bootcamp exercises. The Day 1 starter is a Python command-line app that prints a greeting so you can verify your development setup.

## Setup and run

Install Python 3.12 and [uv](https://docs.astral.sh/uv/). From the repository root, run:

```sh
uv sync
uv run ai-bootcamp
```

Expected output:

```text
Hello from ai-bootcamp!
```

The starter runs without API keys. When an exercise needs credentials, copy `.env.example` to `.env` and fill in the values locally. Keep `.env` out of Git.

## Day 2 — Validate service tickets

Use a UTF-8 CSV with these required columns. The service date uses `YYYY-MM-DD`. Status is `open`, `in_progress`, or `closed`.

```csv
ticket_id,service_date,status
001,2026-11-24,open
```

Save the example as `tickets.csv`, run `uv run python`, then enter:

```python
from pathlib import Path
from tickets import load_tickets

tickets, errors = load_tickets(Path("tickets.csv"))
```

The loader returns two lists. Each invalid row is reported by its record number, field, and first validation error. The header counts as record 1. An empty or header-only file returns two empty lists.

Run the tests with `uv run pytest -v`.

## Day 3 — Analyze vendor payments in PostgreSQL

Start a fresh PostgreSQL 16 container and run the scripts from the repository root:

```sh
docker run -d --name bootcamp-day3 --network none -e POSTGRES_HOST_AUTH_METHOD=trust -e POSTGRES_DB=bootcamp_day3 postgres:16-alpine
docker cp day3 bootcamp-day3:/tmp/day3
docker exec bootcamp-day3 pg_isready -U postgres -d bootcamp_day3
docker exec -w /tmp/day3 bootcamp-day3 psql -X -U postgres -d bootcamp_day3 -v ON_ERROR_STOP=1 -f load.sql -f queries.sql -f index.sql
```

Run the last command once PostgreSQL reports that it is accepting connections. The load should report 123 rows. See the [five findings](day3/insights.md) and the [index comparison](day3/insights.md#index-comparison).

The CSV comes from the [reference bootcamp's Day 3 branch](https://github.com/PranavBShenoy/ai-studio-bootcamp/blob/3631f2b7ee07606d72029e57ae8416f05d16f336/vendor_payments.csv).

## Day 4 — Streaming Claude chat

From the repository root, copy `.env.example` to `.env` if you do not have one, then set `ANTHROPIC_API_KEY` in `.env`. Run:

```sh
uv sync
uv run python -m ai_bootcamp.chat
```

Type `quit` or press Ctrl+C to exit. The chat keeps the last five completed turns in memory. Each completed reply adds a row to the local `cost_log.csv` with the model, token counts, and estimated cost in USD. The estimate uses $1 per million input tokens and $5 per million output tokens. [Claude Haiku 4.5 pricing](https://platform.claude.com/docs/en/models/haiku-4-5/overview)

The API key has not been provided yet, so live API testing has not been done.

## Day 5 — Triage equipment complaints

Run the triager with an API key in `.env`:

```sh
uv sync
uv run ai-triage "The ventilator stopped during use and the backup is not working."
uv run ai-triage --evaluate
```

The first command returns schema-validated JSON. The evaluation command scores the same 20 labeled complaints with prompts v1 and v2, saves each result in `day5/accuracy.csv`, and resumes from saved rows if interrupted. The overall score counts a case as correct only when all four output fields match the expected values.

The Anthropic API key has not been provided, so live triage and the 20 sample evaluation have not been run. The accuracy sheet has blank predictions and scores until an API key is available.

## Day 7 — FAQ vector search

```sh
uv sync
uv run day7/embed.py
uv run day7/search.py
uv run day7/search.py "How do I track a repair?"
```

The first run downloads `intfloat/multilingual-e5-small` for CPU embeddings. Qdrant runs locally and persists vectors in the ignored `.retrieval/` folder. No API key is required. Run one retrieval command at a time because local Qdrant locks its storage directory.

The 50 fictional FAQs have stable IDs and source labels. Ten questions were fixed before retrieval. The measured hit-rate@3 was **9/10 (90%)**. See `day7/results.csv` for the returned IDs. The repair-progress question missed FAQ006, showing a limitation on this paraphrase.

## Day 8 — PDF ingestion and chunking

```sh
uv sync
uv run -m ai_bootcamp.ingest --strategy fixed
uv run -m ai_bootcamp.ingest --strategy heading
uv run day8/compare.py
```

The three PDFs in `day8/documents/` are original fictional training fixtures with four pages each. Their equipment codes, procedures and policy numbers are invented for retrieval practice. They include headings and tables. They are not clinical or manufacturer guidance.

Each chunk carries a stable ID, document hash, source filename, page, section and strategy. Text-only ingestion raises an error on pages that need OCR. The two collections use the same local embedding model. See `day8/comparison.md` and `day8/results.csv` for measured results. Generated chunks and Qdrant collections stay in `.retrieval/` and can be rebuilt using the commands above.

## Day 9 — Hybrid retrieval and reranking

Build the Day 8 heading index first, then run:

```sh
uv sync
uv run -m ai_bootcamp.hybrid
uv run -m ai_bootcamp.hybrid "IP-200 E17 alarm என்றால் என்ன?" --mode rerank
```

The benchmark compares dense retrieval, BM25 plus dense RRF, and a cross-encoder reranking the fused top 20 down to five. It reuses the same stored chunks and ten fixed Tamil/English queries. See `day9/benchmark.md` for hit rates, latency and candidate inspection, and `day9/results.csv` for each query. All three methods scored 10/10 at both cutoffs on these fictional fixtures. The Tamil wording still needs review by a fluent speaker.

The days build in order. Day 8 uses the Day 7 embedding and storage code, and Day 9 uses the Day 8 heading collection. The first run downloads the local embedding and reranking models, so it needs internet access and disk space for their caches.

## Day 10 — Grounded RAG

`uv run -m ai_bootcamp.rag "How long is the IP-200 warranty?"` returns validated source quotations and page citations. Set `GROQ_API_KEY` for live generation. See `day10/guardrails.md` for the five tested attacks, measured threshold checks, PII masking scope, and limitations. Live generation has now been checked; see `logs/day10-15-live-checks.md`.

## Day 11 — Evals and observability

`uv run --extra eval -m ai_bootcamp.evaluation` runs 30 local retrieval/citation checks with an offline selector. Add `--live --ragas` for real generation and judge scores after configuring credentials. See `day11/eval_report.md` for measured results, the top-context fix, and unrun integrations.

## Day 12 — Week 2 review

See `day12/blog-draft.md`, `day12/retro.md`, and `day12/revision.md`. The blog is unpublished. The official Quiz 2 has not been supplied or taken; no score is claimed.

## Day 13 — FastAPI service

Run `uv run --extra api uvicorn app.main:app` from the repository root. `/health` and `/docs` are public locally; `/ask` requires `X-API-Key`. See `day13-api.md` for setup, validation and deployment limits.

## Day 14 — LangGraph agent

`uv run --extra agent -m ai_bootcamp.agent "What is the status of T-001?"` starts the tool loop. Ticket lookups interrupt for human approval; the CLI prints the state trace. See `day14/conversations.md` for ten executed scripted checks and `day14/README.md` for scope and live-model status.

## Day 15 — Invoice extraction

`uv run --extra invoices day15/extract.py` processes 15 sample PDFs, validates line/tax/total arithmetic, writes per-field `accuracy.csv`, and queues uncertain or invalid invoices in `approval_queue.json`. Optional `--engine ocr` needs Tesseract; `--engine vision` needs a Groq key. See `day15/README.md` for the measured 100% field match rate on these fixtures, two review cases and limits.

Run all available tests with `uv run --all-extras pytest -q`. API and agent tests skip when their optional extras are absent.

## Current runtime — Groq and OCR

Day 10–15 generation, evaluation, agent planning and invoice vision now use `GROQ_API_KEY`. See `GROQ_SETUP.md` for local configuration and commands. Tesseract is installed on this computer; both native-text/automatic and forced OCR runs matched 240/240 invoice fields, with two deliberately invalid invoices queued. Live Groq vision also matched all 240 fields. Current live validation and the partial RAGAS quota blocker are recorded in `logs/day10-15-live-checks.md`. The earlier Day 4–5 exercises retain their original Anthropic interface.

## Live validation results

See `logs/day10-15-live-checks.md` for live RAG, verified Langfuse traces, API, agent and invoice checks. `logs/day10-15-copy-paste.md` contains individual-cell log entries. RAGAS judging is checkpointed at three completed cases because of the configured model’s daily quota. Quiz 2 was skipped at the user’s request.
