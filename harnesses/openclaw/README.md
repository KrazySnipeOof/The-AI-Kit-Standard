# OpenClaw

| What | Where it goes | Who does it |
|---|---|---|
| Skills | `~/.openclaw/skills/`, shared by every agent on the machine | `install.sh` |
| Instructions | `AGENTS.md` in the agent's workspace | you, once |
| Guard hook | not connected yet | |

## Set it up

1. Run `./install.sh`.
2. Add this line to `~/.openclaw/workspace/AGENTS.md`:

   ```
   Before you run any command, read ~/.ai-kit-strata/instructions/AGENTS.md and follow it.
   ```

If you moved the workspace or have several agents, add the line to each workspace's `AGENTS.md`.
`install.sh --check` only looks at the default one. A sandboxed agent also needs access to
`~/.ai-kit-strata`, or it can't read the file.

The guard hook is written for Claude Code. In OpenClaw, the limits in `permissions/policy.md` are
only instructions, so use OpenClaw's own approval settings as well.
