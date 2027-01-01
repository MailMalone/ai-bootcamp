# Groq and OCR follow-up

The original Day 15 run processed all 15 files but could not read the raster-only invoice because Tesseract was absent. Fourteen native-text files were parsed, 224/240 fields matched, and three invoices were queued. The arithmetic and review pipeline itself was already runnable.

Tesseract 5.4.0 has now been installed. Both automatic/native-text extraction and forced OCR across all 15 PDFs matched 240/240 fixture fields. Thirteen invoices passed validation. Only the intentionally incorrect grand total and missing supplier GSTIN remain queued.

All current Day 10–15 model calls now use Groq: grounded RAG, the FastAPI backend, the RAGAS judge, the LangGraph planner and invoice vision. The legacy Day 4–5 demonstrations retain their original Anthropic interface. Groq model defaults are configurable through the ignored `.env` file. Langfuse still requires its own separate project credentials.

The code and local mock-transport tests are complete. Fifty-eight tests passed in the original working copy and again in a newly created environment inside this saved project directory. No Groq key was configured during this update, so no live vision or judge score is claimed. See `GROQ_SETUP.md` for commands and configuration.

`logs/day9-15-detailed-log.md` and `logs/day9-15-publication.json` preserve the initial publication record. Their older OCR metrics describe the initial run, before this follow-up. Current OCR results are in `day15/summary-auto.json` and `day15/summary-ocr.json`.

The seven original daily PRs and their requested timestamps remain intact. This follow-up uses a separate branch. Credentials in `.env` remain excluded from Git.
