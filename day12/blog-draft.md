# From vector search to grounded answers

A retrieval system can return relevant text and still give a poor answer. The second week of this bootcamp made that distinction concrete: I built a FAQ index, compared PDF chunking strategies, added hybrid retrieval, and then checked evidence selection separately from generated language.

The first index embedded 50 equipment FAQs locally and stored them in Qdrant. Nine of ten test questions retrieved the expected FAQ within the top three. The missed repair-progress question showed why a plausible example is not enough: stable document IDs and fixed relevance labels make misses visible.

The PDF exercise preserved each chunk's source filename, page and section. Fixed-size and heading-based chunks both reached 10/10 on the ten sample questions. Heading chunks were smaller and more focused, but that is evidence about these three invented manuals, not proof that heading chunking wins on arbitrary PDFs. Scanned documents also need a separate OCR path.

Hybrid retrieval brought together two useful signals. Dense embeddings match meaning across wording; BM25 rewards exact terms such as equipment codes. Reciprocal-rank fusion combines their ranked lists without pretending their raw scores share a scale. A cross-encoder then evaluates the fused candidates in the context of the question. All three methods reached 10/10 on the small mixed Tamil/English benchmark, so the honest result is that the added complexity did not improve the measured hit rate here. Reranking was slower. Tamil wording still needs a fluent speaker's review.

Grounding required another layer. The answer pipeline masks supported sensitive patterns, rejects known suspicious instructions, drops evidence below a reranker threshold, and asks the model for exact quotations. Code verifies the source IDs and quotations before constructing page citations. A citation can be syntactically correct while irrelevant, so exact matching does not replace semantic evaluation. The five known injection cases exercise boundaries; they do not demonstrate comprehensive security. Pattern masking also misses names and many other sensitive details.

The 30-question local evaluation exposed a narrower problem: too many eligible chunks diluted context precision. Keeping the strongest context raised the labeled local precision from 0.6206 to 1.0000 while retaining 30/30 expected evidence citations. That result comes from a deterministic source selector. Live Claude answer quality, RAGAS judge metrics and Langfuse ingestion remain unverified because no credentials are configured. A useful next test would add independent multi-source questions, unrelated requests and adversarial documents before comparing the one-context and multi-context policies again.

The main lesson is to keep claims matched to the measurement. Retrieval hit rate, grounded citation checks and model-judged answer quality answer different questions. A clear report should say which one ran, preserve the failures and explain the sample's limits.

Draft only. Not published. The equipment documents and codes are invented training fixtures.
