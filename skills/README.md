# Skills

One folder per skill, shared by every harness. A skill goes live when its
folder has a `SKILL.md`. Until then it's a placeholder, and `install.sh` skips it.

```
skills/
└── my-skill/
    ├── SKILL.md       required
    ├── references/    optional, longer notes the skill reads when needed
    ├── scripts/       optional, code the skill runs
    └── assets/        optional, templates and images
```

`SKILL.md` starts with a name that matches the folder, and a description that
says when to use the skill:

```markdown
---
name: my-skill
description: What it does, and when an agent should use it.
---

The instructions go here.
```

## Before you add one

This repo is public, and deleted files stay in the Git history. Check the whole
folder for:

- your name, school, employer, email address or usernames
- file paths such as `C:\Users\yourname`
- account details, trading setups and API keys

## After you add one

1. Run `./install.sh` to link it into each harness.
2. Add a few test prompts in `evals/`, in a folder with the same name.
3. Add a line to `CHANGELOG.md`.
