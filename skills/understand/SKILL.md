---
name: understand
description: Generate a complete high-to-low-level understanding map of one of the user's projects — concept, architecture, stack, data/power flow, core techniques, failure modes, testing — with provenance-marked facts and diagrams, delivered as terminal-safe ASCII markdown or a hand-drawn sketch HTML document. Use this whenever the user asks to understand, break down, map, diagram, or explain how one of their own projects, repos, codebases, or hardware builds works; says they built or prompted something into existence but lacks low-level understanding of it; asks "what's actually going on under the hood" of a project; or invokes /understand — even if they never mention diagrams or this skill by name. Do not use for general concept learning unattached to a specific project of theirs.
---

# Understand — project decomposition maps

Turn one of the user's projects into a 12-section understanding map that runs
from "why this exists" down to "what breaks and how you'd know," with every
claim marked by where it came from. The point is closing the gap between
"I prompted this into existence" and "I know where I can safely touch it."

Keep all output surface-agnostic:
explicit text that survives both claude.ai rendering and a raw CLI dump —
never rely on markdown styling alone to carry meaning.

## Inputs — resolve, don't interrogate

Four parameters. Infer every one you can; ask only if the project itself is
unidentifiable.

- **PROJECT_NAME + sources** — which project, and what materials exist for
  it (repo, uploaded files, design docs, memory files).
- **PROJECT_TYPE**: `software | hardware | hybrid` — infer from the project.
  This switches the section vocabulary (see references/sections.md).
- **OUTPUT_STYLE**: `ascii | sketch` — default `ascii` in CLI or when the
  output must travel as plain text; default `sketch` in claude.ai when the
  document is for rereading. The user can override either way.
- **AUDIENCE_LEVEL** — default `intermediate`.

## Step 1 — gather ground truth before writing anything

Read the actual project materials first: repo files, uploaded docs, and any
memory file for the project. List in the output what was actually read.
Everything stated in those materials is a **fact**; everything you fill in
from general knowledge is **illustrative**. Never silently blend the two.

Provenance marking (this is the skill's core honesty contract):

- ASCII mode: append `[fact]` to lines grounded in project materials or
  the user's recorded decisions; leave inferred/illustrative lines unmarked,
  and say so once in a key at the top.
- Sketch mode: yellow highlighter = fact/locked decision; red pen = risk or
  fault path; unmarked ink = illustrative. State this key in the document.
- If sources are thin, say so plainly and keep the illustrative share
  visibly labeled rather than faking confidence.

## Step 2 — structure

Read `references/sections.md` and generate all 12 sections plus the closing
**Mental Model Summary**, using the vocabulary column matching PROJECT_TYPE.
Depth targeting at every level, per item:

1. What it does (function)
2. Why it's designed that way (reasoning)
3. What happens if you change it (sensitivity)

For each library, tool, or component: one-sentence purpose, why not the
obvious alternative, one common gotcha.

## Step 3 — render

### ASCII mode
Markdown file. Diagrams in fenced code blocks, hard 80-column limit, arrows
and boxes drawn with `─ │ ┌ ┐ └ ┘ ►` or plain ASCII. Diagrams must read
correctly in a terminal with zero styling.

### Sketch mode
Copy `assets/sketch-template.html` and build the document inside it. The
template encodes hard-won rules — keep all of them:

- `color-scheme: only light` in both meta and CSS, plus explicit
  backgrounds on `html` and `body`. Mobile dark-mode auto-darkening
  repaints CSS backgrounds but not SVG fills; without the pin, dark ink
  lands on dark paper and the figures become invisible. This bug shipped
  once. Don't reintroduce it.
- Figures are inline SVGs: shapes in a group with the displacement filter
  (that's the hand-drawn wobble); text in a separate **unfiltered** group
  so labels stay crisp. Unique filter id per SVG.
- Compose figures portrait: viewBox width ≤ 480 so labels survive phone
  scaling. Minimum label size 12.5px in viewBox units.
- System handwriting stack for labels and headers; serif for body prose.
- Color encoding as in Step 1: highlighter fill for facts, red stroke for
  risk/fault paths. The style must carry meaning, not just charm.

## Step 4 — close and deliver

Every run ends with two things after the Mental Model Summary:

1. **Template findings** — if any section's vocabulary strained against
   this project, say so and propose the fix. The template improves by being
   honestly criticized, not defended.
2. Delivery: write the file to the outputs directory (`.md` for ascii,
   `.html` for sketch) and present it. Keep the chat reply short: what was
   generated, what sources it's grounded in, and the single most important
   thing the map revealed.
