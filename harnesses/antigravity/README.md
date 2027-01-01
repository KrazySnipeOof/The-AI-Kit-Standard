# Google Antigravity

| What | Where it goes | Who does it |
|---|---|---|
| Skills | `~/.gemini/config/skills/` | `install.sh` |
| Instructions | `~/.gemini/GEMINI.md` | you, once |
| Guard hook | not connected yet | |

## Set it up

1. Run `./install.sh`.
2. Add this line to `~/.gemini/GEMINI.md`, or create the file with only this line in it:

   ```
   Before you run any command, read ~/.ai-kit/instructions/AGENTS.md and follow it.
   ```

Antigravity replaced Gemini CLI, and it still keeps its files in `~/.gemini`. The app, the CLI
(`agy`) and the IDE all read the skills folder above.

If `~/.gemini` doesn't exist yet, `install.sh` skips Antigravity. Create the folder and run it again.

The guard hook is written for Claude Code. In Antigravity, the limits in `permissions/policy.md` are
only instructions, so keep its own command approval turned on.
