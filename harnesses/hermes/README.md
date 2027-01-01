# Hermes

| What | Where it goes | Who does it |
|---|---|---|
| Skills | read straight from this repo | you, once |
| Instructions | `~/.hermes/SOUL.md` | you, once |
| Guard hook | not connected yet | |

## Set it up

1. Run `./install.sh`.
2. Add this to `~/.hermes/config.yaml`. If there's already a `skills:` section, add to it
   instead of making a second one.

   ```yaml
   skills:
     external_dirs:
       - ~/.ai-kit-strata/skills
   ```

3. Add this line to `~/.hermes/SOUL.md`:

   ```
   Before you run any command, read ~/.ai-kit-strata/instructions/AGENTS.md and follow it.
   ```

**Hermes can edit skills in this folder.** It improves skills as it works, and that includes ones
in `external_dirs`. Run `git status` here now and then, and review what it changed before you
commit it.

The guard hook is written for Claude Code. In Hermes, the limits in `permissions/policy.md` are
only instructions, so keep Hermes's own command approval turned on.
