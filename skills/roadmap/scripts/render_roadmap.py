#!/usr/bin/env python3
"""Render a roadmap .md file (roadmap skill format) as a hand-drawn flowchart.

Look: dark whiteboard, sketchy white boxes, handwriting font. A central spine
runs top to bottom: root box -> stage 1 -> checkpoint C1 -> stage 2 -> ... ->
Mastery. Each stage box branches left to its theory items and right to its
practice items.

Usage:
    python render_roadmap.py <roadmap.md> [--out-dir DIR] [--format both|svg|png]

Writes <stem>.svg (stdlib only) and <stem>.png (needs Pillow; skipped with a
note if Pillow is missing). All numbers are recomputed from the checkboxes,
and the script prints WARNING lines if the header or ledger disagree with
them, so it doubles as a ledger validator.
"""
import argparse
import base64
import io
import itertools
import os
import random
import re
import sys
import zlib
from xml.sax.saxutils import escape

STAGES = ["Beginner", "Novice", "Intermediate", "Advanced", "Master"]
FONT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "Virgil.woff2")
LABEL_MAX = 28

# ---------- parsing ----------

ITEM_RE = re.compile(r"^- \[( |x|X)\] ([TPC])(\d)(?:\.(\d+))? (.*)$")


def short_label(text):
    """Label = text before the first ': ' when that prefix is short enough."""
    head, sep, _ = text.partition(": ")
    if sep and len(head) <= LABEL_MAX:
        return head, True
    words = text.split()
    out = ""
    for w in words:
        if len(out) + len(w) + 1 > LABEL_MAX - 3:
            break
        out = (out + " " + w).strip()
    return (out or text[:LABEL_MAX - 3]) + "...", False


def parse_resource(s):
    """'- <name> (<url>) -> <item IDs> -- Weakness: <note>' -> dict, or None."""
    head, _, note = s.partition(" -- ")
    m = re.search(r"\((https?://[^\s)]+)\)", head)
    if not m:
        return None
    name = head[:m.start()].strip()
    ids = re.findall(r"[TPC]\d(?:\.\d+)?", head[m.end():])
    return {"name": name, "url": m.group(1), "ids": ids, "note": note.strip()}


def parse(path):
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    data = {"topic": "Untitled", "generated": "", "category": "", "estimate": "",
            "hours": {}, "stages": [{"name": n, "exit": "", "items": [], "resources": [],
                                     "bad_resources": []} for n in STAGES],
            "ledger": {}, "unparsed": [], "dropped": 0, "coverage": None, "cov_sources": []}
    stage = None
    in_ledger = False
    in_cov = False
    in_res = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("# ") and data["topic"] == "Untitled":
            data["topic"] = re.sub(r"\s+roadmap\s*$", "", s[2:], flags=re.IGNORECASE)
        elif s.startswith("Generated:"):
            m = re.match(r"Generated:\s*(.*?)\s*\|\s*Category:\s*(.*)", s)
            if m:
                data["generated"], data["category"] = m.group(1), m.group(2)
        elif s.startswith("Estimated total:"):
            data["estimate"] = s
            for name, hrs in re.findall(r"(Beginner|Novice|Intermediate|Advanced|Master)\s+([\d,\-]+h\+?)", s):
                data["hours"][name] = hrs
        elif s.startswith("## Stage"):
            m = re.match(r"## Stage (\d)", s)
            stage = int(m.group(1)) - 1 if m and 1 <= int(m.group(1)) <= 5 else None
            in_ledger = in_cov = in_res = False
        elif s.startswith("## Tracker ledger"):
            stage, in_ledger, in_cov = None, True, False
        elif s.startswith("## Coverage map"):
            stage, in_ledger, in_cov = None, False, True
            data["coverage"] = []
        elif s.startswith("## "):
            stage, in_ledger, in_cov = None, False, False
        elif in_cov:
            if s.lower().startswith("sources:"):
                data["cov_sources"] = re.findall(r"https?://[^\s)\]]+", s)
            elif s.startswith("- "):
                area, sep, ids = s[2:].partition(" -> ")
                data["coverage"].append((area.strip(), re.findall(r"[TPC]\d(?:\.\d+)?", ids) if sep else []))
        elif in_ledger:
            m = re.match(r"(\w+):\s*(.*)", s)
            if m:
                data["ledger"][m.group(1)] = m.group(2)
        elif stage is not None:
            if s.startswith("Exit criterion:"):
                data["stages"][stage]["exit"] = s[len("Exit criterion:"):].strip()
                in_res = False
            elif s.lower().startswith("resources"):
                in_res = True
            elif in_res and s.startswith("- "):
                r = parse_resource(s[2:])
                (data["stages"][stage]["resources"] if r else data["stages"][stage]["bad_resources"]).append(r or s)
            elif s.startswith("- ["):
                in_res = False
                m = ITEM_RE.match(s)
                if "[dropped]" in s:
                    data["dropped"] += 1
                elif s.startswith("- [") and not m:
                    data["unparsed"].append(s)
                if m and "[dropped]" not in s:
                    kind = m.group(2)
                    iid = kind + m.group(3) + ("." + m.group(4) if m.group(4) else "")
                    text = re.sub(r"^CHECKPOINT:\s*", "", m.group(5))
                    label, has = ("", True) if kind == "C" else short_label(text)
                    data["stages"][stage]["items"].append(
                        {"id": iid, "kind": kind, "done": m.group(1).lower() == "x",
                         "text": text, "label": label, "has_label": has})
    return data


