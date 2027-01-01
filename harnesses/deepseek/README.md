# DeepSeek Harness

| What | Where it goes | Who does it |
|---|---|---|
| Skills | `~/.dsh/skills/` | `install.sh` |
| Instructions | `~/.dsh/AGENTS.md` | you, once |
| Guard hook | not connected yet | |

## Set it up

1. Run `./install.sh`.
2. Add this line to `~/.dsh/AGENTS.md`, or create the file with only this line in it:

   ```
   Before you run any command, read ~/.ai-kit/instructions/AGENTS.md and follow it.
   ```

This is for DeepSeek's own agent, `dsh`, not the community tools with similar names. It's a
developer preview, and DeepSeek warns that updates will break things, so check these paths again
after you upgrade.

If you set `DSH_HOME`, `dsh` reads that folder instead of `~/.dsh`, and `install.sh` won't find it.

The guard hook is written for Claude Code. In DeepSeek Harness, the limits in `permissions/policy.md` are
only instructions, so keep its own command approval turned on.
