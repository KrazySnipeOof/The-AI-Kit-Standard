#!/usr/bin/env python3
"""Lint concept names in a graph.json for vault entropy.

Model output is a draft; this is the code that validates it. Catches the
classic failure where hub signal silently splits across near-duplicate
names — [[Order Block]] vs [[order blocks]] vs [[Order-Block]] — so degree
counts stay honest.

Usage:
    python lint_links.py <graph.json>

Exit code 1 if merge candidates exist (so a pipeline can fail loudly), else 0.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path


def norm(label: str) -> str:
    """Case-, punctuation- and (naively) plural-insensitive key."""
    s = re.sub(r"[\-_/]+", " ", label.lower())
    s = re.sub(r"[^\w\s]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    words = s.split()
    if words:
        last = words[-1]
        if len(last) > 3 and last.endswith("ies"):
            words[-1] = last[:-3] + "y"
        elif len(last) > 3 and last.endswith("es") and not last.endswith("ss"):
            words[-1] = last[:-2]
        elif len(last) > 3 and last.endswith("s") and not last.endswith("ss"):
            words[-1] = last[:-1]
    return " ".join(words)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    g = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    concepts = [n for n in g["nodes"] if n["type"] == "concept"]

    groups = defaultdict(list)
    for n in concepts:
        groups[norm(n["id"])].append(n)

    dupes = {k: v for k, v in groups.items() if len(v) > 1}
    if dupes:
        print("MERGE CANDIDATES — same concept, split hub signal:")
        for k, ns in sorted(dupes.items()):
            ns.sort(key=lambda n: -n["degree"])
            canonical = ns[0]["id"]
            variants = ", ".join(f"{n['id']} (deg {n['degree']})" for n in ns)
            print(f"  {variants}")
            print(f"    → rename all to: [[{canonical}]]  (highest degree wins)")
    else:
        print("no near-duplicate concept names found")

    singles = [n["id"] for n in concepts if n["degree"] == 1]
    if singles:
        print(f"\n{len(singles)} concept(s) mentioned by only one note "
              f"(fine early on; hubs need convergence): {', '.join(singles[:12])}"
              + (" …" if len(singles) > 12 else ""))

    sys.exit(1 if dupes else 0)


if __name__ == "__main__":
    main()
