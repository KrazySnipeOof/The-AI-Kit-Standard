---
name: "methodsheet"
description: Turn textbook or course problems (PDF, online textbook, or a YouTube walkthrough) into hand-drawn-style worked-solution "method sheets" - graph-paper notebook pages, two problems per page, each with Given, Formulas, a syntax-highlighted PEP 8 solution panel, step-by-step traced diagrams, a red answer box, and a Watch out box. Use this whenever the user says "method sheet", "/method sheet", "methodsheets", "worked solutions", "drawn-out answers", "solution sheets", or sends a lecture/tutorial video or textbook chapter and wants the problems solved in their notebook style - for any class (data structures and algorithms, linear algebra, circuit analysis, etc.), even if they don't say "method sheet". Any time the sheets contain code, this skill's code-formatting rules apply.
---

# Method Sheets

Renders worked solutions as dark graph-paper notebook pages (cream handwriting, light-blue
headings on box borders, yellow highlights on intermediate results, red double-boxed answer),
TWO problems per page by default. A bundled renderer does all drawing; Claude's job is the
content: picking problems, getting verified answers, and writing the spec file.

This skill runs on claude.ai and in Claude Code CLI. Instructions are stated in words; do not
depend on markdown rendering to carry meaning in chat or terminal output.

## Workflow

Step 1 - Identify the source. Accept a textbook PDF, an online textbook, or a YouTube video.
If a video page cannot be fetched (rate limits are common), identify it by search and use the
matching textbook/course material the user provided as the answer source; say so in one line.

Step 2 - Choose problems. Default: every practice/worked problem in the selected chapters,
in course order. If the user names chapters or problem numbers, do exactly those.

Step 3 - Get answers that are actually right. Use the video's solution or a verified textbook
solution, then trace it by hand on the concrete input you will draw. If the source code has a
bug or does not pass the stated judge (e.g. LeetCode), fix it in the solution, mark the line
with `# fix: <short reason>`, and explain in the problem's `note`. Never present broken code
as the solution.

Step 4 - Headings. `crumb` must match the user's prestudy outline headings for that material
(section numeral + name, then subsection numeral + name), e.g.
"VI. Breadth-First Search  >  V. Practice: Flood Fill". If no prestudy exists, use the
source's own chapter/section titles in the same format.

Step 5 - Write the spec file (see Spec API) and build:

    python3 scripts/build.py SPEC.py OUTPUT_DIR --per-page 2 --zip NAME.zip

Resolve scripts/ relative to this SKILL.md. Requires Pillow, pygments, black. If missing:
`pip install pillow pygments black` (append `--break-system-packages` on claude.ai).

Step 6 - Inspect before delivering. View at least the page with the longest code block and
one page with the most steps, at full resolution (crop if needed). Check: no overlapping text,
code not shrunk below legibility, highlights aligned, every step matches the code.

Step 7 - Deliver.
- claude.ai: copy the page PNGs and the zip to /mnt/user-data/outputs and call present_files
  with the zip first, then the pages in order.
- Claude Code CLI: leave files in OUTPUT_DIR (default ./methodsheets_output) and print the
  absolute paths of the zip and each page.

## Code formatting rules (apply whenever a sheet contains code)

1. Code is never drawn in the handwriting font. Full solutions, code lines, and inline code
   all render in the bundled monospace font with syntax highlighting.
2. Full solutions go in the `code` field as plain source. The build runs `ast.parse` on it
   (a SyntaxError stops the build - fix the code, never bypass the check) and then formats it
   with black: PEP 8 spacing, 4-space indents, double-quoted strings, two blank lines before
   top-level defs after imports. Do not hand-format against black; let it own whitespace.
3. Code fragments inside step text or the Formulas box are whole lines prefixed with "> ".
   Write them exactly as black would: spaces around `=`, comparison and binary operators
   (`x * x + y * y`, `r - l + 1`), a space after every comma, no space before `(` or `[`,
   double quotes for strings, two spaces before an inline `#` comment.
4. Show evaluated results on a separate handwritten line starting with "= " (e.g.
   "> complement = 9 - 2" then "= <hl>7</hl>"). Never write chained pseudo-code like
   `complement = 9 - 2 = 7`, which is not valid Python.
5. Inline code inside a handwritten sentence uses <c>...</c>, e.g. "return <c>slow</c>".
6. Never refer to code by line number in notes or steps - black can shift lines. Refer to
   the `# fix` marker, a function name, or the statement itself.
