from ai_bootcamp.retrieval import ROOT, read_json, store


def main() -> None:
    faqs = read_json(ROOT / 'day7' / 'faqs.json')
    records = [{**faq, 'text': faq['question'] + '\n' + faq['answer']} for faq in faqs]
    store('faqs', records)
    print(f'Stored {len(records)} FAQ embeddings in local Qdrant.')


if __name__ == '__main__':
    main()
