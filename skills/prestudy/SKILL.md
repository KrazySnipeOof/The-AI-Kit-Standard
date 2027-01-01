---
name: "prestudy"
description: "Build a color-coded, Bradley Hand RTF prestudy outline from a textbook, chapter PDF, lecture notes, or tutorial document, delivered as one combined .rtf plus one .rtf per line for importing as individual text boxes into Notability. Use this whenever the user asks for a \"prestudy\", \"prestudy outline\", \"study outline\", \"chapter outline\", \"skeleton notes\", or asks to turn a textbook/PDF/course material into Notability-ready notes — even if they don't mention RTF or formatting. Also use when the user asks to outline a document \"for Notability\" or \"as text boxes\"."
---

# Prestudy Outline Builder

Turns source material (textbook PDF, chapter, lecture notes, tutorial) into a skeletal,
color-coded prestudy outline in RTF, in the user's fixed visual scheme, and delivers it
as (a) one combined .rtf and (b) one .rtf per line for individual Notability text boxes.

The outline follows ONLY the source's own heading structure, but every line is a SHORT
SUMMARIZED TITLE, not the textbook's exact wording:
- Chapter line = one line per chapter, ONLY when the source covers more than one
  chapter. It names the chapter ("Chapter 2 - Matrix Algebra"), is near-black bold
  like the document title, and sits on its own line above that chapter's sections.
- Level 0 = one line per numbered section (e.g. 1.5), renamed to a 2-5 word summary.
  Section Roman numerals restart at I. under every chapter line.
- Level 1 = one line per bold subheading inside that section, renamed to a 2-5 word
  summary.
Nothing else. No lettered points (A., B., C.), no extra subsections beyond the bold
subheadings, no detail lines pulled from body text, tables, figures, or exercises.

Colors, stated in words:
- Near-black bold: the document title and chapter lines.
- Dark blue: level-0 section headers. They are ALWAYS solid dark blue and never
  contain orange vocab terms.
- Light blue: level-1 subheadings.
- Orange: vocab terms, on level-1 lines only.
- Light brown: thematic chunk labels in square brackets at the end of a section
  header, and NOTHING else. Chapter lines are never brown and never in brackets.

Example renames:
- "Using the laws of propositional logic to show logical equivalence" -> "Laws of Equivalence Proofs"
- "Translating between English statements and quantified statements" -> "English-Logic Translation"
- "Multiple uses of existential instantiation: a common mistake" -> "Existential Instantiation Pitfall"
- "1.5 Laws of propositional logic" -> "Propositional Logic Laws"

This skill runs on both claude.ai (visual chat, container filesystem, present_files) and
Claude Code CLI (plain terminal, local filesystem). All instructions below state actions
explicitly in words. Do not rely on markdown rendering to carry meaning; the rendered
deliverable is RTF, and all chat/terminal communication should read correctly as plain text.

## Workflow

Step 1 - Read the source and extract its heading structure: the chapter headings (when
the source covers more than one chapter), the numbered section titles and, inside each,
the bold subheadings. If the document content is already in context,
use it. If only a file path was provided, read the file first (on claude.ai, consult the
file-reading or pdf-reading skill for the right extraction method). For web textbooks
(zyBooks and similar), pull the heading elements from the page DOM (section title = h1,
bold subheadings = h3) and skim the bolded key terms (span.term) so summaries use the
right vocabulary. Ignore figure/table/participation-activity captions
(e.g. "Table 1.1.1: ...", "1.1.2: Truth table for ...").

Count the chapters before drafting. A source is multi-chapter when its numbered
sections belong to two or more chapters (for example sections 1.1-1.10 and 2.1-2.6, or
a course-wide video guide or syllabus). A source that is one chapter is single-chapter.

Step 2 - Draft the outline following the Content Rules below: one line per source
heading, each rewritten as a short summarized title. For a multi-chapter source, put a
chapter line above each chapter's sections and restart the section numerals at I.

Step 3 - Write the outline as a plain-text spec file using the Spec Format below
(one outline line per text line, indent levels 0 and 1 only).

Step 4 - Before running the generator, check the spec: each level-1 line corresponds to
exactly one bold subheading in the source (same count, same order); every title is
2-5 words in Title Case; there is no line deeper than level 1 and no line starting with
a letter label such as "A.", "B.", "C."; and NO level-0 section line contains "{{" or
"}}" (strip the braces from any section header, leaving the words in place).
For a multi-chapter source also check: there is exactly one chapter line per source
chapter, in source order, written as "## Chapter N - Title" with no brackets and no
braces on the line; no section line appears above the first chapter line; the first
section line under every chapter line starts with "I." and the numerals count up from
there without carrying over from the previous chapter; and the first section line under
every chapter line ends with a bracket chunk label.
Fix anything that fails. Then run the generator.

Single-chapter outline (no chapter lines) - run the bundled script directly:

    python3 scripts/build_prestudy.py SPEC_FILE OUTPUT_DIR --name BASENAME --zip

