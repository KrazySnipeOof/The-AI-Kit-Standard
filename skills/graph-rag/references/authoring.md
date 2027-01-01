# Authoring conventions — the write side of the loop

The graph is only as honest as the links. These conventions exist because every
one of them, violated, produces a specific graph pathology (named in brackets).

## Naming concepts

- **One canonical name per concept, Title Case, singular.** `[[Order Block]]`,
  never `[[order blocks]]` or `[[Order-Block]]`. The extractor merges case, but
  plural/punctuation variants split degree across fake twins. [split hubs]
- **Name the concept, not the sentence.** `[[Position Sizing]]`, not
  `[[position sizing rules for small accounts]]`. Over-specific names never
  recur, so nothing converges. [under-linked corpus]
- **Prefer the term the sources actually use.** If every video says "liquidity
  sweep", don't coin "stop hunt event". You are indexing their ideas, not
  renaming them.
- Use the alias syntax when prose needs a different surface form:
  `[[Order Block|OBs]]` reads as "OBs" but links the canonical concept.

## What to link

- Link a concept where it **genuinely does work in the sentence** — first
  mention per note is enough; the extractor dedupes repeat mentions anyway.
- Do link: techniques, named patterns, entities, recurring claims, tools,
  metrics that multiple sources might touch.
- Don't link: generic words (`[[strategy]]`, `[[video]]`), one-off trivia, or
  concepts you're adding *only* to create a connection. Forced links
  counterfeit convergence, and convergence is the entire signal. [god-node
  saturation, fake hubs]

## Links vs embeds

- `[[Concept]]` — no file extension → a graph node.
- `![[figure_03.jpg]]` or `[[chart.png]]` — has an extension → an attachment.
  The extractor excludes these from the graph by design. Keep image references
  exact and, if the corpus has a manifest, only embed files that exist in it —
  a model-invented embed is a broken image in the vault.

## Structure of a note

- Frontmatter (title, source, url, date) → `# Heading` → prose with links →
  `## Source` at the end. The graph doesn't need this structure, but the reader
  and any downstream sanitizer do.
- Wikilinks inside code blocks are ignored by the extractor — so code samples
  are safe to paste as-is, and conversely a link you *want* counted must live
  in prose, not in a fence.

## Worked example

> The setup forms when price executes a [[Liquidity Sweep]] below the prior
> low, then returns to the 4H [[Order Block]]. Size the entry per
> [[Position Sizing]] — risk stays fixed even when the [[Order Block]] is
> unusually wide.

Yields edges: note → Liquidity Sweep, note → Order Block (counted once,
mentioned twice), note → Position Sizing. Three notes written this honestly and
`Order Block` becomes a hub because it *is* one — not because anyone decided so.
