---
name: delegate
description: Call another AgentOS agent directly and headlessly (Hermes, OpenClaw or Claude Code) and return its answer — for tasks that need that agent's tools, model or channels. Use when asked to "ask Hermes/OpenClaw/Claude ...", or when a handoff must be executed now.
agentos:
  default_agent: any
---
# delegate

Run one of these from a shell (cwd = vault). Keep the prompt self-contained; the callee does not see your context.

| Target | Command |
|---|---|
| Hermes | `"$HOME\AppData\Local\hermes\hermes-agent\bin\hermes.exe" chat -Q --in "$HOME\AgentOS" -q "<task>"` |
| OpenClaw | `openclaw agent --agent main --message "<task>" --timeout 900` (gateway must be up; add `--json` to parse) |
| Claude Code | `"$HOME\.local\bin\claude.exe" -p "<task>" --output-format text` |

Preferred: `powershell -NoProfile -File "$HOME\AgentOS\ops\run.ps1" -Agent <hermes|openclaw|claude> -Prompt "<task>"` — same thing but it also writes the run note and prints the note path.

Rules: do not delegate in a loop (max depth 1); include "reply in under N words" in the task; put the callee's answer in your run note under **Output**.
