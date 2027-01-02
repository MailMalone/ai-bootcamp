# Day 15 — Invoice extraction and review

## Run

```sh
uv sync --all-extras
uv run --extra invoices day15/make_samples.py
uv run --extra invoices day15/extract.py
uv run --extra invoices day15/extract.py --engine ocr
uv run --extra invoices day15/extract.py --engine vision
uv run --all-extras pytest -q
```

The generator creates 15 original PDF invoices and a separate `ground_truth.json`. It uses synthetic supplier names, identifiers and amounts. They are not valid invoices and are not for payment, filing or clinical use. These generated labels are useful regression fixtures, not independently hand-labeled evidence of real-world extraction quality.

The `auto` pipeline extracts native PDF text, parses the fixture layout into Pydantic models, and uses Tesseract for raster pages when available. The vision engine renders pages and requests schema-shaped JSON from Groq. Every successful extraction goes through the same Decimal arithmetic and identifier checks. It never uses an LLM's self-reported confidence.

## Fresh local results

| Metric | Measured result |
| --- | ---: |
| Input invoices / JSON results | 15 / 15 |
| Fields matching document labels | 240 / 240 (100%) |
| Passed schema and arithmetic checks | 13 |
| Human review queue | 2 |

Invoice 13 is raster-only. Tesseract is now installed and successfully extracts all 16 fields from it. Both the automatic/native-text run and a forced Tesseract run across all 15 PDFs matched all 240 labeled fields. This is a controlled template regression result, not a production accuracy claim. Invoice 14 is read correctly but its stated grand total is intentionally seven currency units too high, so it is queued for `grand_total`. Invoice 15 omits its supplier GSTIN and is queued for `supplier_gstin_missing_or_malformed`.

`accuracy.csv` records every field, expected value, extracted value and correctness flag. JSON records are under `extracted/auto/`. `approval_queue.json` records the source filename, issues and extracted values. Reading fields correctly does not imply the invoice itself is valid: the bad total is a deliberate demonstration of that distinction.

The score is an interpretable quality gate: 1.0 only for complete validated data, 0.5 for an extracted invoice with validation issues, and 0 for extraction/schema failure. It is not a calibrated probability. Any score below 0.9 goes to review. There is no automated approval, payment or filing.

## Arithmetic scope and limits

Checks include quantity times unit price, sum of line totals, CGST/SGST split for same-state fixtures, IGST for different-state fixtures, zero mutually exclusive taxes, and grand total. Decimal half-up rounding uses two places with a one-paise tolerance. The samples supply their own tax rates; this code does not determine legal GST classification, exemptions, place-of-supply law, discounts, cess or rounding rules for every invoice. GSTIN is checked for shape and matching state prefix, not registration validity.

The native-text parser is intentionally limited to the generated labeled template. Unfamiliar layouts, missing fields and invalid schemas require review. Tesseract OCR has now been run across all 15 sample PDFs and matched 240/240 fields. Groq vision has now been run on all 15 fixtures and matched 240/240 fields, matching the native/automatic and Tesseract results on this controlled dataset. Use `GROQ_VISION_MODEL` to configure the vision model; the documented default accepts up to three images per request.

Validation: all 58 tests passed, including intra/interstate maths, line/tax/grand-total errors, GSTIN handling, forced OCR absence, and extraction of all 14 text PDFs. The native and raster sample previews were rendered and visually checked for readable, unclipped content.

References: [Tesseract CLI](https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html), [Groq vision](https://console.groq.com/docs/vision), [CBIC GST portal](https://cbic-gst.gov.in/).

<!-- LIVE_VALIDATION -->
## Live validation — 02 January 2027

Live Groq vision matched 240/240 labeled fields across all 15 sample PDFs. Native/automatic extraction and forced Tesseract OCR also matched 240/240. All three paths validated 13 invoices and queued the deliberately incorrect total and missing supplier GSTIN. These controlled-template results do not establish production accuracy. See `summary-vision.json`, `accuracy-vision.csv` and `approval_queue-vision.json`.
<!-- /LIVE_VALIDATION -->
