# Ten agent conversation checks

These are scripted planner/tool-protocol tests running the real LangGraph state graph, not live LLM conversations. Ticket data and the RAG response are fixtures. No external ticket is read or modified.

| Case | Tool/input | Result | Trace |
| --- | --- | --- | --- |
| addition | `calculator`: `{"expression": "2+3"}` | PASS: `5` | agent → tool:calculator → agent |
| precedence | `calculator`: `{"expression": "(8+2)*7"}` | PASS: `70` | agent → tool:calculator → agent |
| division-by-zero | `calculator`: `{"expression": "1/0"}` | PASS: `invalid_tool_request` | agent → tool:calculator → agent |
| code-injection | `calculator`: `{"expression": "__import__('os').system('echo nope')"}` | PASS: `invalid_tool_request` | agent → tool:calculator → agent |
| unknown-tool | `shell`: `{"command": "whoami"}` | PASS: `invalid_tool_request` | agent → tool:shell → agent |
| ticket-approved | `ticket_lookup`: `{"ticket_id": "T-001"}` | PASS: `in_progress` | agent → tool:ticket_lookup → agent |
| ticket-denied | `ticket_lookup`: `{"ticket_id": "T-001"}` | PASS: `denied` | agent → tool:ticket_lookup → agent |
| ticket-missing | `ticket_lookup`: `{"ticket_id": "T-999"}` | PASS: `ticket_not_found` | agent → tool:ticket_lookup → agent |
| rag-search | `rag_search`: `{"question": "IP-200 warranty?"}` | PASS: `24 months` | agent → tool:rag_search → agent |
| step-cap | `calculator`: `{"expression": "1+1"}` | PASS: `Step limit reached` | agent → tool:calculator → agent → tool:calculator → agent |

The approved, denied and missing-ticket cases all pause on a real graph interrupt before exposing ticket data. The tests resume with a simulated human decision. The step-cap case deliberately requests another call until the cap produces a clarification response.

Live tool selection and answer quality remain unverified without ANTHROPIC_API_KEY. Run `uv run --extra agent -m ai_bootcamp.agent "What is the status of T-001?"` to try it interactively.