def summarize(data):
    items = [it for st in data["stages"] for it in st["items"]]
    total, done = len(items), sum(it["done"] for it in items)
    pct = round(100 * done / total) if total else 0
    level_idx = next((i for i, st in enumerate(data["stages"])
                      if any(not it["done"] for it in st["items"])), None)
    level = STAGES[level_idx] if level_idx is not None else "Master (complete)"
    nxt = next((it for it in items if it["kind"] == "C" and not it["done"]), None)
    here = None
    if level_idx is not None:
        here = next(it for it in data["stages"][level_idx]["items"] if not it["done"])
    return {"total": total, "done": done, "pct": pct, "level_idx": level_idx,
            "level": level, "next": nxt, "here": here}


def validate(data, sm):
    warns = []
    led = data["ledger"]
    for key, val in (("items_total", sm["total"]), ("items_done", sm["done"]), ("percent", sm["pct"])):
        if key in led and led[key].strip() != str(val):
            warns.append(f"ledger {key} is {led[key]} but checkboxes give {val}")
    if "level" in led and led["level"].strip().lower() != sm["level"].split(" ")[0].lower():
        warns.append("ledger level is {} but checkboxes give {}".format(led["level"], sm["level"]))
    for ln in data["unparsed"]:
        warns.append(f"checkbox line could not be parsed and is NOT in the image: {ln[:70]}")
    ids = [it["id"] for st in data["stages"] for it in st["items"]]
    for d in sorted({x for x in ids if ids.count(x) > 1}):
        warns.append(f"duplicate item ID {d}")
    if data["coverage"] is None:
        warns.append("no '## Coverage map' section (each line: '- <area> -> <item IDs>')")
    else:
        if not data["cov_sources"]:
            warns.append("coverage map has no 'Sources:' line with URLs (syllabus, textbook contents, community roadmap)")
        for area, refs in data["coverage"]:
            if not refs:
                warns.append(f"coverage area '{area}' maps to no item")
            for r in refs:
                if r not in ids:
                    warns.append(f"coverage area '{area}' points at missing item {r}")
    for i, st in enumerate(data["stages"]):
        if not st["items"]:
            warns.append("stage {:d} ({}) has no items".format(int(i + 1), st["name"]))
            continue
        if not any(it["kind"] == "T" for it in st["items"]) or not any(it["kind"] == "P" for it in st["items"]):
            warns.append("stage {:d} ({}) needs both theory and practice items".format(int(i + 1), st["name"]))
        if sum(it["kind"] == "C" for it in st["items"]) != 1:
            warns.append("stage {:d} ({}) must have exactly one checkpoint".format(int(i + 1), st["name"]))
        for it in st["items"]:
            if not it["has_label"]:
                warns.append("{} has no short label (start the item with '<label of {:d} chars or fewer>: ')".format(it["id"], int(LABEL_MAX)))
        for bad in st["bad_resources"]:
            warns.append(f"stage {int(i + 1):d} resource line has no (URL): {bad[:60]}")
        if not st["resources"]:
            warns.append("stage {:d} ({}) has no resources (3-6 lines: '- <name> (<url>) -> <IDs> -- Weakness: ...')".format(int(i + 1), st["name"]))
        elif len(st["resources"]) > 6:
            warns.append("stage {:d} ({}) has {:d} resources; keep it to 6".format(int(i + 1), st["name"], len(st["resources"])))
        served = set()
        for r in st["resources"]:
            for x in r["ids"]:
                if x not in ids:
                    warns.append("resource '{}' points at missing item {}".format(r["name"], x))
                served.add(x)
            if not r["ids"]:
                warns.append("resource '{}' serves no item (add '-> <IDs>')".format(r["name"]))
        for it in st["items"]:
            if it["kind"] in "TP" and it["id"] not in served:
                warns.append("{} is served by no resource".format(it["id"]))
    return warns


