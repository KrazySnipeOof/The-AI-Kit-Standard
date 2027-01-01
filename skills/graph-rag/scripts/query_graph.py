#!/usr/bin/env python3
"""Query a graph.json built by build_graph.py. Local BFS — zero API cost.

Subcommands:
    hubs       [--top N] [--json]          concepts several notes converge on
    query      "kw1 kw2 ..." [--depth D]   BFS neighborhood around keyword matches
    neighbors  "Node Name"                 direct connections of one node
    context    "kw1 kw2 ..." [--top N]     markdown block to paste into a synthesis prompt

Usage:
    python query_graph.py <graph.json> hubs --top 10
    python query_graph.py <graph.json> query "stop loss invalidation risk sizing" --depth 2 --json
    python query_graph.py <graph.json> context "position sizing drawdown" > graph_context.md
"""
import argparse
import json
import sys
from collections import defaultdict, deque
from pathlib import Path


def load(path):
    g = json.loads(Path(path).read_text(encoding="utf-8"))
    adj = defaultdict(set)
    for e in g["edges"]:
        adj[e["source"].lower()].add(e["target"])
        adj[e["target"].lower()].add(e["source"])
    nodes = {n["id"].lower(): n for n in g["nodes"]}
    return g, nodes, adj


def match_seeds(nodes, keywords):
    """A node matches if any keyword appears in its label (or vice versa)."""
    kws = [k.lower() for k in keywords if len(k) > 2]
    scored = []
    for key, n in nodes.items():
        hits = sum(1 for k in kws if k in key or any(k in tok or tok in k for tok in key.split()))
        if hits:
            scored.append((hits, n["degree"], n["id"]))
    return [t[2] for t in sorted(scored, reverse=True)]


def bfs(adj, seeds, depth):
    seen = {s: 0 for s in seeds}
    q = deque(seeds)
    while q:
        cur = q.popleft()
        if seen[cur] >= depth:
            continue
        for nxt in sorted(adj[cur.lower()]):
            if nxt not in seen:
                seen[nxt] = seen[cur] + 1
                q.append(nxt)
    return seen  # node -> distance


def cmd_hubs(g, nodes, adj, args):
    hubs = [n for n in g["nodes"] if n["type"] == "concept" and n["degree"] >= args.min_degree]
    hubs = hubs[: args.top]
    if args.json:
        print(json.dumps(hubs, indent=2, ensure_ascii=False))
        return
    if not hubs:
        print("no concept reaches min degree — the corpus may be too small or under-linked")
    for n in hubs:
        conv = ", ".join(n["linked_from"]) or "—"
        print(f"{n['id']}  (degree {n['degree']})  ← {conv}")


def cmd_query(g, nodes, adj, args):
    seeds = match_seeds(nodes, args.keywords.split())
    if not seeds:
        print(f"no nodes match: {args.keywords}", file=sys.stderr)
        sys.exit(1)
    reach = bfs(adj, seeds[: args.max_seeds], args.depth)
    rows = sorted(
        ((dist, -nodes[n.lower()]["degree"], n) for n, dist in reach.items()),
    )
    result = [
        {"node": n, "distance": d, "degree": nodes[n.lower()]["degree"],
         "type": nodes[n.lower()]["type"],
         "linked_from": nodes[n.lower()]["linked_from"]}
        for d, _negdeg, n in rows
    ]
    if args.json:
        print(json.dumps({"seeds": seeds[: args.max_seeds], "neighborhood": result},
                         indent=2, ensure_ascii=False))
        return
    print(f"seeds: {', '.join(seeds[: args.max_seeds])}")
    for r in result:
        mark = "●" if r["distance"] == 0 else "·" * r["distance"]
        print(f"  {mark} {r['node']}  (degree {r['degree']}, {r['type']})")


def cmd_neighbors(g, nodes, adj, args):
    key = args.node.lower()
    if key not in nodes:
        print(f"unknown node: {args.node}", file=sys.stderr)
        sys.exit(1)
    for n in sorted(adj[key]):
        print(f"{n}  (degree {nodes[n.lower()]['degree']})")


def cmd_context(g, nodes, adj, args):
    """Emit the structural summary a synthesis prompt should receive."""
    print("## Graph context (auto-generated, deterministic)")
    s = g["stats"]
    print(f"\nCorpus: {s['notes']} notes, {s['concepts']} concepts, {s['edges']} edges.\n")
    print("### Hubs — concepts multiple notes converge on")
    hubs = [n for n in g["nodes"] if n["type"] == "concept" and n["degree"] >= 2][: args.top]
    if not hubs:
        print("(none yet — corpus is small or under-linked)")
    for n in hubs:
        print(f"- **{n['id']}** (degree {n['degree']}) ← {', '.join(n['linked_from'])}")
    if args.keywords:
        seeds = match_seeds(nodes, args.keywords.split())
        if seeds:
            reach = bfs(adj, seeds[: args.max_seeds], args.depth)
            print(f"\n### Neighborhood for: {args.keywords}")
            for n, d in sorted(reach.items(), key=lambda kv: (kv[1], -nodes[kv[0].lower()]["degree"])):
                nd = nodes[n.lower()]
                rel = "match" if d == 0 else f"{d} hop{'s' if d > 1 else ''}"
                print(f"- {nd['id']} ({rel}, degree {nd['degree']})")
            touched = sorted({src for n in reach for src in nodes[n.lower()]["linked_from"]})
            if touched:
                print("\n### Notes to read in full for this question")
                for t in touched:
                    print(f"- {t}")
    if s["notes_with_no_links"]:
        print("\n### Blind spots — notes contributing no structure")
        for t in s["notes_with_no_links"]:
            print(f"- {t}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("graph", help="path to graph.json")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("hubs")
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--min-degree", type=int, default=2)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("query")
    p.add_argument("keywords")
    p.add_argument("--depth", type=int, default=2)
    p.add_argument("--max-seeds", type=int, default=6)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("neighbors")
    p.add_argument("node")

    p = sub.add_parser("context")
    p.add_argument("keywords", nargs="?", default="")
    p.add_argument("--top", type=int, default=8)
    p.add_argument("--depth", type=int, default=2)
    p.add_argument("--max-seeds", type=int, default=6)

    args = ap.parse_args()
    g, nodes, adj = load(args.graph)
    {"hubs": cmd_hubs, "query": cmd_query,
     "neighbors": cmd_neighbors, "context": cmd_context}[args.cmd](g, nodes, adj, args)


if __name__ == "__main__":
    main()
