# Week 2 retrospective

## Built and verified

- Day 7: 50 FAQ embeddings; recorded historical hit-rate@3 9/10.
- Day 8: three sample PDFs, source/page/section metadata, fixed and heading chunk comparison.
- Day 9: fresh dense/hybrid/rerank benchmark; each 10/10 on the ten sample queries.
- Day 10: cited extractive RAG, threshold checks, input masking and five injection boundary tests.
- Day 11: 30-question golden set, local results and metadata traces; context precision fix measured at 0.6206 → 1.0000.

## What to keep

Freeze labels before measuring. Preserve source metadata through ingestion. Report failures and distinguish local deterministic checks from live model evaluation.

## What to improve

The development questions are closely tied to the sample documents. Add independently authored paraphrases, Tamil review, multi-source cases and unanswerable questions. Expand masking before using sensitive material. Evaluate recall loss when only one context is retained.

## Pending human/external work

The official Quiz 2 questions or quiz link are not present in the supplied guide. No official quiz has been taken and no score is claimed. `revision.md` provides a practice study guide only. Group stand-up/retro and the shared Daily Task Sheet require the participants; no attendance, sheet entry or peer review is claimed. The blog is a local draft, not a publication.

Live RAGAS and visible Langfuse traces need credentials. They remain explicit blockers rather than invented results.