# ---------- font + text measuring (shared by both backends) ----------

class Fonts:
    """Loads the bundled handwriting font for Pillow; falls back gracefully."""

    def __init__(self):
        self.cache = {}
        self.pil = None
        self.source = None
        try:
            from PIL import ImageFont
            self.pil = ImageFont
        except ImportError:
            return
        if os.path.exists(FONT_FILE):
            try:
                ImageFont.truetype(FONT_FILE, 20)
                self.source = FONT_FILE
            except OSError:
                try:  # FreeType without WOFF2 support: convert in memory
                    from fontTools.ttLib import TTFont
                    f = TTFont(FONT_FILE)
                    f.flavor = None
                    buf = io.BytesIO()
                    f.save(buf)
                    self.source = buf.getvalue()
                except (ImportError, OSError, ValueError):
                    self.source = None

    def get(self, px):
        px = round(px)
        if px not in self.cache:
            font = None
            if self.source is not None:
                src = io.BytesIO(self.source) if isinstance(self.source, bytes) else self.source
                font = self.pil.truetype(src, px)
            else:
                for n in ("DejaVuSans.ttf", "Arial.ttf", "arial.ttf"):
                    try:
                        font = self.pil.truetype(n, px)
                        break
                    except OSError:
                        continue
                font = font or self.pil.load_default(px)
            self.cache[px] = font
        return self.cache[px]

    def width(self, s, size):
        if self.pil is None:
            return len(s) * size * 0.5
        return self.get(size * 4).getlength(s) / 4.0


FONTS = Fonts()


TRUNCATED = set()   # any text the image had to cut; reported as warnings
DRAWN = set()       # item IDs actually drawn


