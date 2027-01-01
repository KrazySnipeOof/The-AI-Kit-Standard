# Git

## Branches

- Never commit straight to `main`.
- Name branches `agent/short-description`, such as `agent/fix-login-timeout`. The pipeline
  opens a pull request for every branch that starts with `agent/`.
- One task per branch.

## Commits

- One change per commit, in a state that works.
- Write the subject as an instruction, under 70 characters: "Fix login timeout", not "fixed stuff".
- Use the body to say why, when the reason isn't obvious.
- Stage files by name. `git add .` is how secrets and junk get committed.
- Read `git diff --staged` before every commit.

## Pushing

- Push only your own `agent/` branch.
- Never force-push a branch that someone else has used.
- If a push is rejected, find out why before you try again.

## Pull requests

- The title says what changes. The description says why, and how you tested it.
- Call out anything risky or unfinished.
- Agents open pull requests. People merge them.
- If checks fail, fix the cause. Never skip, delete or loosen a check to get it to pass.
