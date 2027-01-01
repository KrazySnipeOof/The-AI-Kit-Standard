# Permission policy

What agents can do on their own, what they have to ask about, and what's off limits.

## Allow

- Read code and run searches
- Run tests and linters
- Edit files inside the project they're working on
- Commit to an `agent/` branch and push it

## Ask first

- Delete files, or change anything outside the project
- Install or upgrade a package
- Use `sudo`
- Change a database, a server or a scheduled job
- Send a message or post anything as a person
- Spend money

## Block

- Place a live trade, withdraw funds or move money
- Open, print, change or commit a secret
- Push to `main` or `master`
- Merge a pull request
- Credit an AI harness as a contributor in a commit, pull request or merge
- Change this policy, the hooks or the harness settings without a person's review

## What enforces it

Instructions are only requests, so the blocked list needs something behind it.

| Rule | Claude Code | Every other harness | Backstop that always works |
|---|---|---|---|
| No push to `main`, no merging | guard hook | instructions only | Branch protection on GitHub |
| No secrets | guard hook and deny rules | instructions only | Keep keys off machines that run agents |
| No live trades | guard hook | instructions only | API keys without trade or withdrawal permission |
| No crediting itself as a contributor | instructions only | instructions only | The `credit` check, once branch protection requires it |
| No changing its own rules without review | guard hook asks you first | instructions only | `CODEOWNERS` with branch protection |

The guard catches the obvious cases. It reads the command, not what a script does once it's
running, so an agent can still get past it by accident. The last column is the real protection,
and you have to set it up yourself.
