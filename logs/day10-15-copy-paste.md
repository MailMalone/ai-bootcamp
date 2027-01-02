# Copy-paste live logs

Updated 02 January 2027. Each block is for one cell.

**Day 10**

What I did
```text
Ran live grounded-answer, refusal and PII-masking checks, plus five known injection boundary cases. All 11 checks passed with source/page citations for the supported equipment questions.
```

What I learned
```text
Exact source-quotation validation prevents altered text from being presented as evidence. Known injection filters and PII patterns still need broader testing.
```

Blockers
```text
None for the executed checks.
```

**Day 11**

What I did
```text
Ran the 30-question golden set with Groq: retrieved all 30 expected sources and returned 29 expected cited answers. Verified all 30 traces in Langfuse. RAGAS judging completed 3/30 cases before the configured model reached its daily quota.
```

What I learned
```text
Retrieval success and correct answer generation are different measurements. The citation guardrail rejected an altered model quotation, causing one unnecessary refusal.
```

Blockers
```text
Groq daily quota reached; 27 RAGAS cases remain. One golden-set question was refused.
```

**Day 12**

What I did
```text
Reviewed the Week 2 blog draft, retrospective and revision notes, and checked them against the latest retrieval and evaluation results.
```

What I learned
```text
Study notes and a draft blog do not substitute for completing the official quiz or group activities.
```

Blockers
```text
Quiz 2 was skipped at my request; no quiz score is claimed.
```

**Day 13**

What I did
```text
Ran ten API checks with the real Groq-backed RAG service. Health, docs, authentication, request validation, grounded answers and unrelated-question refusal all passed.
```

What I learned
```text
The API contract and live model backend need separate verification. Missing or invalid API keys must be rejected before model access.
```

Blockers
```text
None for the executed API checks.
```

**Day 14**

What I did
```text
Ran ten conversations with the live Groq planner and real LangGraph tools. Arithmetic, error handling, ticket approval/denial, missing tickets, RAG search and clarification all passed.
```

What I learned
```text
Tool traces make the agent path inspectable, and approval interrupts let the graph pause before accessing ticket data. Test approvals used programmed decisions on sample tickets.
```

Blockers
```text
None for these fixture conversations.
```

**Day 15**

What I did
```text
Ran Groq vision on all 15 sample invoice PDFs. It matched all 240 labeled fields; 13 invoices passed validation and two were queued, matching the native-text and OCR checks.
```

What I learned
```text
Matching extracted fields does not guarantee a valid invoice. Arithmetic and completeness validation still caught the incorrect total and missing GSTIN.
```

Blockers
```text
No environment blockers remain. The two deliberately invalid invoices remain in the review queue.
```
