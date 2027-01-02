# Day 10–15 live validation — 02 January 2027

These are measured live Groq and Langfuse checks using the saved project and synthetic bootcamp fixtures. The original offline-selector results remain in their original files. No credentials are included in these logs.

| Check | Measured outcome |
| --- | --- |
| Day 10 functional and guardrail checks | 11/11 passed |
| Day 11 expected evidence at rank ≤3 | 30/30 |
| Day 11 expected cited answers | 29/30; one refusal |
| Day 11 Langfuse read-back | 30/30 traces visible through the API |
| Day 11 RAGAS cases evaluated | 3/30 — quota blocked |
| Day 12 blog, retro and revision notes | Present; quiz skipped at user request |
| Day 13 API with real Groq backend | 10/10 passed |
| Day 14 live model/tool conversations | 10/10 passed |
| Day 15 Groq vision field matches | 240/240 |
| Day 15 native/automatic and Tesseract OCR | Each matched 240/240 fixture fields |
| Day 15 validation/review | 13 validated; 2 queued |
| Regression suite | 59 tests passed, including the RAGAS/Groq completion-count fix |

## RAGAS scores

| Metric | Mean | Scored cases | Undefined cases |
| --- | ---: | ---: | ---: |
| faithfulness | 1.0000 | 3 | 0 |
| answer_relevancy | 0.9721 | 3 | 0 |
| context_precision | 1.0000 | 3 | 0 |

The table above is a partial checkpoint, not the final 30-case aggregate. The configured Groq judge reached its 100-requests-per-day allowance. Resume judging when the service allows more requests; the remaining cases have no completed score set.

## Findings by day

**Day 10:** Three equipment questions and one PII-containing question returned grounded source quotations; two unrelated questions were refused. Five known injection cases were blocked before generation. These five boundary checks do not prove resistance to novel attacks. Pattern masking is not complete anonymization.

**Day 11:** The live answer selector retrieved all 30 expected sources and produced 29 expected cited answers. G08 was refused although its evidence was available. A separate diagnostic replay showed the model inserting the word “preventive” into the source heading inside its quote; exact-quotation validation rejected that altered quote. The original 29/30 benchmark result is retained. All 30 traces were flushed and then retrieved from Langfuse. Dashboard links are in the local-only ignored file `day11/langfuse_trace_links.json`; that file is excluded from Git because its URL contains the Langfuse project credential identifier.

G04 additionally raised a judge/runtime TypeError before the quota was exhausted; its score set remains unscored and queued for retry. The first RAGAS attempt exposed a provider-compatibility bug: the wrapper passed `n=3` to Groq. `make_groq_judge()` now uses `bypass_n=True`, preserving three independent relevance generations as separate requests with `n=1`. A regression test reproduces the constraint with the real wrapper and mock SDK transport. A rate limiter paces judging below the observed 10-RPM account limit. No judge scores are fabricated for failed or undefined metrics.

**Day 12:** The blog draft, retrospective and revision notes were checked. The user explicitly requested skipping Quiz 2; no quiz was taken or score claimed. No attendance, peer review, sheet entry or publication is claimed.

**Day 13:** The API checks used the real RAG service and Groq generation, not a fake backend. Health, docs, OpenAPI, missing/wrong API keys, empty/whitespace/oversized questions, a grounded answer and a weak-evidence refusal all passed. Tests use an in-process HTTP client; the earlier loopback server checks are preserved in the original report.

**Day 14:** Ten conversations used the live model planner and real tools. Coverage includes arithmetic, division by zero, ticket lookup approval/denial/missing tickets, two RAG questions and clarification. Approval decisions were programmatically supplied to exercise the real interrupt/resume path on local ticket fixtures; no external tickets were created or modified.

**Day 15:** All 15 PDF invoices were processed through Groq vision and compared field by field with the saved labels. Both native/automatic extraction and forced OCR had already scored 240/240 and still use the same arithmetic validation. The two review cases are the deliberately wrong grand total and missing supplier GSTIN. These are controlled synthetic-template results, not a production or legal validation claim.

## Reproduce and resume

```sh
uv run --all-extras python scripts/run_live_checks.py golden
uv run --all-extras python scripts/run_live_checks.py judge
uv run --all-extras python scripts/run_live_checks.py traces
uv run --all-extras python scripts/run_live_checks.py day10
uv run --all-extras python scripts/run_live_checks.py agents
uv run --all-extras python scripts/run_live_checks.py api
uv run --all-extras python scripts/run_live_checks.py vision
uv run --all-extras pytest -q
uv run --all-extras python scripts/write_live_report.py
```

Golden generations, live agent conversations and per-case RAGAS scores checkpoint to JSON. Completed scored cases are reused on resume; failed cases can be retried. Undefined metrics remain blank/null and are reported with their coverage. Keys remain in the ignored `.env`.
