import argparse
from collections import defaultdict
from functools import lru_cache
from time import perf_counter
import unicodedata

from rank_bm25 import BM25Okapi
import regex
from sentence_transformers import CrossEncoder

from ai_bootcamp.ingest.evaluation import hit, write_results
from ai_bootcamp.retrieval import ROOT, read_json, search, vectors


RERANKER = 'cross-encoder/mmarco-mMiniLMv2-L12-H384-v1'
COLLECTION = 'manuals_heading'


def tokenize(text: str) -> list[str]:
    # Keep Unicode combining marks and codes such as IP-200 in the same token.
    text = unicodedata.normalize('NFC', text).casefold()
    return regex.findall(r'[\p{L}\p{N}][\p{L}\p{M}\p{N}]*(?:-[\p{L}\p{M}\p{N}]+)*', text)


@lru_cache(maxsize=1)
def reranker() -> CrossEncoder:
    return CrossEncoder(RERANKER, device='cpu', max_length=512)


class Retriever:
    def __init__(self):
        self.chunks = read_json(ROOT / '.retrieval' / 'heading_chunks.json')
        self.bm25 = BM25Okapi([tokenize(row['text']) for row in self.chunks])

    def hybrid(self, query: str, dense: list[dict]) -> list[dict]:
        scores = self.bm25.get_scores(tokenize(query))
        indexes = sorted(range(len(scores)), key=lambda index: (-scores[index], self.chunks[index]['id']))
        lexical = [self.chunks[index] for index in indexes[:20] if scores[index] > 0]
        fused = defaultdict(float)
        records = {}
        for ranking in (dense, lexical):
            for rank, row in enumerate(ranking, 1):
                fused[row['id']] += 1 / (60 + rank)
                records[row['id']] = row
        ids = sorted(fused, key=lambda item: (-fused[item], item))[:20]
        return [{**records[item], 'score': fused[item]} for item in ids]

    def retrieve(self, query: str, mode: str = 'rerank') -> list[dict]:
        dense = search(COLLECTION, query, 20)
        if mode == 'dense':
            return dense[:5]
        candidates = self.hybrid(query, dense)
        if mode == 'hybrid':
            return candidates[:5]
        scores = reranker().predict([(query, row['text']) for row in candidates], show_progress_bar=False)
        return [{**row, 'rerank_score': float(score)} for score, row in sorted(zip(scores, candidates), key=lambda pair: (-float(pair[0]), pair[1]['id']))][:5]


def benchmark() -> None:
    cases = read_json(ROOT / 'day9' / 'queries.json')
    retriever = Retriever()
    vectors(['warmup'], query=True)
    reranker().predict([('warmup', 'warmup')], show_progress_bar=False)
    results = []
    summaries = []
    diagnostics = []
    for mode in ['dense', 'hybrid', 'rerank']:
        for number, case in enumerate(cases, 1):
            started = perf_counter()
            rows = retriever.retrieve(case['query'], mode)
            milliseconds = (perf_counter() - started) * 1000
            results.append({
                'mode': mode, 'query': case['query'], 'source': case['source'], 'page': case['page'],
                'evidence': case['evidence'], 'hit_at_3': hit(case, rows[:3]), 'hit_at_5': hit(case, rows),
                'latency_ms': round(milliseconds, 1), 'top5': '|'.join(row['id'] for row in rows),
            })
        subset = [row for row in results if row['mode'] == mode]
        h3 = sum(row['hit_at_3'] for row in subset)
        h5 = sum(row['hit_at_5'] for row in subset)
        average = sum(row['latency_ms'] for row in subset) / len(subset)
        summaries.append(f'| {mode} | {h3}/10 ({h3 / 10:.0%}) | {h5}/10 ({h5 / 10:.0%}) | {average:.1f} |')

    for case in [cases[0], cases[4]]:
        dense = search(COLLECTION, case['query'], 20)
        pool = retriever.hybrid(case['query'], dense)
        ranked = retriever.retrieve(case['query'])
        rank = next((i for i, row in enumerate(ranked, 1) if hit(case, [row])), None)
        diagnostics.append(f"- {case['query']} â€” expected evidence {'present' if hit(case, pool) else 'absent'} in the fused top 20, final rank {rank or 'outside top 5'}.")

    write_results(ROOT / 'day9' / 'results.csv', results)
    report = [
        '# Retrieval benchmark', '',
        'Ten frozen English, Tamil and mixed queries over the Day 8 heading collection. All modes use identical source chunks and the same relevance rule. A hit requires the expected source, page and evidence phrase.', '',
        '| Method | Hit-rate@3 | Hit-rate@5 | Mean query latency (ms) |',
        '| --- | --- | --- | --- |', *summaries, '',
        'Dense uses multilingual-e5-small. BM25 preserves Tamil combining marks and equipment codes. RRF uses k=60, merges the top 20 from each retriever, deduplicates by chunk ID and uses IDs to break ties. The cross-encoder scores the fused top 20 and returns five.', '',
        f'Reranker: {RERANKER}. Its multilingual training does not guarantee Tamil accuracy. The Tamil wording has not been reviewed by a fluent speaker.', '',
        'Latency is one local CPU run after warming both models, including Qdrant lookup and query encoding. Model download, model initialization and BM25 construction are excluded. These small fictional fixtures do not establish production accuracy.', '',
        '## Candidate inspection', '', *diagnostics, '',
        'The inspected exact-code and Tamil cases above show candidate availability and final position. The per-query CSV records every actual miss, including regressions after reranking.',
    ]
    (ROOT / 'day9' / 'benchmark.md').write_text('\n'.join(report) + '\n', encoding='utf-8')
    print('\n'.join(summaries))


def main() -> None:
    parser = argparse.ArgumentParser(description='Hybrid BM25 and dense retrieval with reranking.')
    parser.add_argument('query', nargs='?')
    parser.add_argument('--mode', choices=['dense', 'hybrid', 'rerank'], default='rerank')
    args = parser.parse_args()
    if not args.query:
        benchmark()
        return
    for row in Retriever().retrieve(args.query, args.mode):
        print(f"{row['source']} page {row['page']} â€” {row['section']}\n{row['text']}\n")


if __name__ == '__main__':
    main()
