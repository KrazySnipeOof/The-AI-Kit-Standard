#!/usr/bin/env python3
"""Build a Bradley Hand, color-coded RTF prestudy outline from a plain-text spec.

Spec format (one outline line per text line, blank lines ignored):
  "# Title"            -> document title (cf1, bold)
  indent level 0       -> major section header (cf2); "[ Chunk Label ]" suffix -> cf5
  indent level 1..n    -> subsection / detail point (cf3)
  {{term}}             -> vocabulary term (cf4), braces removed
Indentation: one TAB or two SPACES per level.

Usage:
  python3 build_prestudy.py SPEC_FILE OUTPUT_DIR [--name BASENAME] [--zip]

Outputs:
  OUTPUT_DIR/BASENAME.rtf            combined outline
  OUTPUT_DIR/lines/NN_slug.rtf       one standalone RTF per outline line
  OUTPUT_DIR/BASENAME_lines.zip      zip of the per-line files (with --zip)
"""

import argparse
import os
import re
import sys
import zipfile

HEADER = (
    r"{\rtf1\ansi\deff0"
    r"{\fonttbl{\f0\fnil Bradley Hand;}}"
    r"{\colortbl ;\red26\green26\blue26;\red41\green98\blue255;"
    r"\red0\green153\blue204;\red230\green126\blue34;\red181\green137\blue91;}"
    r"\f0\fs20 "
)

TERM_RE = re.compile(r"\{\{(.+?)\}\}")
LABEL_RE = re.compile(r"\[\s*(.*?)\s*\]\s*$")


def rtf_escape(text):
    """Escape RTF specials; encode non-ASCII as \\'XX (cp1252)."""
    out = []
    for ch in text:
        if ch in "\\{}":
            out.append("\\" + ch)
        elif ord(ch) < 128:
            out.append(ch)
        else:
            try:
                b = ch.encode("cp1252")
                out.append("".join(f"\\'{byte:02x}" for byte in b))
            except UnicodeEncodeError:
                out.append("?")
    return "".join(out)


def parse_indent(raw):
    """Return (level, content). One tab or two spaces per level."""
    i = 0
    level = 0
    while i < len(raw):
        if raw[i] == "\t":
            level += 1
            i += 1
        elif raw.startswith("  ", i):
            level += 1
            i += 2
        elif raw[i] == " ":  # single stray space: swallow, no level
            i += 1
        else:
            break
    return level, raw[i:]


def segments_for(content, base_color, bold=False):
    """Split content on {{term}} markers into (color, bold, text) segments."""
    segs = []
    pos = 0
    for m in TERM_RE.finditer(content):
        if m.start() > pos:
            segs.append((base_color, bold, content[pos:m.start()]))
        segs.append((4, False, m.group(1)))
        pos = m.end()
    if pos < len(content):
        segs.append((base_color, bold, content[pos:]))
    return segs or [(base_color, bold, "")]


def parse_spec(path):
    """Return list of lines: dicts with indent, segments, major (bool)."""
    lines = []
    with open(path, encoding="utf-8") as f:
        for raw in f:
            raw = raw.rstrip("\n")
            if not raw.strip():
                continue
            level, content = parse_indent(raw)
            if not lines and content.startswith("# "):
                lines.append({
                    "indent": 0,
                    "segments": [(1, True, content[2:].strip())],
                    "major": False,
                })
                continue
            if level == 0:
                label = None
                m = LABEL_RE.search(content)
                if m and m.group(1):
                    label = m.group(1)
                    content = content[:m.start()].rstrip()
                segs = segments_for(content + (" " if label else ""), 2)
                if label:
                    segs.append((5, False, "\x00LABEL\x00" + label))
                lines.append({"indent": 0, "segments": segs, "major": True})
            else:
                lines.append({
                    "indent": level,
                    "segments": segments_for(content, 3),
                    "major": False,
                })
    return lines


def render_line(line):
    parts = ["\\tab" * line["indent"]]
    if line["indent"]:
        parts.append(" ")
    for color, bold, text in line["segments"]:
        if text.startswith("\x00LABEL\x00"):
            body = "[\\~" + rtf_escape(text[len("\x00LABEL\x00"):]) + "\\~]"
        else:
            body = rtf_escape(text)
        parts.append("{{\\cf{:d}{}{}}}".format(int(color), "\\b " if bold else " ", body))
    return "".join(parts)


def slug_for(line, width=48):
    txt = "".join(t.replace("\x00LABEL\x00", "") for _, _, t in line["segments"])
    txt = re.sub(r"[^A-Za-z0-9]+", "_", txt).strip("_")
    return (txt[:width] or "line")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec")
    ap.add_argument("output_dir")
    ap.add_argument("--name", default="prestudy_outline")
    ap.add_argument("--zip", action="store_true", dest="make_zip")
    args = ap.parse_args()

    lines = parse_spec(args.spec)
    if not lines:
        sys.exit("Spec file produced no outline lines.")

    out_dir = os.path.abspath(args.output_dir)
    lines_dir = os.path.join(out_dir, "lines")
    os.makedirs(lines_dir, exist_ok=True)

    # Combined file: \par\par (two blank paragraphs) before each major section.
    combined = [HEADER]
    for i, line in enumerate(lines):
        if line["major"] and i > 0:
            combined.append("\\par\\par")
        combined.append(render_line(line) + "\\par")
    combined.append("}")
    combined_path = os.path.join(out_dir, args.name + ".rtf")
    with open(combined_path, "w", encoding="ascii") as f:
        f.write("\n".join(combined))

    # Per-line standalone files, numbered in reading order.
    pad = max(2, len(str(len(lines))))
    per_line_paths = []
    for n, line in enumerate(lines, start=1):
        fname = f"{n:0{pad}d}_{slug_for(line)}.rtf"
        p = os.path.join(lines_dir, fname)
        with open(p, "w", encoding="ascii") as f:
            f.write(HEADER + render_line(line) + "\\par}")
        per_line_paths.append(p)

    zip_path = None
    if args.make_zip:
        zip_path = os.path.join(out_dir, args.name + "_lines.zip")
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for p in per_line_paths:
                z.write(p, arcname=os.path.basename(p))

    print("Combined outline: " + combined_path)
    print(f"Per-line files ({len(per_line_paths):d}): {lines_dir}")
    if zip_path:
        print("Zip of per-line files: " + zip_path)


if __name__ == "__main__":
    main()
