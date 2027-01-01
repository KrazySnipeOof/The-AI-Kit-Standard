# Claude Code

| What | Where it goes | Who does it |
|---|---|---|
| Skills | `~/.claude/skills/` | `install.sh` |
| Instructions | `~/.claude/CLAUDE.md` | you, once |
| Permissions and guard hook | `~/.claude/settings.json` | you, once |

## Set it up

1. Run `./install.sh`.
2. Add this line to `~/.claude/CLAUDE.md`, or create the file with only this line in it:

   ```
   @~/.ai-kit-strata/instructions/AGENTS.md
   ```

3. Merge `settings.json` from this folder into `~/.claude/settings.json`. If you don't have
   one yet, copy it over as it is. If you do, add these entries to yours and keep what's there.
4. On Windows, run `python3 --version` in Git Bash. If that fails, change `python3` to `python`
   in the hook command.
5. Start a new session. Run `/context` to confirm the instructions loaded, and `/hooks` to
   confirm the guard is listed.

The guard isn't active until step 3 is done.