(Resolve scripts/ relative to this SKILL.md's directory.)

Multi-chapter outline (the spec has "## Chapter" lines) - the bundled script does not
know chapter lines, so run it through the chapter wrapper. Save the code below, exactly
as written, to a scratch file named build_prestudy_chapters.py in a temporary or working
directory (NOT inside the skill directory):

```python
#!/usr/bin/env python3
"""Run build_prestudy.py with chapter-line support ("## Chapter N - Title")."""
import sys

sys.path.insert(0, sys.argv.pop(1))  # first argument: the skill's scripts/ directory
import build_prestudy as bp

_parse = bp.parse_spec


def parse_spec(path):
    lines = _parse(path)
    for line in lines:
        text = "".join(t for _, _, t in line["segments"])
        if line["indent"] == 0 and text.startswith("## "):
            line["segments"] = [(1, True, text[3:].strip())]  # cf1 near-black, bold
            line["major"] = True  # two blank paragraphs before it
    return lines


bp.parse_spec = parse_spec
bp.main()
```

Then run it, giving the absolute path of this skill's scripts/ directory as the first
argument, followed by the same arguments the bundled script takes:

    python3 build_prestudy_chapters.py SCRIPTS_DIR SPEC_FILE OUTPUT_DIR --name BASENAME --zip

After a multi-chapter run, confirm in the combined .rtf that the text "##" appears
nowhere, that each chapter appears as {\cf1\b Chapter N - Title}, and that the number
of \cf5 runs equals the number of bracket chunk labels in the spec.

Either way the generator emits:
- OUTPUT_DIR/BASENAME.rtf                  (combined outline)
- OUTPUT_DIR/lines/NN_slug.rtf             (one file per line, numbered in reading order)
- OUTPUT_DIR/BASENAME_lines.zip            (all per-line files, only with --zip)

Step 5 - Deliver, surface by surface:
- On claude.ai: copy the combined .rtf and the lines zip to /mnt/user-data/outputs and
  call present_files with both. Do not present the bare lines/ folder or 100 loose files.
- On Claude Code CLI: leave the files where the script wrote them (default a
  prestudy_output/ directory under the current working directory unless the user names a
  destination) and print the absolute paths of the combined file, the lines directory,
  and the zip, in words, so the user can find them without any UI.

Never produce a PDF, docx, or plain-text version of the outline unless explicitly asked.

## Content Rules

1. Major sections: each numbered section of the source becomes a Roman-numeral header at
   indent level 0 (I., II., III., ...), in source order. In a single-chapter outline the
   numerals run straight through. In a multi-chapter outline they RESTART at I. under
   every chapter line - the first section of Chapter 2 is "I.", never a continuation of
   Chapter 1's count.
2. Chapters: when the source covers more than one chapter, each chapter gets its own
   chapter line directly above its first section, in source order. Write it as
   "Chapter N - Title", where N is the source's own chapter number in Arabic digits
   (1, 2, 3 - not Roman, so it is never confused with a section numeral) and Title is
   the chapter's name summarized to 2-5 words in Title Case. If the source gives the
   chapter number but no chapter name, build a 2-4 word name from that chapter's
   section titles and tell the user which chapter names were supplied this way. A
   chapter line is near-black bold like the document title: it is never brown, never
   in square brackets, and never contains {{ }} vocab braces. A single-chapter outline
   has no chapter line: the document title already names the chapter.
3. Subsections: each bold subheading inside that section becomes a Roman-numeral line at
   indent level 1, restarting at I. inside every major section, in source order.
4. Summarized titles: never copy a heading verbatim when it is longer than ~5 words.
   Rewrite every section and subheading as a 2-5 word Title Case label that names the
   core topic (the concept or technique the heading covers), e.g. "Laws of Equivalence
   Proofs". Drop filler words ("Using", "The", "Introduction to", "More examples of",
   "a common mistake"). Short headings that are already a clean label ("Divides",
   "Counterexamples") may stay as-is. Keep sibling titles distinct from each other.
5. Skip boilerplate headings: "Additional exercises", "Exercises", "Summary",
   "Key terms", "Review", and similar practice/wrap-up headings are not outlined.
6. A section with no bold subheadings gets only its level-0 line. Do not invent
   subsections for it.
7. No lettered points: never write A., B., C. or any level deeper than 1. No trailing
   cues after "->" or ";" - the title alone is the line.
8. Vocabulary: when a level-1 (subheading) title names a key term from the source (a
   bolded term), wrap that term in {{double braces}}; aim for 5-15 per chapter. Terms
   render orange. NEVER put {{ }} on a level-0 section header - section headers stay
   entirely dark blue even when they name a key term. Do not append a glossary and do
   not lengthen a title just to place a term.