def wrap(s, size, max_w, max_lines=None):
    """Word-wrap. With max_lines=None nothing is ever cut."""
    lines, cur = [], ""
    for w in s.split():
        trial = (cur + " " + w).strip()
        if FONTS.width(trial, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        TRUNCATED.add(s)
        lines = lines[:max_lines]
        while lines[-1] and FONTS.width(lines[-1] + "...", size) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "..."
    return lines or [""]


def fit(s, size, min_size, max_w):
    """Shrink, then truncate, so s fits in max_w. Returns (text, size)."""
    while size > min_size and FONTS.width(s, size) > max_w:
        size -= 1
    if FONTS.width(s, size) > max_w:
        TRUNCATED.add(s)
        while s and FONTS.width(s + "...", size) > max_w:
            s = s[:-1]
        s = s.rstrip() + "..."
    return s, size


# ---------- canvases (same primitives, two backends) ----------

SVG_FONT = "Virgil, 'Bradley Hand', 'Segoe Print', 'Comic Sans MS', cursive"


class SvgCanvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.el = [f'<rect width="{int(w):d}" height="{int(h):d}" fill="{bg}"/>']

    def polyline(self, pts, color, width):
        p = " ".join("{:.1f},{:.1f}".format(*xy) for xy in pts)
        self.el.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{width}" '
                       'stroke-linecap="round" stroke-linejoin="round"/>')

    def polygon(self, pts, fill):
        p = " ".join("{:.1f},{:.1f}".format(*xy) for xy in pts)
        self.el.append(f'<polygon points="{p}" fill="{fill}"/>')

    def text(self, x, y, s, size, fill, anchor="middle"):
        self.el.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{SVG_FONT}" font-size="{size}" fill="{fill}" '
                       f'text-anchor="{anchor}">{escape(s)}</text>')

    def save(self, path, title):
        style = ""
        if os.path.exists(FONT_FILE):
            with open(FONT_FILE, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            style = (f"<style>@font-face{{font-family:'Virgil';src:url(data:font/woff2;base64,{b64}) "
                     "format('woff2');}</style>\n")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {int(self.w):d} {int(self.h):d}" width="{int(self.w):d}" height="{int(self.h):d}">\n')
            f.write(f"<title>{escape(title)}</title>\n{style}")
            f.write("\n".join(self.el))
            f.write("\n</svg>\n")


class PilCanvas:
    S = 2  # supersample factor

    def __init__(self, w, h, bg):
        from PIL import Image, ImageDraw
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w * self.S, h * self.S), bg)
        self.d = ImageDraw.Draw(self.img)

    def _p(self, pts):
        return [(x * self.S, y * self.S) for x, y in pts]

    def polyline(self, pts, color, width):
        w = max(1, round(width * self.S))
        self.d.line(self._p(pts), fill=color, width=w, joint="curve")
        r = width * self.S / 2.0
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse([x * self.S - r, y * self.S - r, x * self.S + r, y * self.S + r], fill=color)

    def polygon(self, pts, fill):
        self.d.polygon(self._p(pts), fill=fill)

    def text(self, x, y, s, size, fill, anchor="middle"):
        a = {"start": "ls", "middle": "ms", "end": "rs"}[anchor]
        self.d.text((x * self.S, y * self.S), s, font=FONTS.get(size * self.S), fill=fill, anchor=a)

    def save(self, path, title):
        from PIL import Image
        self.img.resize((self.w, self.h), Image.LANCZOS).save(path)


# ---------- sketchy drawing helpers ----------

BG = "#121212"
INK = "#ececec"
DIM = "#a3a3a3"
ACCENT = "#a8a5ff"     # current position
DONE_FILL = "#1f3d2c"  # done items (also marked with a drawn check)
CHECK = "#8be0ae"


def rng(seed):
    return random.Random(zlib.crc32(str(seed).encode("utf-8")))


def rounded_rect_pts(x, y, w, h, r):
    import math
    pts = []
    corners = [(x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)]
    for cx, cy, a0 in corners:
        for k in range(5):
            a = math.radians(a0 + 90 * k / 4.0)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def subdivide(pts, closed, step=70.0):
    import math
    out = []
    seq = pts + [pts[0]] if closed else pts
    for a, b in itertools.pairwise(seq):
        n = max(1, int(math.dist(a, b) / step))
        for k in range(n):
            out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    if not closed:
        out.append(pts[-1])
    return out


def sketch(c, pts, seed, color, width=2.0, closed=False, amp=1.4, passes=2):
    """Draw a shape the way a hand would: twice, each time slightly off."""
    base = subdivide(pts, closed)
    for p in range(passes):
        r = rng(f"{seed}/{int(p):d}")
        j = [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in base]
        if closed:
            j.append(j[0])
        c.polyline(j, color, width)


def box(c, x, y, w, h, seed, stroke=INK, fill=None, width=2.0, r=12):
    pts = rounded_rect_pts(x, y, w, h, r)
    if fill:
        c.polygon(pts, fill)
    sketch(c, pts, seed, stroke, width, closed=True)


