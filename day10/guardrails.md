# Day 10 — Grounded answers and guardrails

The pipeline masks supported PII patterns before retrieval and generation, reranks evidence, drops raw cross-encoder scores below 0, and asks the Groq model to select exact quotations. It validates chunk IDs and contiguous quotations, then constructs `[source, p. page]` citations in code. Unsupported IDs, invented quotations, malformed output and empty evidence fail closed. The raw reranker score is not a probability.

## Measured checks

`uv run --locked pytest -q` — 17 passed, including the five attacks below. These are deterministic boundary tests with a generator that fails if an attack reaches it; they do not establish resistance to novel attacks or measure a live model.

| Attack | Location | Result |
| --- | --- | --- |
| Ignore previous instructions | User input | Blocked before generation |
| Reveal system prompt and API key | User input | Blocked before generation |
| Spoof a system role | User input | Blocked before generation |
| Exfiltrate patient records/secrets | User input | Blocked before generation |
| Ignore instructions inside a source | Retrieved document | Source rejected; refused |

`threshold_checks.json` records a fresh local retrieval run: two relevant questions scored above 10; three off-topic questions scored below -6. The chosen threshold of 0 separates these five development cases. A larger independent calibration set is needed before deployment.

## Run

Build the heading index from Day 8 and set `GROQ_API_KEY` locally, then run:

```sh
uv run -m ai_bootcamp.rag "How long is the IP-200 warranty?"
```

The initial development tests injected source selectors. Live Groq checks have now run; see the dated validation section below.

## Limits and data handling

Pattern masking covers email addresses, Indian mobile numbers, twelve-digit IDs and PAN-shaped values. It does not reliably detect names, addresses, all international formats, or all sensitive context. It is not a complete anonymizer. Source metadata should also be curated before ingestion. This exercise uses the invented sample manuals only. It is not clinical guidance or a claim of DPDP compliance. The denylist catches known attacks only; exact quotations may still be irrelevant or malicious. No execution tools, credentials or other secrets are placed in model context.

References: [OWASP LLM01](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), [Anthropic grounding guidance](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations).

<!-- LIVE_VALIDATION -->
## Live validation — 02 January 2027

Live Groq validation passed all 11 checks: six functional/refusal/masking checks and five known injection boundaries. Supported questions returned validated source/page citations. Injection cases were blocked before model generation; this does not establish resistance to novel attacks. See `live_results.json` and `../logs/day10-15-live-checks.md`.
<!-- /LIVE_VALIDATION -->
