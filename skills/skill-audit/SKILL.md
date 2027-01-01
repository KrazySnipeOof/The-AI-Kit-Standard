---
name: skill-audit
description: Level-1 workflow audit — mine recent sessions of Hermes, OpenClaw and Claude Code (plus runs/) for repeated tasks that are not skills yet, and propose skills (task → output → proposed skill). Use when asked "what should be a skill", "audit my workflows", or monthly.
agentos:
  default_agent: claude
  schedule: "0 9 1 * *"
---
# skill-audit

## Before you start (loop preamble)
1. You are in the AgentOS vault (`$HOME\AgentOS`). Read `index.md` if you have not this session.
2. Open `runs/index.md`, find the last 3 runs of this skill, read their `## Lessons`. Apply them.
3. Query the graph before grepping: `graphify query "<question>"` from the vault root.
4. When done, make sure a run note exists (`ops/run.ps1` writes it; otherwise follow `skills/run-logger`). Add `## Lessons` if you learned anything; if a lesson is durable, edit this SKILL.md.

## Sources (read-only)
- Hermes sessions: `$HOME\AppData\Local\hermes\sessions` (and `hermes sessions list` if available).
- OpenClaw sessions: `$HOME\.openclaw\agents\main\sessions\*.jsonl` (user/assistant turns; skip tool payloads).
- Claude Code: `$HOME\.claude\projects\**\*.jsonl` (last 10 sessions by mtime).
- AgentOS: `runs/index.md` (adhoc runs are prime candidates), `agents/handoffs/done/`.
- Existing skills: `skills/index.md`, `agents/hermes/skills/**/SKILL.md` names, `openclaw skills list`.

## Steps
1. Extract user requests only; normalise; cluster by intent. Ignore one-offs; keep anything seen 2+ times or that has an obvious cadence.
2. For each cluster: task, typical output, which agent did it, frequency, **proposed skill name**, one-line description, suggested `default_agent` and `schedule` (if periodic), and whether it duplicates an existing skill.
3. Write `outputs/YYYY-MM-DD-skill-audit.md`: a table sorted by frequency, then "Top 5 to create now" with a draft SKILL.md skeleton for each (frontmatter + Steps). Add to `outputs/index.md`.
4. Do NOT create the skills unless the prompt says so; if it does, create them under `skills/<name>/SKILL.md` with the loop preamble and add them to `skills/index.md`.

## Constraints
- Never quote secrets or private message bodies verbatim; summarise intent only.