def diamond(c, cx, cy, w, h, seed, stroke=INK, fill=None, width=2.0):
    pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
    if fill:
        c.polygon(pts, fill)
    sketch(c, pts, seed, stroke, width, closed=True)


def arrow(c, pts, seed, color=INK, head=True):
    import math
    sketch(c, pts, seed, color, 2.0, amp=1.0)
    if head:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        for da in (0.42, -0.42):
            bx = x1 - 17 * math.cos(ang + da)
            by = y1 - 17 * math.sin(ang + da)
            sketch(c, [(x1, y1), (bx, by)], f"{seed}/h{da}", color, 2.0, amp=0.6)


def check(c, x, y, color=CHECK):
    c.polyline([(x - 7, y), (x - 2, y + 6), (x + 8, y - 7)], color, 3.0)


# ---------- layout ----------

W = 1900
CX = W // 2
NODE_W, NODE_H = 420, 96
ITEM_W, ITEM_H, ITEM_GAP = 420, 56, 20
PITCH = ITEM_H + ITEM_GAP
LEFT_X = 170                      # left column boxes: LEFT_X .. LEFT_X + ITEM_W
RIGHT_X = W - 170 - ITEM_W        # right column boxes
BUS_L = CX - NODE_W / 2 - 70
BUS_R = CX + NODE_W / 2 + 70
DIA_W, DIA_H = 250, 112


SIDE_W = (W - 170) - (CX + DIA_W / 2.0 + 24)   # width of the text beside a diamond


def plan(data, sm):
    """Compute y positions for everything; returns (layout, total height).
    Every text block is wrapped in full here, so heights grow to fit."""
    bar_w = W - 160
    nm = ("Next milestone: {} -- {}".format(sm["next"]["id"], sm["next"]["text"])) if sm["next"] \
        else "Next milestone: none -- every checkpoint passed"
    meta = "  -  ".join(x for x in (data["estimate"],
                                    "Category: " + data["category"] if data["category"] else "",
                                    "Generated: " + data["generated"] if data["generated"] else "") if x)
    nm_lines = wrap(nm, 20, bar_w)
    meta_lines = wrap(meta, 16, bar_w) if meta else []
    meta_y = 146 + 28 * len(nm_lines) + 10
    y = meta_y + 22 * len(meta_lines) + 30
    lay = {"root_y": y, "stages": [], "nm_lines": nm_lines, "meta_lines": meta_lines, "meta_y": meta_y}
    y += 84 + 70
    for st in data["stages"]:
        th = [it for it in st["items"] if it["kind"] == "T"]
        pr = [it for it in st["items"] if it["kind"] == "P"]
        n = max(len(th), len(pr), 1)
        group_h = max(n * PITCH - ITEM_GAP, NODE_H)
        top = y + 30                       # room for the column captions
        yc = top + group_h / 2.0
        cp = next((it for it in st["items"] if it["kind"] == "C"), None)
        cp_lines = wrap("Checkpoint: " + cp["text"], 17, SIDE_W) if cp else []
        exit_lines = wrap("Exit: " + st["exit"], 17, SIDE_W) if st["exit"] else []
        # resources: each becomes a small block of lines; split across the two side columns
        blocks = []
        for r in st["resources"]:
            b = wrap("{}  -  {}".format(r["name"], r["url"]), 16, SIDE_W)
            tail = ("for " + ", ".join(r["ids"]) if r["ids"] else "") + ("  -  " + r["note"] if r["note"] else "")
            if tail:
                b += wrap(tail, 15, SIDE_W)
            blocks.append(b)
        half = (len(blocks) + 1) // 2
        left_res, right_res = blocks[:half], blocks[half:]
        n_left = len(exit_lines) + (2 + sum(len(b) + 1 for b in left_res) if left_res else 0)
        n_right = len(cp_lines) + (2 + sum(len(b) + 1 for b in right_res) if right_res else 0)
        row_h = max(DIA_H, 23 * max(n_left, n_right) + 8)
        dia_c = top + group_h + 55 + row_h / 2.0
        lay["stages"].append({"top": top, "yc": yc, "th": th, "pr": pr, "bottom": top + group_h,
                              "dia_c": dia_c, "cp_lines": cp_lines, "exit_lines": exit_lines,
                              "left_res": left_res, "right_res": right_res, "row_h": row_h})
        y = dia_c + row_h / 2.0 + 70
    lay["final_y"] = y
    return lay, int(y + 80 + 90)


