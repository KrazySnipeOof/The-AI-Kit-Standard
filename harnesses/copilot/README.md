# GitHub Copilot

| What | Where it goes | Who does it |
|---|---|---|
| Skills | `~/.copilot/skills/` | `install.sh` |
| Instructions | `~/.copilot/copilot-instructions.md` | you, once |
| Guard hook | not connected yet | |

## Set it up

1. Run `./install.sh`.
2. Add this line to `~/.copilot/copilot-instructions.md`, or create the file with only this line in it:

   ```
   Before you run any command, read ~/.ai-kit/instructions/AGENTS.md and follow it.
   ```

This is for Copilot CLI. If you set `COPILOT_HOME`, Copilot reads that folder instead of
`~/.copilot`, and `install.sh` won't find it.

To check the skills loaded, run `copilot skill list`.

The guard hook is written for Claude Code. In Copilot, the limits in `permissions/policy.md` are
only instructions, so keep its own command approval turned on.
