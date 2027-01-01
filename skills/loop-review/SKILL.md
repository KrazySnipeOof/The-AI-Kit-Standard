---
name: loop-review
description: Loop engineering — pick a skill, read all of its run notes, find recurring failures/lessons, and improve the SKILL.md (and its schedule) accordingly. Use when a skill keeps producing weak output, weekly, or when asked to "improve skill X".
agentos:
  default_agent: claude
  schedule: "0 18 * * 0"
---
# loop-review

## Before you start (loop preamble)
1. You are in the AgentOS vault (`$HOME\AgentOS`). Read `index.md` if you have not this session.
2. Open `runs/index.md`, find the last 3 runs of this skill, read their `## Lessons`. Apply them.
3. Query the graph before grepping: `graphify query "<question>"` from the vault root.
4. When done, make sure a run note exists (`ops/run.ps1` writes it; otherwise follow `skills/run-logger`). Add `## Lessons` if you learned anything; if a lesson is durable, edit this SKILL.md.

## Steps
1. Target: the skill named in the prompt; otherwise the skill with the most `error` runs in the last 14 days, else the most-run skill.
2. Read every run note for it (`runs/index.md`), newest first: status, duration, `## Lessons`, and the quality of `## Output` against what the SKILL.md promises.
3. Diagnose: recurring failure modes, missing inputs, ambiguous steps, wrong default agent/model, wrong schedule, missing constraints.
4. Improve: edit `skills/<name>/SKILL.md` — tighten steps, add checks, add examples of good output, adjust `agentos.default_agent`/`schedule`. Keep the loop preamble. A skill under `skills/synced/` belongs to the user's claude.ai library. Claude Code syncs it there through the `~/.claude/skills` junction, and OpenClaw loads the same file, so the next sync overwrites a local edit. Draft the change outside the vault, show them the diff and ask where to publish it (run 2026-10-12 00:14).
5. Record: append a dated entry to `skills/<name>/CHANGELOG.md` (create if missing) with what changed and which runs motivated it. Write the summary as your final answer.
6. If the schedule changed, say exactly which cron command to run (`hermes cron edit ...` / `openclaw cron ...`); do not run it.