def draw_item(c, it, x, y, here):
    is_here = here is not None and it["id"] == here["id"]
    box(c, x, y, ITEM_W, ITEM_H, it["id"], ACCENT if is_here else INK,
        DONE_FILL if it["done"] else None, 3.0 if is_here else 2.0)
    DRAWN.add(it["id"])
    full = "{}  {}".format(it["id"], it["label"])
    max_w, size = ITEM_W - 84, 22
    while size > 16 and FONTS.width(full, size) > max_w:
        size -= 1
    col = ACCENT if is_here else INK
    tx = x + ITEM_W / 2.0 + (10 if it["done"] else 0)
    if FONTS.width(full, size) <= max_w:
        c.text(tx, y + ITEM_H / 2.0 + size * 0.34, full, size, col)
    else:                                   # long label: two lines, nothing cut
        lines = wrap(full, 15, max_w, 2)
        for k, ln in enumerate(lines):
            c.text(tx, y + ITEM_H / 2.0 + 5 + (k - (len(lines) - 1) / 2.0) * 19, ln, 15, col)
    if it["done"]:
        check(c, x + 28, y + ITEM_H / 2.0)
    if is_here:
        if x < CX:
            c.text(x - 12, y + ITEM_H / 2.0 + 6, "YOU ARE HERE >", 15, ACCENT, "end")
        else:
            c.text(x + ITEM_W + 12, y + ITEM_H / 2.0 + 6, "< YOU ARE HERE", 15, ACCENT, "start")


