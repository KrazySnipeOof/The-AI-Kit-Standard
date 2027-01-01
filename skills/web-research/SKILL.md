---
name: web-research
description: Live web answers with citations via the local `pplx` CLI (Perplexity Sonar, the user's subscription). Use whenever a task needs current information from the internet — news, prices, versions, docs, comparisons — instead of guessing from training data.
agentos:
  default_agent: any
---
# web-research

The user has a Perplexity subscription; the `pplx` CLI wraps its Sonar API. Works in cmd/PowerShell (`pplx …`) and from any agent's shell tool. In bash use `pplx.cmd` or `node $HOME\AgentOS\ops\bin\pplx.js`.

## Usage
| Command | When |
|---|---|
| `pplx "question"` | default — fast, cheap (sonar) |
| `pplx -p "question"` | deeper multi-search answers (sonar-pro) |
| `pplx -r "question"` | reasoning over sources (sonar-reasoning) |
| `pplx --json "question"` | machine-readable: `{answer, citations, usage}` |

Answers end with a numbered `Sources:` list — **always carry the source URLs into whatever you write** (wiki pages, briefs, run notes).

## Rules
1. Prefer `pplx` over guessing for anything time-sensitive (versions, prices, releases, news, "current/latest/today").
2. One focused question per call; ask follow-ups as separate calls rather than one mega-prompt.
3. Default to plain `pplx`; use `-p` only when the cheap answer is clearly thin (API cost is per token).
4. When writing research into `wiki/`, keep the citation URLs; when writing `outputs/` briefs, include a Sources section.
5. Key lives outside the vault (env `PERPLEXITY_API_KEY`, `~/.pplx_key`, or OpenClaw's config) — never copy it into vault files.

## Subscription mode (no API tokens)
`pplx-web "question"` drives the user's **logged-in Comet browser** over CDP — real Pro-subscription queries, slower (~15-40s), opens/uses a Comet window. Use `pplx` (API) by default; `pplx-web` when the answer benefits from Pro-tier search or the API credit is a concern. If it reports "CDP did not come up", Comet is running without the debug flag — close Comet fully and retry.

Dashboard equivalent: type `web: <question>` in the Command Deck task box.
