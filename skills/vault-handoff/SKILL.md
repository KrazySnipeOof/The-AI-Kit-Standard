---
name: vault-handoff
description: Create or pick up an inter-agent handoff ticket in agents/handoffs/ (OpenClaw, Hermes, Claude Code). Use when a task belongs to another agent, when asked to "hand this to Hermes/OpenClaw/Claude", or when checking for tickets addressed to you.
agentos:
  default_agent: any
---
# vault-handoff

Two modes. Which one you are in follows from the prompt.

## A. Create a ticket (delegate)
1. File: `agents/handoffs/open/YYYY-MM-DD-<from>-to-<to>-<slug>.md`.
2. Frontmatter: `type: handoff`, `from`, `to` (openclaw|hermes|claude), `status: open`, `created` (ISO), `priority` (normal|high).
3. Body: **Task** (imperative, self-contained), **Context** (wikilinks to wiki/raw pages the receiver needs; never paste secrets), **Definition of done** (checklist), **Result** (leave empty).
4. If the task is urgent, also call the receiver directly with the `delegate` skill and mention the ticket path.

## B. Pick up tickets addressed to you
1. List `agents/handoffs/open/*.md` where `to:` is you (or `any`). Oldest/high-priority first.
2. Set `status: in-progress`, do the work following the vault conventions, fill **Result** with what you did and wikilinks to outputs.
3. Set `status: done`, move the file to `agents/handoffs/done/`. If blocked, keep it open and write why under **Result**.
4. Final answer: one line per ticket handled ("no open tickets for <me>" is a valid answer).
