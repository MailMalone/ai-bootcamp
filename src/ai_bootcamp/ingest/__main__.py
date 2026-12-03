import argparse
from hashlib import sha256
import json
import re

import pymupdf

from ai_bootcamp.retrieval import ROOT, store


DOCUMENTS = ROOT / 'day8' / 'documents'


def windows(text: str, size: int = 90, overlap: int = 15):
    words = text.split()
    for start in range(0, len(words), size - overlap):
        yield ' '.join(words[start:start + size])
        if start + size >= len(words):
            break


def parse_pdf(path):
    with pymupdf.open(path) as document:
        margins = [
            {
                line.strip()
                for block in page.get_text('blocks')
                if block[3] < 125 or block[1] > 780
                for line in block[4].splitlines()
            }
            for page in document
        ]
        repeated = set.intersection(*margins) if len(margins) > 1 else set()
        for number, page in enumerate(document, 1):
            tables = page.find_tables().tables
            boxes = [pymupdf.Rect(table.bbox) for table in tables]
            sections = []
            heading = 'Unlabeled section'
            lines = []
            for block in page.get_text('dict', sort=True)['blocks']:
                if block['type'] != 0 or any(box.contains(pymupdf.Rect(block['bbox'])) for box in boxes):
                    continue
                for line in block['lines']:
                    text = ''.join(span['text'] for span in line['spans']).strip()
                    if not text or text in repeated or re.fullmatch(r'Page \d+(?: of \d+)?', text):
                        continue
                    if max(span['size'] for span in line['spans']) >= 13:
                        if lines:
                            sections.append((heading, '\n'.join(lines)))
                        heading, lines = text, []
                    else:
                        lines.append(text)
            if lines:
                sections.append((heading, '\n'.join(lines)))
            for table in tables:
                cells = [' | '.join(cell or '' for cell in row) for row in table.extract()]
                sections.append(('Reference table', '\n'.join(cells)))
            if not sections:
                raise ValueError(f'{path.name}, page {number}: no text layer. OCR is required.')
            yield number, sections


def ingest(strategy: str) -> list[dict]:
    records = []
    paths = sorted(DOCUMENTS.glob('*.pdf'))
    if len(paths) != 3:
        raise ValueError('Place exactly three PDF manuals in day8/documents')
    for path in paths:
        document_id = sha256(path.read_bytes()).hexdigest()[:16]
        for page, sections in parse_pdf(path):
            groups = sections if strategy == 'heading' else [('Whole page', '\n'.join(h + '\n' + t for h, t in sections))]
            for section_index, (heading, text) in enumerate(groups):
                # Long sections use the same bounded windows as fixed-size chunking.
                for index, chunk in enumerate(windows(heading + '\n' + text)):
                    records.append({
                        'id': f'{document_id}:{strategy}:{page}:{section_index}:{index}',
                        'document_id': document_id, 'source': path.name, 'page': page,
                        'section': heading, 'strategy': strategy, 'text': chunk,
                    })
    store('manuals_' + strategy, records)
    output = ROOT / '.retrieval'
    output.mkdir(exist_ok=True)
    (output / f'{strategy}_chunks.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{strategy}: stored {len(records)} chunks from {len(paths)} PDFs.')
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description='Parse, chunk, embed and store three PDFs.')
    parser.add_argument('--strategy', choices=['fixed', 'heading'], required=True)
    args = parser.parse_args()
    ingest(args.strategy)


if __name__ == '__main__':
    main()
