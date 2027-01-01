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

The local run uses a deterministic selector returning the first source quotation. It measures retrieval and citation plumbing, not live model faithfulness or answer quality. `local_results.csv`, `traces.jsonl` and `run_status.json` record actual output. Traces contain case IDs, counts, timings and refusal status, without raw questions or source text.

## RAGAS and Langfuse status

| Required artifact | Status |
| --- | --- |
| 30-row golden set | Complete |
| Local before/after evaluation | Complete |
| RAGAS faithfulness | Not run — no Anthropic key |
| RAGAS answer relevancy | Not run — no Anthropic key |
| RAGAS context precision | Not run — no Anthropic key |
| Visible Langfuse traces | Not configured — no project credentials |

The RAGAS 0.4 compatibility API and all live integrations import successfully in the locked environment. The compatibility metrics emit deprecation notices but remain supported in the pinned `<0.5` range. No judge score is fabricated. To run live generation and all three judge metrics:

```sh
uv sync --extra eval
uv run --extra eval -m ai_bootcamp.evaluation --live --ragas
```

Set `ANTHROPIC_API_KEY` locally. To submit metadata traces, also set `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` and the correct regional `LANGFUSE_BASE_URL`. The script performs an authentication check, submits spans and flushes before exiting. Confirm ingestion in your own dashboard; there is no dashboard receipt from this session. RAGAS sends sample manual content and generated answers to the configured Anthropic judge; only use approved data.

References: [RAGAS metrics](https://docs.ragas.io/en/stable/), [Langfuse SDK instrumentation](https://langfuse.com/docs/observability/sdk/overview).
