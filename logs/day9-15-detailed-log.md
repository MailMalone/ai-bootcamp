# Day 9–15 implementation and publication log

All seven branches are published and all seven pull requests are open. Each PR has exactly one new commit relative to its base. The PRs are stacked in day order.

## Timestamp and publication record

The final instruction replaced the hourly publication plan. Both Git author and committer timestamps were intentionally set to **31 December 2026, 1 PM through 7 PM IST**, one hour apart. Implementation, validation, pushes and PR creation actually occurred on **1 January 2027**. Git timestamps do not represent historical execution or test times. No scheduled automation was created.

The final atomic push ran from **01 Jan 2027, 01:11:44 PM IST** to **01 Jan 2027, 01:11:48 PM IST**. Day 9 had been pushed earlier in this session and its open PR was updated after the requested timestamp rewrite. The other six branches were created remotely in the atomic push. Day 9 used an exact force-with-lease check; the six new remote refs were required to be absent. The existing main branch was not changed.

| Day | Author and committer time, 31 Dec IST | Commit | Branch | PR | Base |
| --- | --- | --- | --- | --- | --- |
| 9 | 1:00 PM | [`69616bc`](https://github.com/MailMalone/ai-bootcamp/commit/69616bc481c088414c139968094542805de530e9) | `feat/day9-hybrid-retrieval` | [#8](https://github.com/MailMalone/ai-bootcamp/pull/8) | `main` |
| 10 | 2:00 PM | [`ab5942e`](https://github.com/MailMalone/ai-bootcamp/commit/ab5942e1ff9d089cfb00e3c37b2976428a56880c) | `feat/day10-grounded-rag` | [#9](https://github.com/MailMalone/ai-bootcamp/pull/9) | `feat/day9-hybrid-retrieval` |
| 11 | 3:00 PM | [`8b0e784`](https://github.com/MailMalone/ai-bootcamp/commit/8b0e784b7e0134c5f2158f100e0352efc4bf1bc3) | `feat/day11-evals-observability` | [#10](https://github.com/MailMalone/ai-bootcamp/pull/10) | `feat/day10-grounded-rag` |
| 12 | 4:00 PM | [`c1b235e`](https://github.com/MailMalone/ai-bootcamp/commit/c1b235e87b95dcb95daa79b8acb1263e57ca849b) | `feat/day12-week2-retro` | [#11](https://github.com/MailMalone/ai-bootcamp/pull/11) | `feat/day11-evals-observability` |
| 13 | 5:00 PM | [`ffb3284`](https://github.com/MailMalone/ai-bootcamp/commit/ffb328407e38aef8f8c97dd40872b4161f65fba1) | `feat/day13-fastapi-service` | [#12](https://github.com/MailMalone/ai-bootcamp/pull/12) | `feat/day12-week2-retro` |
| 14 | 6:00 PM | [`6397c8c`](https://github.com/MailMalone/ai-bootcamp/commit/6397c8ca0962322382204f017ca286ff59a48f15) | `feat/day14-langgraph-agent` | [#13](https://github.com/MailMalone/ai-bootcamp/pull/13) | `feat/day13-fastapi-service` |
| 15 | 7:00 PM | [`495a040`](https://github.com/MailMalone/ai-bootcamp/commit/495a04009e46b6ae12f6ebdc07a7fa32b42d6e5e) | `feat/day15-invoice-extraction` | [#14](https://github.com/MailMalone/ai-bootcamp/pull/14) | `feat/day14-langgraph-agent` |

## Day-by-day work and learning

### Day 9 — hybrid retrieval

**Did:** Adds BM25+dense reciprocal-rank fusion and a cross-encoder reranking 20 candidates to five. Includes ten frozen English/Tamil/mixed queries and per-query latency/results.

**Validation:** Fresh benchmark: all three methods scored 10/10 at hit-rate@3 and @5. Seven tests passed at this stage. Tamil wording still needs fluent-speaker review.

**Learned:** BM25 preserves exact model/code matches, while dense embeddings capture paraphrases. Reciprocal-rank fusion combines ranks without mixing raw score scales. Reranking added latency but did not improve the hit rate on this small set.

**Blocked / limits:** Tamil wording needs fluent-speaker review; the ten questions and invented documents are a development benchmark, not production evidence.

**Artifacts:** [`day9/benchmark.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day9-hybrid-retrieval/day9/benchmark.md), [`day9/results.csv`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day9-hybrid-retrieval/day9/results.csv), [`src/ai_bootcamp/hybrid.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day9-hybrid-retrieval/src/ai_bootcamp/hybrid.py), [`tests/test_hybrid.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day9-hybrid-retrieval/tests/test_hybrid.py).

**PR:** [https://github.com/MailMalone/ai-bootcamp/pull/8](https://github.com/MailMalone/ai-bootcamp/pull/8); created 01 Jan 2027, 01:00:09 PM IST. Open state, base branch, head SHA and one-commit count were verified through GitHub's API.

### Day 10 — grounded rag

**Did:** Adds retrieval-score refusal, PII pattern masking, exact source-quote validation and page citations. Records five known injection boundary checks and five relevance-threshold development cases.

**Validation:** 17 tests passed. Two relevant questions scored above 10 and three off-topic questions below -6. Live generation needs an Anthropic key and is unverified; denylist and masking are limited.

**Learned:** Verified source IDs and contiguous quotations make citations inspectable. Refusal needs a retrieval threshold and output validation. Known-attack denylist tests and PII regexes have limited coverage.

**Blocked / limits:** Live Claude generation was not run because no API key is configured. Pattern masking misses names, addresses and other sensitive information; the checks do not prove comprehensive injection safety or legal compliance.

**Artifacts:** [`day10/guardrails.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day10-grounded-rag/day10/guardrails.md), [`day10/threshold_checks.json`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day10-grounded-rag/day10/threshold_checks.json), [`src/ai_bootcamp/rag.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day10-grounded-rag/src/ai_bootcamp/rag.py), [`tests/test_rag.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day10-grounded-rag/tests/test_rag.py).

**PR:** [https://github.com/MailMalone/ai-bootcamp/pull/9](https://github.com/MailMalone/ai-bootcamp/pull/9); created 01 Jan 2027, 01:12:19 PM IST. Open state, base branch, head SHA and one-commit count were verified through GitHub's API.

### Day 11 — evals observability

**Did:** Adds 30 authored questions with source/evidence labels, local retrieval/citation measurements, a top-context precision fix, metadata traces, and opt-in RAGAS/Langfuse integrations.

**Validation:** 30/30 local retrieval hits and expected-evidence citations. Labeled context precision improved 0.6206 to 1.0000. 17 tests passed; live integration imports checked. Offline selector results are not RAGAS scores. RAGAS and visible Langfuse traces remain pending credentials.

**Learned:** Retrieval hit rate, local labeled context precision and model-judged answer quality are different measurements. Retaining one context improved the local precision measurement, with a possible recall cost on multi-source questions.

**Blocked / limits:** RAGAS judge scores and visible Langfuse traces remain pending Anthropic and Langfuse credentials. The 30 local answer checks use a deterministic selector, not a live LLM.

**Artifacts:** [`day11/golden_set.csv`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day11-evals-observability/day11/golden_set.csv), [`day11/local_results.csv`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day11-evals-observability/day11/local_results.csv), [`day11/eval_report.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day11-evals-observability/day11/eval_report.md), [`day11/traces.jsonl`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day11-evals-observability/day11/traces.jsonl), [`day11/run_status.json`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day11-evals-observability/day11/run_status.json), [`src/ai_bootcamp/evaluation.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day11-evals-observability/src/ai_bootcamp/evaluation.py).

**PR:** [https://github.com/MailMalone/ai-bootcamp/pull/10](https://github.com/MailMalone/ai-bootcamp/pull/10); created 01 Jan 2027, 01:12:22 PM IST. Open state, base branch, head SHA and one-commit count were verified through GitHub's API.

### Day 12 — week2 retro

**Did:** Adds an unpublished RAG week blog, retrospective, practice revision questions and a pipeline explanation. The documents distinguish measured local results from pending live validation.

**Validation:** Reviewed against the Day 7–11 artifacts. Official Quiz 2 questions/link were not supplied; the quiz was not taken and no score is claimed. Group activities and the shared task sheet were not submitted.

**Learned:** A useful retrospective preserves limitations and separates observations from claims. A perfect small development score should lead to harder independent questions, not a claim of universal accuracy.

**Blocked / limits:** Official Quiz 2 was not supplied or taken; no score is claimed. The blog remains a draft. No group attendance, shared-sheet entry or publication was performed.

**Artifacts:** [`day12/blog-draft.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day12-week2-retro/day12/blog-draft.md), [`day12/retro.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day12-week2-retro/day12/retro.md), [`day12/revision.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day12-week2-retro/day12/revision.md).

**PR:** [https://github.com/MailMalone/ai-bootcamp/pull/11](https://github.com/MailMalone/ai-bootcamp/pull/11); created 01 Jan 2027, 01:12:25 PM IST. Open state, base branch, head SHA and one-commit count were verified through GitHub's API.

### Day 13 — fastapi service

**Did:** Adds /health, /ask, Swagger/OpenAPI documentation, API-key authentication, body validation, request IDs, minimal request logs and serialized local vector-store access.

**Validation:** 27 tests passed, including ten API cases. A live loopback Uvicorn server returned HTTP 200 for /health, /docs and /openapi.json. The /ask tests inject a backend; live LLM answers require credentials. API tests skip if its optional extra is absent.

**Learned:** Authentication belongs in a dependency, health should work without the model, and logs should omit request contents and keys. Local Qdrant access needs serialization in this single-worker setup.

**Blocked / limits:** Live /ask generation requires credentials. HTTP behavior was tested with an injected backend. Multi-worker operation needs a server-backed store and production controls.

**Artifacts:** [`app/main.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day13-fastapi-service/app/main.py), [`tests/test_api.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day13-fastapi-service/tests/test_api.py), [`day13-api.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day13-fastapi-service/day13-api.md).

**PR:** [https://github.com/MailMalone/ai-bootcamp/pull/12](https://github.com/MailMalone/ai-bootcamp/pull/12); created 01 Jan 2027, 01:12:28 PM IST. Open state, base branch, head SHA and one-commit count were verified through GitHub's API.

### Day 14 — langgraph agent

**Did:** Adds a bounded Claude tool-calling graph with rag_search, ticket_lookup and an AST calculator. Ticket fixture access pauses for human approval. Includes a printed state trace and ten conversation records.

**Validation:** 37 tests passed, including ten scripted conversations running the real graph and interrupt/resume path. The planner and RAG tool responses are fixtures in these tests; live tool selection remains unverified without a key. Checkpoints are in memory. Agent tests skip if its optional extra is absent.

**Learned:** A state graph makes the tool loop and approval boundary visible. Tool-call limits bound runaway loops. AST parsing allows bounded arithmetic without arbitrary evaluation.

**Blocked / limits:** Ten conversations use a scripted planner and a fixture RAG response, while exercising the real graph. Live tool selection is unverified without a key. Ticket data is synthetic and checkpoints last only in memory.

**Artifacts:** [`src/ai_bootcamp/agent.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day14-langgraph-agent/src/ai_bootcamp/agent.py), [`tests/test_agent.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day14-langgraph-agent/tests/test_agent.py), [`day14/conversations.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day14-langgraph-agent/day14/conversations.md), [`day14/README.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day14-langgraph-agent/day14/README.md).

**PR:** [https://github.com/MailMalone/ai-bootcamp/pull/13](https://github.com/MailMalone/ai-bootcamp/pull/13); created 01 Jan 2027, 01:12:32 PM IST. Open state, base branch, head SHA and one-commit count were verified through GitHub's API.

### Day 15 — invoice extraction

**Did:** Adds 15 original PDF invoices, schema-based extraction, Decimal line/GST/total checks, an evidence-derived quality gate, per-field accuracy, review JSON, optional Tesseract/Claude vision paths and regression tests.

**Validation:** 49 tests passed across the final stack. Auto extraction matched 224/240 fields (93.33%); 12 invoices validated and three queued (raster OCR unavailable, incorrect total, missing GSTIN). Native and scanned previews visually checked. OCR recognition and vision accuracy remain unmeasured without Tesseract/API credentials. PDFs are marked binary to preserve bytes.

**Learned:** Correct field extraction and a valid invoice are separate checks. Decimal arithmetic caught the deliberately wrong total even though its printed fields were extracted correctly. Missing OCR and missing identifiers should route to review.

**Blocked / limits:** Tesseract is absent and vision needs an API key. OCR recognition and vision accuracy were not measured. The native parser supports the supplied template; GST checks are a limited fixture arithmetic exercise, not registration or legal validation.

**Artifacts:** [`day15/README.md`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day15-invoice-extraction/day15/README.md), [`day15/accuracy.csv`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day15-invoice-extraction/day15/accuracy.csv), [`day15/approval_queue.json`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day15-invoice-extraction/day15/approval_queue.json), [`day15/summary-auto.json`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day15-invoice-extraction/day15/summary-auto.json), [`day15/ground_truth.json`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day15-invoice-extraction/day15/ground_truth.json), [`day15/invoices/`](https://github.com/MailMalone/ai-bootcamp/tree/feat/day15-invoice-extraction/day15/invoices), [`src/ai_bootcamp/invoices.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day15-invoice-extraction/src/ai_bootcamp/invoices.py), [`tests/test_invoices.py`](https://github.com/MailMalone/ai-bootcamp/blob/feat/day15-invoice-extraction/tests/test_invoices.py).

**PR:** [https://github.com/MailMalone/ai-bootcamp/pull/14](https://github.com/MailMalone/ai-bootcamp/pull/14); created 01 Jan 2027, 01:12:35 PM IST. Open state, base branch, head SHA and one-commit count were verified through GitHub's API.

## Verification evidence

| Check | Actual outcome |
| --- | --- |
| Day 9 fresh benchmark | Dense, hybrid and reranked hit-rate@3/@5 all 10/10 |
| Day 9 warm CPU mean latency | Dense 60.0 ms; hybrid 46.6 ms; rerank 410.7 ms |
| Day 9 tests | 7 passed |
| Day 10 tests | 17 passed, including all five known injection boundary cases |
| Day 10 relevance threshold | Two relevant top logits >10; three off-topic logits below -6; threshold 0 |
| Day 11 local evaluation | 30/30 retrieval hits and expected-evidence citations; precision 0.6206 → 1.0000 |
| Day 11 optional integration imports | RAGAS 0.4.4, LangChain/Anthropic, Hugging Face and Langfuse imports succeeded |
| Day 13 HTTP tests | Total suite 27 passed, including ten API cases |
| Day 13 running server | Loopback /health, /docs and /openapi.json returned 200; temporary server stopped |
| Day 14 graph tests | Total suite 37 passed, including ten scripted graph conversations |
| Day 15 extraction | 15 result JSONs, 224/240 field matches, 12 validated and three review cases |
| Final complete test suite | `uv run --all-extras --locked pytest -q`: 49 passed |
| PDF review | Native and raster sample pages rendered and visually checked; binary Git attributes preserve PDF bytes |
| Git metadata | All seven author and committer timestamps matched the requested values |
| Git structure | One new commit per day relative to the preceding branch; Day 9 based on origin/main |
| Remote publication | All seven remote SHAs matched local SHAs after the atomic push |
| PR state | Seven open PRs, correct heads and bases, each one commit |
| Worktree | Clean on feat/day15-invoice-extraction |
| Whitespace/integrity | Full-stack diff check passed; Git connectivity check passed; old rewritten objects retained |

## Invoice review queue

| Invoice | Reason | Handling |
| --- | --- | --- |
| 13 | Raster-only PDF; OCR executable unavailable | No invented extraction; all 16 fields count as missing, human review required |
| 14 | Printed grand total is deliberately seven currency units too high | Fields extracted, arithmetic validation rejects it |
| 15 | Supplier GSTIN omitted | Fields extracted, identifier completeness check rejects it |

## Continue locally

From the repository root, use the following commands. Live options require the credentials documented in `.env.example`; no secrets were committed.

```sh
uv sync --all-extras
uv run --all-extras pytest -q
uv run -m ai_bootcamp.hybrid
uv run -m ai_bootcamp.rag "How long is the IP-200 warranty?"
uv run --extra eval -m ai_bootcamp.evaluation
uv run --extra eval -m ai_bootcamp.evaluation --live --ragas
uv run --extra api uvicorn app.main:app --host 127.0.0.1 --port 8000
uv run --extra agent -m ai_bootcamp.agent "What is the status of T-001?"
uv run --extra invoices day15/extract.py
```

The Day 8 heading index and local model caches already exist on this machine. See the repository README to rebuild them on another machine. Test outputs and actual trace timestamps were not backdated. The pre-rewrite commits are retained locally under `refs/codex-backups/day9-15-20270101/`.

Merge/review in Day 9 → 15 order. Each later PR targets the previous day so it displays that day’s changes. Retarget the next PR to main when needed after a predecessor is merged. No PR has been merged in this task.

## Sources consulted

- [Supplied daily guide, Days 9–15](https://claude.ai/artifact/7ycxkT3922FcQSZVHKd8sb#day-9), read in the browser.
- Referenced Codex thread `01a2091c-81df-78d3-859b-677e76c13709`, read through the thread tool; actual repository state then checked independently.
- Current FastAPI, LangGraph and RAGAS documentation through Context7.
- [Langfuse Python SDK](https://langfuse.com/docs/observability/sdk/overview), [Claude vision](https://platform.claude.com/docs/en/build-with-claude/vision), [Tesseract CLI](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html), [PyMuPDF image recipes](https://pymupdf.readthedocs.io/en/latest/recipes-images.html).