7. Non-Python code: set `"lang"` to a pygments lexer name (e.g. "java", "cpp", "javascript").
   Black runs only for Python; for other languages write standard style for that language
   with 4-space indents and no tabs.
8. Long lines: the renderer shrinks the code font to fit (floor 19 px). If a line would still
   overflow, restructure the code (name an intermediate) rather than accepting overflow.
9. Every step is commented next to the code it runs. Each step in a problem that has `code`
   must list `"lines": [(match, comment), ...]` naming the line(s) that step exercises; the
   build fails if any step has none, or if a match hits no line or several lines (add an
   occurrence number as a third item to pick one). Matching ignores whitespace and quote
   style, so write `match` as the line looks in normal Python and let black reconcile it.
10. The renderer writes these as `# step N: <comment>` (gold, with a faint band on the line):
    inline and column-aligned when the line plus comment fits the panel, otherwise on its
    own line directly above at the same indent. Steps that share a line and comment merge
    into one (`# steps 2-4: ...`); different comments on one line stack above it. The result
    is re-parsed with `ast.parse`, so comments can never break the code.
11. Step comments say what happens on that line during that step, using the step's concrete
    values (`9 - 2 = 7, not seen`, `drop -6 (the 6)`), in 30 characters or fewer. Reuse the
    exact same comment text across steps when the action is identical so they merge.
12. Remove the source's own explanatory inline comments from lines that get a step comment
    (they would otherwise force the step comment onto its own line). Keep `# fix:` comments.

## Spec API

SPEC.py starts with `from engine import *` and defines:

    DECK = "Deck name shown in page headers"
    SOURCE = "Source credit line for page footers"
    SHEETS = [(slug, spec), ...]   # reading order; pages pair them 2 at a time

Each spec dict:
- title, tag (e.g. "LeetCode 200"), crumb (prestudy headings), goal (one sentence)
- given: {"draw": DIAGRAM, "text": [lines]}
- formula: [lines]  - only the formulas/pattern facts this problem uses
- code: full solution source (string); lang: optional, default "python"
- steps: [{"title": str, "lines": [(match, comment[, occurrence])], "draw": DIAGRAM or None,
  "text": [lines]}], laid out two per row; "lines" is required whenever `code` is present
- answer: one line (big); answer_sub: [lines] incl. complexity
- note: optional Watch out text (bugs in the source, edge cases, interview follow-ups)

Text markup in any line: <hl>yellow highlight</hl>, <r>red</r>, <g>green</g>, <b>blue</b>,
<m>muted</m>, <c>inline code</c>; a leading "> " makes the whole line code.

Diagram builders (each returns a drawable; positions/sizes are automatic):
- A(vals, hl={i: color}, ptrs={i: ("label", color)} or {i: [(l, c), ...]}, window=(l, r, color),
  dim=(i,...), cross=(i,...), label="name", idx=True)  - array / string / T-F row
- LL(vals, hl, ptrs, dim)  - linked list; pointer index len(vals) points at None
- T(w, levels=[[root], [l, r], [ll, lr, rl, rr]], hl={val: color}, dim=(vals), notes={val: "text"})
- G(rows, hl={(r, c): color}, dim=[(r, c)])  - grid / matrix / board
- S(items=["..."], label, hl=(i,))  - queue, map, or result strip (monospace items)
- P(pts=[(x, y)], sel=(i,))  - points on a coordinate plane
- IMG(path, width)  - embed a PNG made elsewhere (e.g. a schemdraw circuit or a matplotlib plot)
- V(d1, d2, ...) stacks vertically; H(left, right, dx) places right at offset dx
Colors: YEL (current/result), GRN (match/kept), RED (mismatch/removed), BLUE, ORG, BLUED (done).

Use small concrete inputs (4-7 elements) so every step fits; 3-4 steps per problem is ideal.
examples/dsa_patterns_spec.py is a complete 13-problem reference spec.

## Non-code subjects

Linear algebra and circuit analysis use the same page layout with handwritten math in step
text. Put matrices in G(...) grids. There is no built-in schematic primitive: draw circuits
with schemdraw (pip install schemdraw) using white lines on a transparent background, save
PNGs, and place them with IMG(...). Omit the `code` field and the solution panel is replaced
by nothing - put the governing equations in `formula` instead.
