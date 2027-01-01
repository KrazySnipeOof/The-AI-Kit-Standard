#!/usr/bin/env python3
"""Build graph.json from [[wikilink]]s in a folder of markdown notes.

Deterministic, stdlib-only, zero API cost. Notes and the concepts they link
become nodes; each [[wikilink]] becomes an edge from the note to the concept.
Embeds (targets with a file extension, or ![[...]]) are treated as attachments,
not concepts, and are excluded — mirroring the design rule that images belong
to a manifest, while bare [[concepts]] belong to the graph.

Usage:
    python build_graph.py <vault_dir> [--out graph.json] [--quiet]
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

WIKILINK = re.compile(r"(!?)\[\[([^\[\]\n]+?)\]\]")
FENCED_CODE = re.compile(r"^(```|~~~).*?^\1\s*$", re.DOTALL | re.MULTILINE)
INLINE_CODE = re.compile(r"`[^`\n]+`")
EXTENSION = re.compile(r"\.[A-Za-z0-9]{1,5}$")


def canonical_target(raw: str) -> str:
    """[[Target#Heading|alias]] -> 'Target'. Collapse internal whitespace."""
    target = raw.split("|")[0].split("#")[0].strip()
    return re.sub(r"\s+", " ", target)


def strip_code(text: str) -> str:
    """Remove fenced blocks and inline code so code samples never mint concepts."""
    text = FENCED_CODE.sub("", text)
    return INLINE_CODE.sub("", text)


def build(vault: Path):
    files = sorted(p for p in vault.rglob("*.md") if p.is_file())
    if not files:
        sys.exit(f"error: no .md files found under {vault}")

    display = {}                       # lower id -> display label (notes: title; concepts: most-used casing)
    casing = defaultdict(lambda: defaultdict(int))  # lower id -> {surface form: mentions}
    node_type = {}                     # lower id -> "note" | "concept"
    edge_counts = defaultdict(int)     # (src_lower, dst_lower) -> mention count
    sources = defaultdict(set)         # dst_lower -> set of note ids linking to it
    embeds_seen = defaultdict(set)     # note lower -> embed targets (reported, not graphed)

    for f in files:
        stem = re.sub(r"\s+", " ", f.stem.strip())
        key = stem.lower()
        display[key] = stem            # note title casing is canonical
        node_type[key] = "note"

    for f in files:
        note_key = re.sub(r"\s+", " ", f.stem.strip()).lower()
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"warning: skipping {f}: {e}", file=sys.stderr)
            continue
        for is_embed, raw in WIKILINK.findall(strip_code(text)):
            target = canonical_target(raw)
            if not target:
                continue
            tkey = target.lower()
            if is_embed or EXTENSION.search(target):
                embeds_seen[note_key].add(target)
                continue
            if tkey == note_key:
                continue               # self-link carries no structure
            casing[tkey][target] += 1
            node_type.setdefault(tkey, "concept")
            edge_counts[(note_key, tkey)] += 1
            sources[tkey].add(note_key)

    # Concepts take their most-used surface form (ties: prefer a cased variant),
    # so one stray lowercase link can't set the display name for everyone.
    for tkey, forms in casing.items():
        if node_type[tkey] == "concept":
            display[tkey] = max(forms, key=lambda f: (forms[f], f != f.lower()))

    out_deg = defaultdict(int)
    in_deg = defaultdict(int)
    for (src, dst) in edge_counts:
        out_deg[src] += 1
        in_deg[dst] += 1

    nodes = []
    for key in sorted(display, key=lambda k: (-(in_deg[k] + out_deg[k]), k)):
        nodes.append({
            "id": display[key],
            "type": node_type[key],
            "degree": in_deg[key] + out_deg[key],
            "in_degree": in_deg[key],
            "out_degree": out_deg[key],
            "linked_from": sorted(display[s] for s in sources.get(key, ())),
        })
    edges = [
        {"source": display[s], "target": display[d], "count": c}
        for (s, d), c in sorted(edge_counts.items())
    ]
    stats = {
        "notes": sum(1 for t in node_type.values() if t == "note"),
        "concepts": sum(1 for t in node_type.values() if t == "concept"),
        "edges": len(edges),
        "embeds_excluded": sum(len(v) for v in embeds_seen.values()),
        "notes_with_no_links": sorted(
            display[k] for k, t in node_type.items() if t == "note" and out_deg[k] == 0
        ),
    }
    return {"nodes": nodes, "edges": edges, "stats": stats}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("vault", help="folder of .md notes (searched recursively)")
    ap.add_argument("--out", default="graph.json", help="output path (default ./graph.json)")
    ap.add_argument("--quiet", action="store_true", help="suppress the summary")
    args = ap.parse_args()

    graph = build(Path(args.vault))
    Path(args.out).write_text(json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8")

    if not args.quiet:
        s = graph["stats"]
        print(f"wrote {args.out}: {s['notes']} notes, {s['concepts']} concepts, "
              f"{s['edges']} edges ({s['embeds_excluded']} embeds excluded)")
        hubs = [n for n in graph["nodes"] if n["type"] == "concept" and n["degree"] >= 2][:5]
        for n in hubs:
            print(f"  hub: {n['id']} (degree {n['degree']})")
        if s["notes_with_no_links"]:
            print(f"  note(s) with no outgoing links: {', '.join(s['notes_with_no_links'])}")


if __name__ == "__main__":
    main()