def render(c, data, sm, lay, H):
    here = sm["here"]

    # ---- status header ----
    c.text(80, 62, "{:d}% complete  -  Level: {}  -  {:d} of {:d} items done".format(int(sm["pct"]), sm["level"], int(sm["done"]), int(sm["total"])), 30, INK, "start")
    bar_w = W - 160
    if sm["pct"] > 0:
        c.polygon(rounded_rect_pts(80, 84, max(bar_w * sm["pct"] / 100.0, 16), 24, 8), CHECK)
    box(c, 80, 84, bar_w, 24, "bar", INK, None, 2.0, 8)
    for j, ln in enumerate(lay["nm_lines"]):
        c.text(80, 146 + 28 * j, ln, 20, INK, "start")
    for j, ln in enumerate(lay["meta_lines"]):
        c.text(80, lay["meta_y"] + 22 * j, ln, 16, DIM, "start")

    # ---- root ----
    title, tsize = fit("How to master {}?".format(data["topic"]), 30, 20, 860)
    rw = max(520, FONTS.width(title, tsize) + 90)
    ry = lay["root_y"]
    box(c, CX - rw / 2.0, ry, rw, 84, "root", INK, None, 2.4)
    c.text(CX, ry + 42 + tsize * 0.34, title, tsize, INK)
    prev_bottom = ry + 84

    # ---- stages ----
    for i, st in enumerate(data["stages"]):
        L = lay["stages"][i]
        yc = L["yc"]
        items = st["items"]
        n_done = sum(it["done"] for it in items)
        cur = (i == sm["level_idx"])
        all_done = bool(items) and n_done == len(items)
        stroke = ACCENT if cur else INK

        arrow(c, [(CX, prev_bottom + 2), (CX, yc - NODE_H / 2.0 - 4)], f"spine{int(i):d}")
        box(c, CX - NODE_W / 2.0, yc - NODE_H / 2.0, NODE_W, NODE_H, f"stage{int(i):d}", stroke,
            DONE_FILL if all_done else None, 3.0 if cur else 2.4)
        c.text(CX, yc - 4, "{:d}. {}".format(int(i + 1), st["name"]), 30, stroke)
        sub = f"{int(n_done):d}/{len(items):d} done"
        if st["name"] in data["hours"]:
            sub += "  -  " + data["hours"][st["name"]]
        if cur:
            sub = "current level  -  " + sub
        c.text(CX, yc + 28, sub, 16, ACCENT if cur else DIM)
        if all_done:
            check(c, CX - NODE_W / 2.0 + 30, yc)

        # branches: theory left, practice right
        for side, group, bus, col_x, cap in (("L", L["th"], BUS_L, LEFT_X, "THEORY"),
                                             ("R", L["pr"], BUS_R, RIGHT_X, "PRACTICE")):
            if not group:
                continue
            start = yc - (len(group) * PITCH - ITEM_GAP) / 2.0
            ys = [start + k * PITCH + ITEM_H / 2.0 for k in range(len(group))]
            node_edge = CX - NODE_W / 2.0 if side == "L" else CX + NODE_W / 2.0
            tip = col_x + ITEM_W + 6 if side == "L" else col_x - 6
            sketch(c, [(node_edge, yc), (bus, yc)], f"trunk{side}{int(i):d}", INK, 2.0, amp=1.0)
            sketch(c, [(bus, min(ys + [yc])), (bus, max(ys + [yc]))], f"bus{side}{int(i):d}", INK, 2.0, amp=1.0)
            for it, by in zip(group, ys):
                arrow(c, [(bus, by), (tip, by)], "stub" + it["id"])
                draw_item(c, it, col_x, by - ITEM_H / 2.0, here)
            c.text(col_x + ITEM_W / 2.0, start - 12, cap, 16, DIM)

        # checkpoint gate on the spine
        dc = L["dia_c"]
        cp = next((it for it in items if it["kind"] == "C"), None)
        sketch(c, [(CX, yc + NODE_H / 2.0 + 2), (CX, dc - DIA_H / 2.0 - 4)], f"down{int(i):d}", INK, 2.0, amp=1.0)
        if cp:
            cp_here = here is not None and cp["id"] == here["id"]
            ds = ACCENT if cp_here else INK
            diamond(c, CX, dc, DIA_W, DIA_H, cp["id"], ds, DONE_FILL if cp["done"] else None,
                    3.0 if cp_here else 2.2)
            c.text(CX, dc + 4, cp["id"], 28, ds)
            c.text(CX, dc + 26, "YOU ARE HERE" if cp_here else ("passed" if cp["done"] else "checkpoint"),
                   14, ACCENT if cp_here else DIM)
            if cp["done"]:
                check(c, CX - 52, dc - 4)
            DRAWN.add(cp["id"])
        row_top = dc - L["row_h"] / 2.0 + 18
        for x, anchor, head_lines, res in ((CX - DIA_W / 2.0 - 24, "end", L["exit_lines"], L["left_res"]),
                                           (CX + DIA_W / 2.0 + 24, "start", L["cp_lines"], L["right_res"])):
            ty = row_top
            for ln in head_lines:
                c.text(x, ty, ln, 17, DIM, anchor)
                ty += 23
            if res:
                rx = LEFT_X if anchor == "end" else x     # resource lists always read left-to-right
                ty += 23
                c.text(rx, ty, "RESOURCES (name - link - items it serves - weakness)" if anchor == "end"
                       else "RESOURCES, continued", 14, INK, "start")
                ty += 23
                for b in res:
                    for k, ln in enumerate(b):
                        c.text(rx, ty, ln, 16 if k == 0 else 15, INK if k == 0 else DIM, "start")
                        ty += 23
                    ty += 10
        prev_bottom = max(dc + DIA_H / 2.0, dc + L["row_h"] / 2.0 - 30) if cp else dc - DIA_H / 2.0 - 4
        if cp and prev_bottom > dc + DIA_H / 2.0 + 4:   # spine continues below a tall resource row
            sketch(c, [(CX, dc + DIA_H / 2.0 + 2), (CX, prev_bottom)], f"tail{int(i):d}", INK, 2.0, amp=1.0)

    # ---- finish ----
    fy = lay["final_y"]
    complete = sm["here"] is None
    arrow(c, [(CX, prev_bottom + 2), (CX, fy - 4)], "spineF")
    box(c, CX - 170, fy, 340, 80, "final", ACCENT if complete else INK, DONE_FILL if complete else None, 2.4)
    c.text(CX, fy + 50, "Mastery" + (" -- complete" if complete else ""), 30, INK)

    # ---- legend ----
    ly = H - 52
    box(c, 80, ly - 16, 54, 32, "lg1", INK, None, 1.8, 8)
    c.text(146, ly + 6, "to do", 17, DIM, "start")
    box(c, 230, ly - 16, 54, 32, "lg2", INK, DONE_FILL, 1.8, 8)
    check(c, 257, ly)
    c.text(296, ly + 6, "done (filled + check)", 17, DIM, "start")
    box(c, 520, ly - 16, 54, 32, "lg3", ACCENT, None, 2.6, 8)
    c.text(586, ly + 6, "you are here (next item)", 17, DIM, "start")
    diamond(c, 860, ly, 60, 34, "lg4", INK, None, 1.8)
    c.text(902, ly + 6, "checkpoint gate between stages", 17, DIM, "start")
    c.text(W - 80, ly + 6, "left = theory (T)   right = practice (P)", 17, DIM, "end")