9. Thematic chunks: group related major sections and put the chunk label in square
   brackets at the end of the FIRST section header of that chunk, e.g.
   "II. Cyber Threats [ Threat Detection ]". Every major section belongs to exactly one
   chunk; only the chunk's first section carries the label. Brown is used for these
   chunk labels and for nothing else. In a multi-chapter outline, chunk the sections
   INSIDE each chapter: a chunk never runs across a chapter line, so the first section
   under every chapter line starts a new chunk and carries a label; and a chunk label
   names a narrower theme than its chapter (in "Chapter 3 - Determinants", use
   "[ Computing Determinants ]", not "[ Determinants ]").
10. Stay ASCII in the spec where possible (hyphen instead of em dash, "->" instead of
   arrows). The generator escapes any non-ASCII characters as \'XX automatically.

## Spec Format (input to the generator)

Plain text file. One outline line per text line. Blank lines are ignored.

- A line starting with "# " is the document title (exactly one, first line).
- A line starting with "## " (no indentation) is a chapter line, written
  "## Chapter N - Title". Multi-chapter outlines only. It renders near-black bold with
  the "## " removed, and it needs the chapter wrapper from Step 4.
- Indentation sets the level: one TAB or two SPACES per level.
  Level 0 = section, level 1 = bold subheading. Do not use level 2 or deeper.
- {{term}} marks a vocabulary term (rendered orange, braces removed). Allowed on
  level-1 lines only.
- [ Chunk Label ] at the end of a level-0 section line marks a thematic chunk label
  (rendered light brown; the generator inserts \~ non-breaking spaces inside
  the brackets). Never put a bracket label on a chapter line or on a line by itself.

Example spec, single chapter (source headings from a discrete math chapter, summarized):

    # Discrete Math Ch. 1 - Prestudy Outline
    I. Logical Operations [ Propositional Logic ]
      I. {{Conjunction}}
      II. Conjunction in English
      III. {{Disjunction}}
      IV. Inclusive vs Exclusive Or
    II. Logical Equivalence [ Equivalence ]
      I. Truth Table Equivalence
      II. {{De Morgan's Laws}}

Example spec, multi-chapter (a linear algebra course guide; note the "## " chapter
lines, the section numerals restarting at I. under each one, and the brown chunk labels
grouping sections inside each chapter):

    # Linear Algebra - Prestudy Outline
    ## Chapter 1 - Linear Equations
    I. Linear Systems [ Solving Systems ]
      I. Systems of {{Linear Equations}}
    II. Row Reduction and Echelon Forms
      I. Solving by {{Row Reduction}}
      II. More Variables Than Equations
    III. Vector Equations [ Vector and Matrix Forms ]
      I. {{Vectors}}
      II. {{Span}}
    ## Chapter 2 - Matrix Algebra
    I. Matrix Operations [ Matrix Arithmetic ]
      I. Operations on Matrices
      II. {{Matrix Multiplication}}
    II. Matrix Inverse [ Invertibility ]
      I. {{Elementary Matrices}}

## RTF Output Contract (what the generator guarantees)

The generator owns these mechanics; do not hand-write RTF unless the script is broken.
If you must hand-write, reproduce exactly:

- Header: {\rtf1\ansi\deff0 with font table {\fonttbl{\f0\fnil Bradley Hand;}} and
  body in \f0\fs20 (Bradley Hand, 10pt; RTF sizes are half-points).
- Color table, in this exact order:
  {\colortbl ;\red26\green26\blue26;\red41\green98\blue255;\red0\green153\blue204;\red230\green126\blue34;\red181\green137\blue91;}
  cf1 = near-black (title and chapter lines, bold), cf2 = dark blue (level-0 section
  headers, no orange inside), cf3 = light blue (level-1 subheadings), cf4 = orange
  (vocab terms, level-1 only), cf5 = light brown (chunk labels in brackets on section
  headers, and nothing else).
- Chapter lines: one standalone line in near-black bold with no brackets, e.g.
  {\cf1\b Chapter 2 - Matrix Algebra}\par - the same run style as the title.
- Two blank paragraphs (\par\par) before each chapter line and before each new major
  section in the combined file.
- Indentation via \tab per level.
- Non-ASCII characters escaped as \'XX; \~ used for spacing inside bracket labels.
- Per-line files: each is a complete standalone RTF (same header, font, colors)
  containing exactly one outline line, filename NN_slug.rtf zero-padded in reading order.
  Chapter lines get their own per-line file like every other line
  (e.g. 02_Chapter_1_Linear_Equations.rtf).

## Failure Handling

If Bradley Hand is unavailable on the user's device, RTF readers substitute a default
font because of the \fnil fallback; the file is still valid. Mention this only if the
user reports a font problem. If the generator errors, print the error verbatim, fix the
spec (the most common cause is inconsistent indentation), and rerun; do not silently
fall back to a different output format.

If the combined .rtf shows a chapter as dark blue text that still begins with "## ",
the bundled script was run directly on a multi-chapter spec. Rerun through the chapter
wrapper from Step 4; do not hand-edit the RTF.