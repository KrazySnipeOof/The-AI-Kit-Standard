---
name: graph-query
description: Answer questions about the AgentOS vault (agents, tools, wiring, notes) by traversing the Graphify knowledge graph instead of reading files. Use when asked "how does X connect to Y", "what do we know about Z", "where is ...", or before any broad file search in the vault.
agentos:
  default_agent: any
---
# graph-query

Graph: `graph/graphify-out/graph.json` (default path resolves from vault root). Commands (run from `$HOME\AgentOS`):
- `graphify query "<question>" --budget 2000` — BFS answer with cited nodes/files.
- `graphify explain "<Node label>"` — a node and its neighbours.
- `graphify path "<A>" "<B>"` — how two things connect.
- `graphify god-nodes --top 15` — the hubs.
- `graphify affected "<Node>"` — what depends on it.
Then open only the files the graph cites. If the graph clearly lacks the topic (new notes), say so and suggest `ops/graph-build.ps1`.
Close the loop: `graphify save-result --question "..." --answer "..." --outcome useful|dead_end`.
