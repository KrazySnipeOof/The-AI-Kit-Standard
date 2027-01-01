# Cursor

| What | Where it goes | Who does it |
|---|---|---|
| Skills | `~/.claude/skills/`, which Cursor also reads | `install.sh` |
| Instructions | User Rules, in Cursor's settings | you, once |
| Guard hook | not connected yet | |

## Set it up

1. Run `./install.sh`.
2. Open the rules section of Cursor's settings and add this as a User Rule:

   ```
   Before you run any command, read ~/.ai-kit-strata/instructions/AGENTS.md and follow it.
   ```

Cursor stores User Rules in its settings instead of a file, so `install.sh --check` can't
confirm this step.

The guard hook is written for Claude Code. In Cursor, the limits in `permissions/policy.md` are
only instructions, so keep Cursor's own command approval turned on.
