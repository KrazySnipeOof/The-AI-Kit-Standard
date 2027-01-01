# Changelog

Projects pin a version of this repo, so every change that could affect them gets
an entry here and a new Git tag.

- **Major** (1.0.0 to 2.0.0): a project or machine has to change something to keep working.
- **Minor** (0.1.0 to 0.2.0): something new that breaks nothing.
- **Patch** (0.1.0 to 0.1.1): a fix.

## Unreleased

- A rule for showing progress in `terminal.md`. Agents now read that file before using any tool,
  not only before running commands.

## 0.1.0 (2027-01-01)

First version.

- Instructions shared by every agent
- Adapters for Claude Code, Cursor, OpenClaw and Hermes
- `install.sh`, with `--check` to find missing and stale links
- Permission policy, and a guard hook for Claude Code
- Shared pipeline: CI, automatic pull requests and deploys
- Templates for app maps, handoffs and new project pipelines
- New rule: no harness marks itself as a contributor in a commit, pull request or merge. The
  new `credit` workflow checks it
- Renamed to The AI Kit Standard. The shared folder link is now `~/.ai-kit`. If you installed
  an earlier copy, run `./install.sh` again and update the lines you added by hand.
- Adapters for GitHub Copilot, Google Antigravity and DeepSeek Harness
- 23 skills. They are written for any user, so
  paths start from the home folder.
