# The AI Kit Standard

One place that decides how my AI agents act in the terminal, which skills they
share, and how they map the apps they work on. Every harness reads from here, so
a change made once reaches all of them.

## Start here

```bash
git clone https://github.com/KrazySnipeOof/The-AI-Kit-Standard.git
cd The-AI-Kit-Standard
./install.sh
```

The installer finds the harnesses on your machine and links the shared skills
into each one. It never edits your own files. If one needs a line added, it prints the
line for you to paste. On Windows, run it from Git Bash.

To see whether a machine is out of date:

```bash
./install.sh --check
```

## What's inside

| Folder | What it holds |
|---|---|
| `instructions/` | How agents act. `AGENTS.md` is the main file |
| `skills/` | Skills shared by every harness, one folder each |
| `maps/` | The layer diagram template, and one finished example |
| `harnesses/` | Setup for each agent tool, one folder each |
| `permissions/` | What agents may do, must ask about and can't do, plus the guard hook |
| `evals/` | Test prompts that show when a skill edit made things worse |
| `handoffs/` | The format one agent uses to pass work to another |
| `mcp/` | The tool servers agents connect to, with no keys in the file |
| `templates/` | The pipeline file that new projects copy |
| `.github/` | The shared pipeline, and who has to review what |

### File directory

```text
The-AI-Kit-Standard/
├── README.md         what this repo is
├── CHANGELOG.md      changes per version
├── install.sh        links it all in place
│                     --check: finds stale links
├── .gitignore        blocks .env and keys
│
├── instructions/
│   ├── AGENTS.md     main file, all agents
│   ├── terminal.md   commands and output
│   └── git.md        branches, commits, PRs
│
├── skills/
│   ├── app-network-map/
│   ├── chess-review/
│   ├── coding-drills/
│   ├── concept-animator/
│   ├── delegate/
│   ├── fable-style/
│   ├── graph-query/
│   ├── graph-rag/
│   ├── handoff/
│   ├── loop-review/
│   ├── methodsheet/
│   ├── morning-brief/
│   ├── prestudy/
│   ├── prompt-optimizer/
│   ├── roadmap/
│   ├── run-logger/
│   ├── skill-audit/
│   ├── understand/
│   ├── vault-handoff/
│   ├── vault-health/
│   ├── vault-librarian/
│   ├── web-research/
│   └── youtube-textbook/
│
├── maps/
│   ├── layers.md     layer diagram template
│   └── example.md    one finished app map
│
├── harnesses/
│   ├── claude-code/
│   ├── cursor/
│   ├── openclaw/
│   ├── hermes/
│   ├── copilot/
│   ├── antigravity/
│   └── deepseek/
│
├── permissions/
│   ├── policy.md     allow, ask, block
│   └── hooks/        scripts that enforce it
│
├── evals/            one folder per skill
│
├── handoffs/
│   └── TEMPLATE.md   the standard format
│
├── mcp/
│   └── servers.json  tool list, no keys
│
├── templates/
│   └── pipeline.yml  copied to new repos
│
└── .github/
    ├── CODEOWNERS    your review required
    └── workflows/
        ├── auto-pr.yml   opens the PR
        ├── ci.yml        lint, test, secrets
        ├── credit.yml    no AI contributors
        └── deploy.yml    runs after merge
```

Some skills expect a setup this repo doesn't include:

- `delegate`, `graph-query`, `loop-review`, `morning-brief`, `run-logger`, `skill-audit`,
  `vault-handoff`, `vault-health` and `vault-librarian` work inside an AgentOS vault, an
  Obsidian folder at `~/AgentOS`.
- `app-network-map` saves its pages and run notes to that vault too.
- `web-research` needs the `pplx` command line tool and a Perplexity key.
- `youtube-textbook` needs the youtube-to-textbook project at `~/youtube-to-textbook`.

## How strictly each harness is held to the rules

| | Shared instructions | Shared skills | Guard hook |
|---|---|---|---|
| Claude Code | yes | yes | yes |
| Cursor | yes | yes | no |
| OpenClaw | yes | yes | no |
| Hermes | yes | yes | no |
| GitHub Copilot | yes | yes | no |
| Google Antigravity | yes | yes | no |
| DeepSeek Harness | yes | yes | no |

Each one has a short setup guide in `harnesses/`.

## Use the pipeline in another project

Copy `templates/pipeline.yml` to `.github/workflows/pipeline.yml` in that project. It will:

1. Lint, test and scan for secrets on every pull request
2. Fail any pull request that credits an AI harness as a contributor
3. Open a pull request when an agent pushes an `agent/` branch
4. Run that project's `deploy.sh` after a merge, if it has one

Projects pin a version, such as `@v0.1.0`, so a bad change here can't break them all at once.

## One-time GitHub setup

1. **Protect `main`.** Require a pull request, passing checks and a code owner review.
   `CODEOWNERS` does nothing until this is on.
2. **Let the pipeline open pull requests.** The two ways to do it are at the top of
   `.github/workflows/auto-pr.yml`.
3. **Tag the first version.** Create a release called `v0.1.0`. The pipeline template won't work
   until that tag exists.

## What doesn't belong here

Project code, research notes, test results, finished handoffs and secrets. If only one agent
or one project needs something, keep it in that project.
