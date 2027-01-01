---
name: vault-librarian
description: File raw/ drops into structured wiki/ pages and keep every index.md true (Karpathy raw → wiki → outputs). Use when raw/ has unprocessed material, when asked to "file this", "update the wiki", "fix the indexes", or on schedule.
agentos:
  default_agent: claude
  schedule: "0 20 * * *"
---
# vault-librarian

## Before you start (loop preamble)
1. You are in the AgentOS vault (`$HOME\AgentOS`). Read `index.md` if you have not this session.
2. Open `runs/index.md`, find the last 3 runs of this skill, read their `## Lessons`. Apply them.
3. Query the graph before grepping: `graphify query "<question>"` from the vault root.
4. When done, make sure a run note exists (`ops/run.ps1` writes it; otherwise follow `skills/run-logger`). Add `## Lessons` if you learned anything; if a lesson is durable, edit this SKILL.md.

## Steps
1. Find candidates: files in `raw/` not linked from any `wiki/` page (grep for their basename across `wiki/`). Also honour explicit instructions in the prompt.
2. For each candidate: decide the concept(s) it feeds. Prefer **updating** an existing `wiki/` page over creating a new one (`graphify explain "<concept>"` to find it). New page template:
   ```
   ---
   type: concept
   tags: [..]
   source: "[[raw/<file>]]"
   updated: YYYY-MM-DD
   ---
   # Title
   Two-paragraph summary. Then structured sections. Wikilink related pages. End with: Related: [[wiki/index]]
   ```
3. Update `wiki/index.md` (and `wiki/agents/`, `wiki/tools/` groupings) — one line per page.
4. Update `raw/index.md` — mark the raw file as filed: append " → filed in [[wiki/...]]".
5. Index audit: for every folder with an `index.md`, list notes not mentioned in it and add them; remove lines pointing at missing files. Report what changed.
6. If you added or renamed more than 3 pages, say "graph rebuild recommended" (do not run the build yourself unless asked; it costs tokens).

## Constraints
- Never modify `raw/` content bodies. Never touch `agents/openclaw/*` or `agents/hermes/*`.
- Final answer: a bullet list of pages created/updated + index fixes.
