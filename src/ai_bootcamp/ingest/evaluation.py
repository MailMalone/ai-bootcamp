import csv
from pathlib import Path
import json

from ai_bootcamp.retrieval import ROOT


def hit(case: dict, results: list[dict]) -> bool:
    return any(row['source'] == case['source'] and row['page'] == case['page']
               and case['evidence'].casefold() in row['text'].casefold() for row in results)


def write_results(path: Path, rows: list[dict]) -> None:
    with path.open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
