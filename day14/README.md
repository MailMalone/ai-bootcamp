# Three-tool graph

```mermaid
flowchart LR
    start --> agent
    agent -->|tool calls| tools
    tools -->|results| agent
    tools -->|ticket lookup| approval[Human approval interrupt]
    approval -->|approve or deny| tools
    agent -->|final answer or step cap| finish
```

The tools are `rag_search`, `ticket_lookup` and `calculator`. Ticket lookup accesses original local fixtures only and requires approval before returning data. It does not create tickets. The calculator parses a bounded arithmetic AST; it does not evaluate arbitrary Python. Rag search calls the grounded Day 10 service. The graph uses an in-memory checkpointer; approval resume works in the same process and thread, not after process restart. State trace entries are printed by the CLI.

The live planner uses Groq tool calls with JSON schemas. Tool messages return to the model until it answers or reaches the configurable cap (default five planner calls plus a final stop message). Tool outputs are untrusted data, and the cap bounds cost and looping. Calls are local and serial. There is no production session isolation, durable checkpointing or ticket-system integration in this exercise.

`uv run --extra api --extra eval --extra agent --locked pytest -q` passed 37 tests, including the ten graph conversations recorded in `conversations.md`. The generated report was also executed against the graph. The live Groq planner has subsequently passed ten fixture conversations, as recorded below.

Docs: [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts), [LangGraph quickstart](https://docs.langchain.com/oss/python/langgraph/quickstart).

<!-- LIVE_VALIDATION -->
## Live validation — 02 January 2027

Ten conversations passed using the live Groq planner and real graph tools, including approval/denial/missing-ticket cases, arithmetic/error handling, two RAG questions and clarification. The runner supplied test approval decisions to the real interrupt/resume path on fixture tickets. See `live_conversations.json` and the live table in `conversations.md`.
<!-- /LIVE_VALIDATION -->
