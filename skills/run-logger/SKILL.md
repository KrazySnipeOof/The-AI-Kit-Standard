---
name: run-logger
description: How to write an AgentOS run note by hand (when a run was not started via ops/run.ps1). Use after finishing any task inside the vault that ops/run.ps1 did not wrap, or when asked to "log this run".
agentos:
  default_agent: any
---
# run-logger

Run notes are the loop-engineering memory. Format is fixed so `ops/sync.ps1` and the Command Center can index them.

## Steps
1. Path: `runs/YYYY-MM-DD/HHMMSS-<agent>-<skill-or-adhoc>.md` (local time; create the day folder).
2. Content:
   ```
   ---
   type: run
   agent: hermes | openclaw | claude
   skill: <skill name or adhoc>
   started: YYYY-MM-DDTHH:MM:SS
   duration_s: <int>
   status: ok | error
   model: <if known>
   tags: [run, <agent>, <skill>]
   ---
   # <agent> · <skill> · YYYY-MM-DD HH:MM
   ## Prompt
   <the task as given>
   ## Output
   <what you produced / where it went — wikilinks>
   ## Lessons
   - <what to do differently next time; or "none">
   ```
3. Prepend under `## Runs (newest first)` in `runs/index.md`:
   `- [[runs/YYYY-MM-DD/HHMMSS-<agent>-<skill>|YYYY-MM-DD HH:MM <agent> <skill>]] — <status> (<duration>s) — <one-line summary>`
4. If a Lesson is durable, edit the SKILL.md it belongs to and mention that in the run note.
