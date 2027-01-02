# Day 13 API

Run from the repository root:

```sh
uv sync --extra api
uv run --extra api uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Set `BOOTCAMP_API_KEY` to a strong local value and `GROQ_API_KEY` for real answers. Do not commit either value. Rebuild the Day 8 heading index if needed. Open `http://127.0.0.1:8000/docs`; authorize using the `X-API-Key` scheme. POST `/ask` with `{"question":"How long is the IP-200 warranty?"}`. GET `/health` requires neither a model nor a key.

`uv run --extra api pytest -q` passed all 27 tests, including ten API cases: independent health, Swagger/OpenAPI, missing/wrong keys, valid cited response, three invalid question bodies, unconfigured key, and sanitized backend failure. API tests inject a backend to isolate HTTP behavior. A real Uvicorn server was also started on loopback and `/health`, `/docs` and `/openapi.json` returned HTTP 200. Live `/ask` generation has subsequently passed the checks in the dated validation section below.

Request logs contain a random request ID, method, status and elapsed time. They omit question bodies, query strings and authentication headers. A response header carries the request ID. A process-local lock serializes local Qdrant access; the service is for a single local worker. Use a server-backed vector store before adding workers or replicas. The sample API has no rate limiting or public deployment configuration.

<!-- LIVE_VALIDATION -->
## Live validation — 02 January 2027

Ten checks passed with the actual Groq-backed service: health, docs, OpenAPI, missing/wrong keys, three invalid bodies, a grounded answer and an unrelated-question refusal. This live pass used an in-process HTTP client and real generation; the initial isolated tests and earlier loopback-server checks remain documented above. See `day13-live-results.json`.
<!-- /LIVE_VALIDATION -->
