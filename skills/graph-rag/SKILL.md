---
name: graph-rag
description: >
  GraphRAG over a self-authored corpus: write markdown notes with [[wikilinks]],
  extract a knowledge graph from those links with zero API cost, and query the
  graph (hubs, BFS neighborhoods) before any cross-note synthesis or decision.
  Use this whenever a project accumulates multiple related markdown notes and
  later needs reasoning across them — research corpora, meeting-note vaults,
  literature reviews, multi-video or multi-article summaries, Obsidian vaults,
  decision reports drawn from many sources. Trigger on: "knowledge graph",
  "GraphRAG", "wikilinks", "Obsidian", "MOC", "what connects these notes",
  "what are the central concepts/themes", "synthesize across my notes/research",
  "decide based on all of this". Also trigger when YOU are about to write several
  related notes in one task, or about to summarize/decide across many documents —
  even if the user never says "graph": author with wikilinks first, then query
  the graph before synthesizing.
compatibility: Requires python3 (stdlib only). No network, no API keys.
---

# Graph RAG — text goes out, structure comes back

One loop, three moves: **write** notes as prose with `[[wikilinks]]`, **extract**
those links into a graph with deterministic code, **query** the graph before
synthesizing. The payoff is facts no single note states — when three notes
each link `[[Order Block]]`, that concept has degree 3 and is provably central,
a thing none of the three authors (including you) ever wrote down.

The design rule behind every step: anything that must be **correct** is code
(the scripts here), anything that must be **smart** is you (authoring,
synthesis), and every smart output is a draft that code validates (the linter).

All scripts live in this skill's `scripts/` directory, run offline in
milliseconds, and cost zero API tokens. Only synthesis costs anything, and you
were paying for that anyway.

## The loop

### 1 · Write — notes with wikilinks

When producing notes for a corpus (one per source: video, paper, meeting,
module), link concepts inline as you write: `the entry hugs the [[Order Block]]
after a [[Liquidity Sweep]]`. Link naturally where a concept genuinely appears —
convergence is the signal, and forced links counterfeit it.

Read `references/authoring.md` before writing your first batch of notes; it
holds the conventions (canonical names, what not to link, embeds vs concepts).
Skip it only if the corpus already exists and you are purely on the query side.

### 2 · Extract — build the graph

```bash
python <skill_dir>/scripts/build_graph.py <notes_dir> --out graph.json
```

Rebuild after any batch of writes — it is idempotent and instant. The script
ignores code blocks, treats `![[file.ext]]` embeds as attachments rather than
concepts, merges case variants, and reports notes that contribute no structure.

Then validate the draft corpus:

```bash
python <skill_dir>/scripts/lint_links.py graph.json
```

Non-zero exit means near-duplicate concept names are splitting hub signal
(`[[Order Block]]` vs `[[order blocks]]`). Fix the notes (rename to the
suggested canonical), rebuild, re-lint. Do this every time — a graph with
split hubs quietly lies to step 3.

### 3 · Query, then synthesize

Never jump straight from "notes exist" to "write the synthesis". First ask the
graph what matters:

```bash
python <skill_dir>/scripts/query_graph.py graph.json hubs --top 10
python <skill_dir>/scripts/query_graph.py graph.json query "<keyword-dense question>" --depth 2
python <skill_dir>/scripts/query_graph.py graph.json context "<keywords>" > graph_context.md
```

Write queries the way the source pattern did — keyword-dense, 3–5 of them,
derived from the actual question you must answer (e.g. for a risk decision:
`"stop loss invalidation risk sizing drawdown"`). `context` emits a ready
markdown block: hubs, the neighborhood of your question, the specific notes
to read in full, and blind spots.

Then synthesize with BOTH in context:

1. the `graph_context.md` structural summary (what is central, what connects), and
2. the full text of the notes the context block lists under "Notes to read in full".

Cite structure in the output where it earns its place ("three of five sources
converge on X") — that is the insight a flat summary cannot produce.

## When each move applies

- Corpus being created in this task → do all three moves in order.
- Corpus already exists (an Obsidian vault, a folder of linked notes) → start
  at move 2; do not rewrite the user's notes uninvited.
- Notes exist but have no wikilinks → offer to add them (a pass over each note
  linking genuine concept mentions), because without links there is no graph;
  get consent before editing user files.
- Single note, single question → this skill is overkill; answer directly.

## Failure modes to catch (the linter and stats exist for these)

- **Split hubs** — near-duplicate names dilute degree. Lint after every build.
- **Under-linked corpus** — `hubs` returns nothing: notes were written without
  links, or concepts are phrased too specifically to recur. Fix names
  (`references/authoring.md` § granularity), not the graph.
- **God-node saturation** — one concept linked from every note carries no
  information; note it, then query one hop past it.
- **Orphan notes** — listed by `build_graph.py`; they silently opt out of every
  future decision. Either link them or accept they won't be represented.

## Output contract

A finished graph-rag pass leaves behind: the notes, `graph.json`,
`graph_context.md` (what synthesis actually saw — the audit trail), and the
synthesis document. Keep graph artifacts out of the user-facing notes folder
when the corpus is a vault they browse.
