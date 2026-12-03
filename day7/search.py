import argparse
import csv

from ai_bootcamp.retrieval import ROOT, read_json, search


def main() -> None:
    parser = argparse.ArgumentParser(description='Search FAQ embeddings or measure hit-rate@3.')
    parser.add_argument('query', nargs='?')
    args = parser.parse_args()
    if args.query:
        for hit in search('faqs', args.query):
            print(f"{hit['id']} ({hit['score']:.3f}) {hit['question']}\n{hit['answer']}\n")
        return

    rows = []
    for case in read_json(ROOT / 'day7' / 'queries.json'):
        hits = search('faqs', case['query'])
        ids = [hit['id'] for hit in hits]
        rows.append({**case, 'top3': '|'.join(ids), 'hit': case['expected_id'] in ids})
    with (ROOT / 'day7' / 'results.csv').open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=['query', 'expected_id', 'top3', 'hit'])
        writer.writeheader()
        writer.writerows(rows)
    hits = sum(row['hit'] for row in rows)
    print(f'Hit-rate@3: {hits}/{len(rows)} = {hits / len(rows):.2%}')


if __name__ == '__main__':
    main()
