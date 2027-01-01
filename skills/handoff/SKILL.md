---
name: handoff
description: Write a session handoff document to HANDOFF.md so work can continue in a fresh session after /clear. Use only when the user explicitly asks for a handoff or says they are about to clear the session.
disable-model-invocation: true
---

# Session Handoff

Write a complete handoff document to `HANDOFF.md` in the repository root. Overwrite it if it already exists. Assume the next session has zero context: it must be able to continue immediately without asking the user anything.

Include exactly these sections:

## 1. Goal
- The end goal, in one or two sentences
- The immediate sub-goal we were on when this session ended
- Constraints and decisions locked in this session (libraries to use or avoid, performance targets, architectural choices) — with one line of reasoning each, so the new session doesn't relitigate them

## 2. Current state of the code
- What works and has been verified, and how it was verified (tests passed, manual run, output inspected)
- What is broken or incomplete right now, with exact symptoms
- Git state: current branch, uncommitted changes, last relevant commit
- Exact commands to install dependencies, run the project, and run tests
- Environment details that matter: versions, env vars, anything installed or configured this session

## 3. Files being actively edited
For each file:
- Full path
- What changed this session and why
- State: **complete** or **mid-edit** — if mid-edit, describe exactly what's unfinished

Also flag any files the new session must NOT touch (working code it might be tempted to refactor).

## 4. Failed attempts — do not repeat
For every approach tried and abandoned:
- What was tried, specifically enough to recognize it
- Why it failed — verbatim error messages, wrong outputs, or the reasoning that killed it
- Verdict: dead for good, or viable with a specific modification

## 5. Next steps
- Numbered list, starting with the single next action you would take
- The reasoning behind the chosen approach
- Open questions or decisions only the user can make

## Rules for writing the handoff
- Exact file paths, function names, and verbatim error messages — never paraphrase an error
- Do not compress detail to save space; this document is replacing your entire context
- Session-specific facts only, no generic advice
- The test: a competent engineer with zero prior context should be able to continue within five minutes of reading this

After writing the file, tell the user: "HANDOFF.md written. Run /clear, then start the new session with: 'Read HANDOFF.md, verify current state by running the listed commands, then continue from step 1 of Next Steps.'"
