# Week 2 revision — practice, not an official quiz submission

Official Quiz 2 status: pending; no questions, submission link or score supplied.

1. What does an embedding capture? A learned vector representation used to rank semantic similarity; similarity is not factual proof.
2. Why keep source and page metadata? To inspect retrieved evidence, define relevance labels and construct traceable citations.
3. What can BM25 add? Exact keyword and equipment-code matches that dense retrieval may miss.
4. How does RRF combine rankings? Sum `1 / (k + rank)` across rankings, deduplicating document IDs.
5. Why rerank only candidates? Cross-encoders process query-document pairs and cost more than vector lookup.
6. Does a 10/10 retrieval result prove good answers? No. The sample is small and answer generation needs its own evaluation.
7. What does faithfulness measure? Whether answer claims are supported by the retrieved context.
8. What does answer relevance measure? Whether the response addresses the question; a relevant response can still be unsupported.
9. What does context precision measure? The usefulness/relevance of retrieved evidence, with the definition depending on the chosen metric.
10. Why refuse on weak evidence? To avoid presenting unsupported output as a grounded answer.
11. Why is source injection difficult? Retrieved documents contain useful data mixed with potentially hostile instructions.
12. Why trace runs? To inspect timings, retrieval decisions and failure modes while minimizing retained sensitive data.

60-second pipeline explanation: validate and mask the question; retrieve dense and BM25 candidates; fuse and rerank; filter weak or suspicious evidence; select source quotations; validate IDs and exact text; emit citations or refuse; record minimal observability metadata; evaluate against fixed labels.
