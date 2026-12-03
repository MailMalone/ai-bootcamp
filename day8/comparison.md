# Chunking comparison

Three fictional training PDFs, the same ten frozen questions, multilingual-e5-small embeddings, cosine search, and top three results.

| Strategy | Hit-rate@3 | Chunks | Average words per chunk |
| --- | --- | --- | --- |
| fixed | 10/10 (100%) | 24 | 72.6 |
| heading | 10/10 (100%) | 48 | 32.0 |

Fixed chunks use 90 whitespace-delimited words with 15 words of overlap. Heading chunks follow font-size headings on each page. Unlabeled and long sections fall back to the same bounded windows. Chunks never cross a page.

A hit requires the expected source, page, and evidence phrase in a retrieved chunk. Source rows and returned IDs are in results.csv.

- Where is the IP-200 serial number registered? — fixed hit on pump.pdf, page 1.
- What does IP-200 E17 mean? — fixed hit on pump.pdf, page 2.

Inspection found a text layer, large section headings, a repeating header and footer, and a ruled table on each page. Tables are extracted as rows. Empty pages fail with an OCR message.
