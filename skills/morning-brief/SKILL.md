---
name: morning-brief
description: Daily situational brief for the user from the AgentOS vault — open handoffs, yesterday's runs, new raw/ drops, agent memory changes, stale graph. Writes outputs/YYYY-MM-DD-morning-brief.md. Use when asked for a brief, standup, "what's new", or on the morning schedule.
agentos:
  default_agent: hermes
  schedule: "0 8 * * *"
---
# morning-brief

## Before you start (loop preamble)
1. You are in the AgentOS vault (`$HOME\AgentOS`). Read `index.md` if you have not this session.
2. Open `runs/index.md`, find the last 3 runs of this skill, read their `## Lessons`. Apply them.
3. Query the graph before grepping: `graphify query "<question>"` from the vault root.
4. When done, make sure a run note exists (`ops/run.ps1` writes it; otherwise follow `skills/run-logger`). Add `## Lessons` if you learned anything; if a lesson is durable, edit this SKILL.md.

## Steps
1. Collect (read-only):
   - `agents/handoffs/open/*.md` — list by `to`, `priority`, age.
   - `runs/index.md` — runs in the last 24h; count ok/error per agent; open any `error` run and summarise the cause in one line.
   - `raw/` — files added/modified in the last 24h that are not yet linked from any `wiki/` page (candidates for `vault-librarian`).
   - `agents/openclaw/MEMORY.md`, `agents/openclaw/memory/*.md` (today/yesterday), `agents/hermes/memories/*.md` — anything new worth surfacing.
   - `graph/graphify-out/graph.json` mtime vs newest vault file — say "graph stale" if older.
   - **Daily training** (the user's skill roadmaps): from each of `wiki/chess-roadmap.md`, `wiki/python-roadmap.md`, `wiki/ai-roadmap.md`, `wiki/algo-trading-roadmap.md`, take the FIRST unchecked `- [ ]` line — that is today's step. From the weekday table in `wiki/chess-roadmap.md`, take today's puzzle theme. From `wiki/my-skill-profile.md`, check each skill's "Last logged" date in the summary table — if Chess is older than yesterday, the training loop was skipped; say so.
2. Write `outputs/YYYY-MM-DD-morning-brief.md` with frontmatter (`type: brief`, `date`, `agent`) and sections: **Top 3 things**, **Daily training**, **Handoffs waiting**, **Runs (24h)**, **Inbox to file**, **Agent memory deltas**, **Housekeeping** (stale graph, missing index lines). Use wikilinks.
   - **Daily training** format — four lines, one per skill, each "skill: today's step" (trim steps to ~12 words); chess line also carries the puzzle theme and "1 rapid game". Add a fifth line only if a skill's log has gone quiet (nothing logged in 3+ days) — that nudge may also earn a Top-3 slot.
3. Add one line to `outputs/index.md` under `## Contents`.
4. Print the brief as your final answer (that is what the run note captures).

## Constraints
- Read-only except the two files above. No external calls unless the ticket says so.
- Under 450 words (the training section earns its ~50).
