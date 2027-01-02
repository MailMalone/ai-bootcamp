# Day 11 evaluation report

## Dataset and scope

`golden_set.csv` contains 30 authored equipment-support questions, expected evidence spans, source filenames, pages and chunk IDs. Every answer is checked against the source chunk when creating the dataset. The questions are development fixtures derived from invented manuals; they are not an independently labeled production test set. A fluent-speaker review is still pending for the separate Day 9 Tamil queries.

## Fresh measured local results

Command: `HF_HUB_OFFLINE=1 uv run --extra eval --locked -m ai_bootcamp.evaluation` (set the environment variable using your shell's syntax).

| Metric | Before | After |
| --- | ---: | ---: |
| Source + page + answer-span hit-rate@3 | 30/30 | 30/30 |
| Mean labeled context precision | 0.6206 | 1.0000 |
| Citation contains expected evidence | — | 30/30 |

The weakest local metric was context precision. Several non-answer chunks passed the relevance-score threshold when five were retained. Reducing the answer context to the strongest eligible chunk raised the measured precision on this set while preserving all 30 expected-answer citations. This trades evidence breadth for precision and may hurt questions requiring several sources. Test on an independent multi-source set before adopting it generally. The command makes both measurements from the same retrieval run.

The local run uses a deterministic selector returning the first source quotation. It measures retrieval and citation plumbing, not live model faithfulness or answer quality. `local_results.csv`, `traces.jsonl` and `offline_run_status.json` preserve that initial output; `run_status.json` now records the latest live status. Traces contain case IDs, counts, timings and refusal status, without raw questions or source text.

## RAGAS and Langfuse status

| Required artifact | Status |
| --- | --- |
| 30-row golden set | Complete |
| Local before/after evaluation | Complete |
| RAGAS faithfulness | Partial: 1.0000 across 3 scored cases; daily quota reached |
| RAGAS answer relevancy | Partial: 0.9721 across 3 scored cases; daily quota reached |
| RAGAS context precision | Partial: 1.0000 across 3 scored cases; daily quota reached |
| Visible Langfuse traces | Verified: 30/30 live traces read back through the API |

The RAGAS 0.4 compatibility API and all live integrations import successfully in the locked environment. The compatibility metrics emit deprecation notices but remain supported in the pinned `<0.5` range. No judge score is fabricated. To run live generation and all three judge metrics:

```sh
uv sync --extra eval
uv run --extra eval -m ai_bootcamp.evaluation --live --ragas
```

Set `GROQ_API_KEY` locally. To submit metadata traces, also set `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` and the correct regional `LANGFUSE_BASE_URL`. The script performs an authentication check, submits spans and flushes before exiting. Confirm ingestion in your own dashboard; read-back receipts are saved in `langfuse_receipts.json`; dashboard links are in the ignored local-only `langfuse_trace_links.json`. RAGAS sends sample manual content and generated answers to the configured Groq judge; only use approved data.

References: [RAGAS metrics](https://docs.ragas.io/en/stable/), [Langfuse SDK instrumentation](https://langfuse.com/docs/observability/sdk/overview).

<!-- LIVE_VALIDATION -->
## Live validation — 02 January 2027

Live Groq generation retrieved expected evidence for 30/30 questions and returned expected cited answers for 29/30. G08 was refused because the model altered a source quotation; the exact-text guardrail rejected it. All 30 traces were read back from Langfuse. RAGAS has three completed cases: faithfulness=1.0000 (3 cases), answer_relevancy=0.9721 (3 cases), context_precision=1.0000 (3 cases). The 100-requests-per-day allowance for the configured model blocked the remaining 27 cases. These are partial judge aggregates, not 30-case scores. Completed results and resume commands are in `../logs/day10-15-live-checks.md`.
<!-- /LIVE_VALIDATION -->
