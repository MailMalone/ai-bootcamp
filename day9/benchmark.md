# Retrieval benchmark

Ten frozen English, Tamil and mixed queries over the Day 8 heading collection. All modes use identical source chunks and the same relevance rule. A hit requires the expected source, page and evidence phrase.

| Method | Hit-rate@3 | Hit-rate@5 | Mean query latency (ms) |
| --- | --- | --- | --- |
| dense | 10/10 (100%) | 10/10 (100%) | 60.0 |
| hybrid | 10/10 (100%) | 10/10 (100%) | 46.6 |
| rerank | 10/10 (100%) | 10/10 (100%) | 410.7 |

Dense uses multilingual-e5-small. BM25 preserves Tamil combining marks and equipment codes. RRF uses k=60, merges the top 20 from each retriever, deduplicates by chunk ID and uses IDs to break ties. The cross-encoder scores the fused top 20 and returns five.

Reranker: cross-encoder/mmarco-mMiniLMv2-L12-H384-v1. Its multilingual training does not guarantee Tamil accuracy. The Tamil wording has not been reviewed by a fluent speaker.

Latency is one local CPU run after warming both models, including Qdrant lookup and query encoding. Model download, model initialization and BM25 construction are excluded. These small fictional fixtures do not establish production accuracy.

## Candidate inspection

- IP-200 E17 alarm என்றால் என்ன? — expected evidence present in the fused top 20, final rank 1.
- அவசர equipment fault response time என்ன? — expected evidence present in the fused top 20, final rank 1.

The inspected exact-code and Tamil cases above show candidate availability and final position. The per-query CSV records every actual miss, including regressions after reranking.