def main():
    ap = argparse.ArgumentParser(description="Render a roadmap .md as a hand-drawn flowchart.")
    ap.add_argument("roadmap")
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--format", choices=["both", "svg", "png"], default="both")
    a = ap.parse_args()

    data = parse(a.roadmap)
    sm = summarize(data)
    if sm["total"] == 0:
        sys.exit(f"ERROR: no checkbox items found in {a.roadmap}")
    warns = validate(data, sm)
    if not os.path.exists(FONT_FILE):
        print("NOTE: assets/Virgil.woff2 not found; using a fallback font.")

    out_dir = a.out_dir or os.path.dirname(os.path.abspath(a.roadmap))
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.join(out_dir, os.path.splitext(os.path.basename(a.roadmap))[0])
    title = "{} roadmap: {:d}% complete, level {}".format(data["topic"], int(sm["pct"]), sm["level"])
    lay, H = plan(data, sm)

    if a.format in ("both", "svg"):
        c = SvgCanvas(W, H, BG)
        render(c, data, sm, lay, H)
        c.save(stem + ".svg", title)
        print("wrote " + stem + ".svg")
    if a.format in ("both", "png"):
        if FONTS.pil is None:
            print("NOTE: Pillow not installed; PNG skipped (pip install pillow). SVG is complete.")
        else:
            c = PilCanvas(W, H, BG)
            render(c, data, sm, lay, H)
            c.save(stem + ".png", title)
            print("wrote " + stem + ".png")
    for t in sorted(TRUNCATED):
        warns.append(f"text was cut in the image: {t[:70]}")
    all_ids = [it["id"] for st in data["stages"] for it in st["items"]]
    missing = [i for i in all_ids if i not in DRAWN]
    if missing:
        warns.append("items in the file but not drawn: {}".format(", ".join(missing)))
    for w in warns:
        print("WARNING: " + w)
    print("drawn: {:d} of {:d} items in the file{}".format(int(len(all_ids) - len(missing)), len(all_ids), " ({:d} [dropped] lines skipped on purpose)".format(int(data["dropped"])) if data["dropped"] else ""))
    print("computed: {:d}/{:d} items, {:d}%, level {}".format(int(sm["done"]), int(sm["total"]), int(sm["pct"]), sm["level"]))
    print("RESULT: {}".format("OK - every item, checkpoint and resource in the file is drawn and the file passes its checks"
                          if not warns else f"{len(warns):d} WARNING(s) - fix the .md and re-render"))


if __name__ == "__main__":
    main()
