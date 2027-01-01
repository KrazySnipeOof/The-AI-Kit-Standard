---
name: vault-health
description: Check the AgentOS vault's integrity — every note listed in its folder index.md, no dead wikilinks, frontmatter present, graph freshness, junctions alive, secrets not present — and fix the cheap things. Use weekly or when asked "is the vault healthy".
agentos:
  default_agent: claude
  schedule: "0 7 * * 1"
---
# vault-health

## Before you start (loop preamble)
1. You are in the AgentOS vault (`$HOME\AgentOS`). Read `index.md` if you have not this session.
2. Open `runs/index.md`, find the last 3 runs of this skill, read their `## Lessons`. Apply them.
3. Query the graph before grepping: `graphify query "<question>"` from the vault root.
4. When done, make sure a run note exists (`ops/run.ps1` writes it; otherwise follow `skills/run-logger`). Add `## Lessons` if you learned anything; if a lesson is durable, edit this SKILL.md.

## Checks
1. **Maps**: for each folder with `index.md`, notes not listed / lines pointing to missing files. Fix both.
2. **Links**: dead `[[wikilinks]]` across the vault (ignore `agents/hermes/skills/`). List; fix obvious typos.
3. **Frontmatter**: `wiki/`, `outputs/`, `runs/` notes missing `type:`. Add.
4. **Graph**: `graph/graphify-out/graph.json` older than newest md file → say "run ops/graph-build.ps1".
5. **Junctions**: `agents/openclaw`, `agents/hermes/memories`, `agents/hermes/skills`, `graphify-out` resolve to real folders; else say "run ops/install.ps1".
6. **Secrets**: grep for `sk-ant-`, `pplx-`, `AKIA`, `ghp_` in vault md files (excluding agents/ junctions). Redact and report.
7. Final answer: a short report; the run note is the audit trail.
