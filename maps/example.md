# The AI Kit Strata Standard

A finished map, using this repo as the app. It gives every agent the same
instructions, skills and limits, whichever harness it runs in.

Last checked against version: 0.1.0

```
┌──────────────────────────────────────────┐
│ 7  Interface     install.sh output, PRs  │
├──────────────────────────────────────────┤
│ 6  Entry points  install.sh, workflows   │
├──────────────────────────────────────────┤
│ 5  Core logic    instructions, skills,   │
│                  policy, guard.py        │
├──────────────────────────────────────────┤
│ 4  Integrations  harnesses, GitHub, MCP  │
├──────────────────────────────────────────┤
│ 3  Data          Markdown, JSON, .conf   │
├──────────────────────────────────────────┤
│ 2  Runtime       Bash, Python 3, Actions │
├──────────────────────────────────────────┤
│ 1  Machine       your computers, GitHub  │
└──────────────────────────────────────────┘
```

| Layer | What's here | Files | How it breaks | How to check it |
|---|---|---|---|---|
| 7 Interface | Install report and automatic pull requests `[fact]` | `install.sh`, `auto-pr.yml` | A "todo" line gets ignored, so the instructions never load | Read the last line of `./install.sh --check` |
| 6 Entry points | One script, three workflows `[fact]` | `install.sh`, `.github/workflows/` | A workflow is renamed and every project that calls it fails | The Actions tab of a project that uses it |
| 5 Core logic | What agents should do, and what gets blocked `[fact]` | `instructions/`, `skills/`, `permissions/` | A rule is written down but nothing enforces it | `pytest permissions/hooks` |
| 4 Integrations | One adapter per harness `[fact]` | `harnesses/*/adapter.conf`, `mcp/servers.json` | A harness update changes where it looks for skills | `./install.sh --check`, then ask the agent to list its skills |
| 3 Data | Plain text files, no database `[fact]` | everything | A bad edit to a JSON file | `pytest harnesses` |
| 2 Runtime | Bash for the installer, Python for the hook `[fact]` | `install.sh`, `guard.py` | `python3` isn't the right command on a Windows machine | Run `python3 --version` in Git Bash |
| 1 Machine | Linux and Windows computers, GitHub's servers `[fact]` | none | The repo is moved, so every link goes stale | `./install.sh --check` |

## One request, top to bottom

An agent in Claude Code tries to push straight to `main`.

1. Claude Code is about to run `git push origin main`. (layer 4)
2. Its settings send the command to `permissions/hooks/guard.py` first. (layer 4)
3. The guard sees that the target is `main` and exits with code 2. (layer 5)
4. Claude Code cancels the command and shows the agent the reason. (layer 4)
5. The agent pushes an `agent/` branch instead. (layer 6)
6. `auto-pr.yml` opens a pull request for a person to review. (layer 7)

## Where it's safe to change things

- **Safe:** wording in `maps/`, `handoffs/` and `evals/`.
- **Careful:** `instructions/` and `skills/`, because every agent reads them.
- **Don't touch without asking:** `permissions/`, `harnesses/`, `install.sh` and `.github/`.
  A mistake there affects every machine and every project.
