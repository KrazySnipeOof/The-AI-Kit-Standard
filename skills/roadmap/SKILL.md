---
name: "roadmap"
description: "Generate a beginner-to-mastery roadmap for any topic or skill — five fixed stages, each with theory items, procedural practice items with pass/fail criteria, and a checkpoint — plus a machine-readable tracker ledger (percent, level, next milestone) that feeds the user's skill-progression tracker UI, the best resources (community roadmap, AlgoMonster, videos, problem sets) mapped to every item, and a hand-drawn flowchart image (PNG + SVG). Use this whenever the user asks for a roadmap, learning path, curriculum, or study plan for a skill; asks \"how do I get good at X\" or \"how do I go from beginner to expert in X\"; says they want to start learning something; asks where they stand on a skill; asks to see, draw, or re-render a roadmap picture; reports progress on an existing roadmap (\"I finished the flux drills\", \"check off T2.3 on soldering\"); or invokes /roadmap — even if they never say the word roadmap. Do not use for decomposing one of their existing projects (that is /understand) or for explaining a single concept."
---

# Roadmap — beginner-to-mastery skill roadmaps

Turn a topic into a staged roadmap that runs from "never touched it" to
"could teach it," where every line is either something to understand
(theory) or something to do with a binary pass condition (practice), and
the whole file computes to the three numbers their tracker UI shows: percent
complete, current level, next milestone.

Keep all output
surface-agnostic: plain ASCII markdown that reads identically in claude.ai
and in a raw terminal dump. Never rely on bold, color, or rendering to
carry meaning — checkboxes, IDs, and explicit labels carry it.

## Inputs — resolve, don't interrogate

- **TOPIC** — the skill. Ask only if genuinely unidentifiable.
- **CATEGORY**: `hobby | marketable | other` — infer from context and
  memory; confirm only if it could go either way.
- **STARTING_POINT** — default true beginner. If they state experience,
  pre-check the items that experience clearly covers and say which.
- **BUDGET** — hours/week if stated; otherwise omit pacing, never invent it.

## Mode 1 — generate a new roadmap

### Step 0 — find what people actually use (mandatory, before any item is written)

The roadmap is only useful if it points the user at the things that will
actually teach them. Writing items from memory and tacking two book
titles on the end is the failure this step exists to prevent. Before
drafting, run these searches and keep the results in a scratch list:

1. `<topic> roadmap` and `<topic> learning path` -- find the
   community-standard roadmap for the topic if one exists (for coding
   interviews it is the NeetCode roadmap; for web it is roadmap.sh;
   for a hardware skill it may be a well-known course sequence). Its
   topic order is the default practice order, and its topic list is a
   coverage source.
2. `best free <topic> course`, `<topic> youtube playlist`, `<topic>
   full course` -- the two or three video courses or playlists people
   keep recommending, with URLs.
3. `<topic> problem set` / `<topic> practice` / `<topic> exercises` --
   where the reps come from (a judge, a problem list, a kit, a lab).
