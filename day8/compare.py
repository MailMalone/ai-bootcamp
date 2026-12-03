from ai_bootcamp.ingest.evaluation import hit, write_results
from ai_bootcamp.retrieval import ROOT, read_json, search


def main() -> None:
    cases = read_json(ROOT / 'day8' / 'queries.json')
    rows = []
    table = []
    examples = []
    for strategy in ['fixed', 'heading']:
        chunks = read_json(ROOT / '.retrieval' / f'{strategy}_chunks.json')
        hits = 0
        for case in cases:
            results = search('manuals_' + strategy, case['query'], 3)
            found = hit(case, results)
            hits += found
            rows.append({'strategy': strategy, 'query': case['query'], 'source': case['source'],
                         'page': case['page'], 'evidence': case['evidence'],
                         'top3': '|'.join(row['id'] for row in results), 'hit': found})
            if len(examples) < 2:
                examples.append(f"- {case['query']} — {strategy} {'hit' if found else 'miss'} on {case['source']}, page {case['page']}.")
        average = sum(len(row['text'].split()) for row in chunks) / len(chunks)
        table.append(f'| {strategy} | {hits}/10 ({hits / 10:.0%}) | {len(chunks)} | {average:.1f} |')
    write_results(ROOT / 'day8' / 'results.csv', rows)
    report = [
        '# Chunking comparison', '',
        'Three fictional training PDFs, the same ten frozen questions, multilingual-e5-small embeddings, cosine search, and top three results.', '',
        '| Strategy | Hit-rate@3 | Chunks | Average words per chunk |',
        '| --- | --- | --- | --- |', *table, '',
        'Fixed chunks use 90 whitespace-delimited words with 15 words of overlap. Heading chunks follow font-size headings on each page. Unlabeled and long sections fall back to the same bounded windows. Chunks never cross a page.', '',
        'A hit requires the expected source, page, and evidence phrase in a retrieved chunk. Source rows and returned IDs are in results.csv.', '',
        *examples, '',
        'Inspection found a text layer, large section headings, a repeating header and footer, and a ruled table on each page. Tables are extracted as rows. Empty pages fail with an OCR message.',
    ]
    (ROOT / 'day8' / 'comparison.md').write_text('\n'.join(report) + '\n', encoding='utf-8')
    print('\n'.join(table))


if __name__ == '__main__':
    main()