4. If they work in a specific language or tool, `<language> tips for
   <topic>` -- the idiom or tooling resources (for Python and DSA that
   is NeetCode's Python for Coding Interviews video and cheat sheet).
5. A syllabus or textbook contents for the coverage check: `<topic>
   syllabus`, `<topic> textbook table of contents`, an OpenCourseWare
   course page.
6. AlgoMonster's version of the topic -- every roadmap, every time.
   the user wants AlgoMonster's take on whatever they ask for, and the
   general searches above never surface it, so go to the site itself:
   a. WebSearch with allowed_domains ["algo.monster"] for the topic,
      then for each sub-topic from the coverage sources ("linked list",
      "heap", "two pointers", ...).
   b. WebFetch https://algo.monster/roadmap (the course catalog) and
      pick every course or tool that covers the topic. In Nov 2026 it
      listed Foundation (basic data structures:
      /courses/foundation/foundation_course_intro), Core Patterns
      (interview patterns, in order at /problems/roadmap), Low-Level
      Design, Quant Interview Prep, Build an LLM from Scratch, Agentic
      Workflows, System Design (links out to systemdesignschool.io),
      and the tools Flowchart (/flowchart), Templates (/templates),
      Keyword to Algo (/problems/keyword_to_algo), Runtime to Algo
      (/problems/runtime_summary), Practice Lists (/practice) and
      per-problem LeetCode editorials (/liteproblems/<number>). Trust
      the fetched catalog over this list; it changes.
   c. For each matching course, WebFetch its intro or any lesson: the
      sidebar is the module and lesson list in AlgoMonster's order.
      Keep each module's name and the URL of its first lesson. For
      practice reps, use its Practice Lists and the /liteproblems/
      editorial of each named problem.
   d. AlgoMonster is paid: WebFetch https://algo.monster/subscribe for
      the current Pro price and date it. Tag a line [free to read] only
      when the fetched page showed the whole lesson with no lock or
      sign-in prompt; otherwise [Pro]. Its Pro plan sells Foundation,
      the Flowchart and the templates as Pro content, so when unsure,
      tag [Pro].
   e. If nothing on algo.monster covers the topic (soldering, chess),
      write the dated "None found" line in the AlgoMonster version
      section and move on. Never force an unrelated AlgoMonster page
      in.
   AlgoMonster's order is shown, not imposed: the community roadmap
   still sets the default practice order unless the user says to follow
   AlgoMonster -- then AlgoMonster's order does.

Also use anything they have already handed over: a video, a PDF, a course
they are following. It goes in the resources with "the course the user
already follows" in its name, and its chapter list becomes a coverage
source.

Prefer free, specific, and current: a URL to one playlist, one video,
one problem list, one chapter -- never "YouTube" or "a textbook".
AlgoMonster is the one paid exception: when item 6 finds its version,
it always goes in, tagged with its access, and "free first" never
bumps it. Date the search in the file. If a search turns up nothing
credible for a topic, say so in the file's notes rather than inventing
a resource.

### The five-stage ladder (fixed — never rename, never resize)

Every roadmap uses exactly these stages so every skill reports the same
level vocabulary to the tracker:

1. Beginner — can set up and perform the most basic act at all
2. Novice — can complete simple tasks unassisted, slowly, with errors
3. Intermediate — reliable on standard tasks; knows why, not just how
4. Advanced — handles hard/novel cases; diagnoses failures; has taste
5. Master — expert-level judgment; could teach it; original work

Each stage contains, in this order:

- 3-7 **theory items** (`T<stage>.<n>`) — concepts and mental models,
  in dependency order. Only theory that unlocks the practice below it;
  no theory-dumping.
- 3-7 **practice items** (`P<stage>.<n>`) — drills, reps, or builds.
  Every one ends with `-- done when: <observable binary condition>`.
  "Practice soldering" is not an item; "tin and solder 20 through-hole
  joints, zero cold joints under a loupe" is.
- 1 **checkpoint** (`C<stage>`) — a single observable test that proves
  the stage's exit criterion. Checkpoints are the tracker's milestones.

Item lines are checkboxes: `- [ ] T2.3 <label>: <text>`. Every T and P
item starts with a short label of 28 characters or fewer, then a colon,
then the full text. The label is what goes in that item's box in the
image, so make it a noun phrase that names the thing ("Hash tables",
"Dynamic array", "40 easy problems"), not a clipped sentence. Checkpoint
lines keep the form `- [ ] C2 CHECKPOINT: <test>` and need no label. IDs are permanent: when
revising a roadmap later, never renumber — append new IDs or mark a line
`[dropped]`. Stable IDs are what make "check off P3.1" work forever.

### Coverage -- leave nothing out

Before writing a single item, list the topic's standard areas from
OUTSIDE sources, not from memory: the community roadmap's topic groups,
a university syllabus, a textbook's table of contents, AlgoMonster's
module list when item 6 found one, and anything they supplied (Step 0
found these). Go down to sub-topic level -- "linked lists" is not an
area, "singly, doubly, circular linked lists" is --
because a self-written list at area level passes its own check while
missing half the content. Every sub-topic must be covered by at least
one item, and every theory area that can be practiced must have
practice behind it.

Record the result in the file as a `## Coverage map` section (between
Stage 5 and the tracker ledger), one line per area:
`- <area> -> <item IDs>`, preceded by a `Sources:` line naming the URLs
the areas were taken from. This is what lets the user audit the roadmap for
gaps at a glance; the renderer checks that every ID in it exists and
that the Sources line is present.

The item caps never justify dropping an area. If a stage is full, fold
the area into a related item (widen its text and its "done when") or
place it in the neighboring stage. Where the top of a field is
open-ended (research-level work), name the families in Stage 5 and say
in the file's notes that they are named, not enumerated -- do not
pretend to list everything.

When revising a roadmap and a gap turns up, add items with new IDs or
widen existing unchecked items; never renumber.

Total across the roadmap: roughly 40-70 items, weighted toward the middle
stages. Fewer items means each percent point is too coarse; more means
checking boxes becomes homework about homework.

### Honesty rules

- State realistic per-stage hour ranges and a total. Mastery of anything
  real is a multi-year, four-digit-hours proposition — say so plainly
  instead of flattering the timeline.
- Resources: 3-6 per stage, taken from Step 0, each on one line in this
  exact form so the renderer can check them:
  `- <name> (<url>) -> <item IDs it serves> -- Weakness: <one line>`.
  Every T and P item in the stage must be served by at least one
  resource (the renderer warns otherwise), and the community-standard
  roadmap, when one exists, appears in every stage it covers with the
  topic groups it covers named. AlgoMonster's version (Step 0 item 6)
  gets one or two lines in every stage its modules teach, in the same
  exact form, named `AlgoMonster <course>: <module> [Pro]` (or
  `[free to read]`), linking that module's first lesson and listing
  the IDs it teaches. When more modules land in one stage, name the
  range in one line ("Modules 3-8, arrays to stack") and link its first
  lesson. These lines count toward the cap of 6, and they sit on top of
  the free resources, never instead of them: every T and P item must
  still be served by at least one non-AlgoMonster line, so the roadmap
  works without Pro. No hype adjectives; the weakness is mandatory and
  specific. Items still stand on their own — a
  capability, not "finish chapter 4 of book X" — the resource line is
  how to get there, the item is what to be able to do.
- If the field moves fast (tooling, frameworks, markets), search before
  recommending anything and date-stamp what you found.

### File format

ALWAYS this exact skeleton:

```
# <Topic> roadmap
Generated: <date> | Category: <hobby|marketable|other>
Progress: [##########..............................] 24% | Level: Novice
Next milestone: C2 -- <checkpoint text>
Estimated total: <range> hours (Beginner <n>h ... Master <n>h+)

## Stage 1 of 5 -- Beginner
Exit criterion: <one sentence>
- [x] T1.1 <label>: <theory item>
- [ ] P1.1 <label>: <practice item> -- done when: <condition>
- [ ] C1 CHECKPOINT: <test>
Resources (free first, searched <date>):
- <name> (<url>) -> <item IDs> -- Weakness: <one line>
(... stages 2-5 ...)

## AlgoMonster version
Course: <AlgoMonster course(s) matched> (<course intro URL>) | Access: <Pro price, what is free>, checked <date>
1. <module or section, in AlgoMonster's order> (<first lesson URL>) -> <item IDs it teaches>
(or the single line: None found -- searched algo.monster for <terms> on <date>)

## Coverage map
Sources: <syllabus or textbook contents URL>; <community roadmap URL>; <AlgoMonster course URL>; <anything they supplied>, all checked <date>
- <area> -> <item IDs, comma separated>

## Tracker ledger
```yaml
skill: <topic>
category: <hobby|marketable|other>
items_total: <n>
items_done: <n>
percent: <integer, items_done/items_total>
level: <lowest stage name containing any unchecked item>
next_milestone: <first unchecked C item text>
updated: <date>
```
```

The AlgoMonster version section is AlgoMonster's own path through the
topic, so the user can follow it straight through: every module in its
order, each mapped to the roadmap items it teaches, and every ID in it
must exist. No checkboxes there -- progress lives only in the T, P,
and C items. The renderer skips this section; the per-stage
AlgoMonster resource lines are what put AlgoMonster in the image.

The ASCII progress bar is 40 chars of `#`/`.`. The ledger is the machine
contract: one card in the tracker UI = name, percent, level, milestone,
read straight from this block. Recompute bar and ledger on every edit.

### Roadmap image (always, after the .md is final)

The .md is the source of truth; the image is a picture of it. Never draw
the image by hand or with ad-hoc code -- run the bundled renderer so every
roadmap looks the same and the picture can never disagree with the file:

```
python <this skill's directory>/scripts/render_roadmap.py <roadmap.md>
```

It writes `<topic-slug>-roadmap.png` and `<topic-slug>-roadmap.svg` next
to the .md (`--out-dir` to change, `--format svg|png|both`). The SVG needs
only the Python standard library; the PNG needs Pillow. If Pillow is
missing, try `pip install pillow` once; if that fails, deliver the SVG
alone and say so.

What the image shows, top to bottom: a status header (percent, level,
next milestone), a root box "How to master <topic>?", then a vertical
spine of five stage boxes ending in a Mastery box. Each stage box
branches left to its theory items and right to its practice items, one
box per item showing ID and short label. Between stages the spine
passes through a diamond for that stage's checkpoint, with the exit
criterion and checkpoint text written beside it, followed by that
stage's resources (name, link, the items each serves, weakness) so the
picture alone tells them what to open next. Done items are filled
and carry a check mark; the current stage and the first unchecked item
are outlined in the accent color and tagged YOU ARE HERE. Every meaning
is also carried by text or shape, never by color alone.

The theory-left / practice-right split is the format the user chose. Keep
it exactly: every stage shows both columns, theory items only on the
left, practice items only on the right, checkpoint on the spine. Never
merge the columns, interleave them, or move items between them to
balance the picture.

Nothing is left out of the image: every T, P, and C item in the file
gets its own box or diamond, and exit criteria, checkpoint text, and
the next milestone are wrapped in full, never cut. The one deliberate
reduction is that item boxes carry ID plus short label; the full item
text and "done when" condition stay in the .md. The renderer proves
this on every run: it must end with `RESULT: OK - nothing left out` and
`drawn: N of N items`.

The look is fixed: dark background, white sketchy double-stroked boxes,
and the Virgil handwriting font bundled at `assets/Virgil.woff2` (SIL
Open Font License; license text beside it). The font is embedded in the
SVG, so the SVG looks the same on any machine. Do not restyle per
roadmap; one consistent look is the point.

The renderer recomputes everything from the checkboxes and prints
`WARNING:` lines when: the header or ledger disagree with the
checkboxes; a stage lacks theory, practice, or its checkpoint; an item
has no short label; a checkbox line is malformed and so missing from
the image; any text had to be cut; a stage has no resources or more
than 6, a resource line has no URL or serves no item, or a T or P item
is served by no resource; or the coverage map is missing, has no
Sources line, has an area with no item, or points at an ID that does
not exist. Treat any warning as a bug in the .md: fix the file, then
re-render until the run ends with `RESULT: OK`. That line means the
file is internally consistent and fully drawn; it does not mean the
topic is fully covered -- only the Sources-backed coverage map
speaks to that. Look at the
PNG once before delivering to catch overlapping elements.

### Delivery

- claude.ai: save as `/mnt/user-data/outputs/<topic-slug>-roadmap.md`,
  render the image beside it, and present the PNG first, then the .md,
  then the SVG.
- Claude Code CLI: write `./roadmaps/<topic-slug>-roadmap.md` (create the
  directory if absent), render beside it, and print all three paths.
- In the reply: name the one resource to open first and the
  community-standard roadmap, with their URLs, plus AlgoMonster's
  version (course and first-lesson URL, or "none found"), then one short
  paragraph on the shape of the path and the single biggest early
  mistake to avoid. No motivational filler. Do not restate the rest of
  the file.

## Mode 2 — update progress on an existing roadmap

Trigger: they report progress, ask their level, or say "check off <ID>".

1. Locate the roadmap file (CLI: `./roadmaps/`; claude.ai: ask them to
   attach it if it isn't in context). NEVER regenerate from scratch — that
   silently resets IDs and history. No file findable = say so and offer
   Mode 1. If the file predates short labels (the renderer warns "has no
   short label"), add a label to each flagged item without changing its
   ID or meaning. If it predates per-item resources (the renderer warns
   "is served by no resource"), run Step 0 and add the resource lines;
   leave the items alone. If it has no `## AlgoMonster version` section,
   run Step 0 item 6 and add the section and the per-stage AlgoMonster
   lines, again leaving the items alone.
2. Check off the reported items. If they describe work loosely ("did a
   bunch of joint practice"), map it to items and name which IDs you
   checked so they can veto.
3. Recompute: percent, bar, level (lowest stage with any unchecked item),
   next milestone (first unchecked checkpoint). Rewrite the file in place.
4. Re-render the image with `scripts/render_roadmap.py` so the boxes, the
   YOU ARE HERE marker, and the header match the new state, and deliver
   it with the updated .md. If they only ask to see or redraw the picture,
   run the renderer on the existing file and change nothing else.
5. Reply in 2-3 sentences: old percent -> new percent, level change if
   any, next milestone. State the numbers in words too — the reply must
   survive a terminal.

## Quality bar before saving

- Every P item has a binary "done when". None reference a resource.
- Every stage has 3-6 resource lines in the exact form, each with a
  URL, the IDs it serves, and a weakness; every T and P item is served.
- The community-standard roadmap for the topic (if one exists) and any
  resource the user supplied are both in the file.
- The `## AlgoMonster version` section is present: AlgoMonster's
  modules in its order, each with a URL and real item IDs, a dated
  access and price line, and matching per-stage AlgoMonster resource
  lines tagged [Pro] or [free to read] -- or the dated "None found"
  line. Every T and P item also has a non-AlgoMonster resource.
- Every T and P item starts with a label of 28 characters or fewer and
  a colon.
- A stranger could grade any checkpoint pass/fail from the text alone.
- Ledger math checks out: percent = round(100 * items_done / items_total).
- File is pure ASCII; renders identically in `cat` and claude.ai.
- The coverage map has a Sources line with outside URLs, lists every
  sub-topic those sources contain, and each points at real item IDs.
- `render_roadmap.py` ended with `RESULT: OK` and the PNG was viewed.