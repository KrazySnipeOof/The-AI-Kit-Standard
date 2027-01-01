"""Method-sheet renderer: hand-drawn notebook pages, N problems per page.

Code is never drawn in the handwriting font. Full solutions are validated with
ast.parse, formatted with black (PEP 8 spacing), and rendered in a monospace font
with syntax highlighting and line numbers. Inline code uses <c>...</c>; whole
code lines in step/formula text start with "> ".
"""
import ast
import math
import os
import random
import re
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
_fc = {}
def F(sz, head=False):
    k = ("h" if head else "n", sz)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FD, "Kalam-Bold.ttf" if head else "PatrickHand-Regular.ttf"), sz)
    return _fc[k]
def M(sz):
    k = ("m", sz)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FD, "FiraMono-Regular.ttf"), sz)
    return _fc[k]

# ---------------- palette ----------------
BG = (11, 17, 29); GRID = (21, 32, 49); GRIDB = (30, 46, 70); PANEL = (15, 23, 38)
INK = (242, 234, 212); CODE = (210, 226, 248); BLUE = (125, 192, 255); BLUED = (96, 146, 196)
YEL = (255, 212, 60); RED = (242, 78, 72); GRN = (118, 222, 142); ORG = (255, 164, 72)
MUT = (128, 140, 160); LINE = (92, 108, 132); DARK = (16, 18, 28)
KW = (255, 128, 176); FUNC = (125, 192, 255); BUILTIN = (120, 214, 228); STR = (152, 222, 142)
NUM = (255, 184, 108); PUNCT = (178, 190, 212); STEPC = (255, 200, 96)

W = 2400; X0 = 60; IW = W - 2 * X0; HMAX = 9000
R = random.Random(1)

class _Null:
    def __getattr__(self, n):
        return lambda *a, **k: None
D = _Null()
TRACK = [0.0]
def _t(*xs):
    for v in xs:
        TRACK[0] = max(TRACK[0], v)

def blend(c, t=0.3):
    return tuple(int(BG[i] * (1 - t) + c[i] * t) for i in range(3))

# ---------------- sketch primitives ----------------
def sline(p1, p2, col, w=3, amp=1.4):
    x1, y1 = p1; x2, y2 = p2; _t(x1, x2)
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 1: return
    n = max(2, int(L / 38)); nx, ny = -(y2 - y1) / L, (x2 - x1) / L
    pts = []
    for i in range(n + 1):
        t = i / n; o = 0 if i in (0, n) else R.uniform(-amp, amp)
        pts.append((x1 + (x2 - x1) * t + nx * o, y1 + (y2 - y1) * t + ny * o))
    D.line(pts, fill=col, width=w, joint="curve")

def srect(x1, y1, x2, y2, col, w=3, fill=None):
    _t(x2)
    if fill: D.rectangle([x1, y1, x2, y2], fill=fill)
    o = lambda: R.uniform(1.5, 5)
    sline((x1 - o(), y1), (x2 + o(), y1), col, w); sline((x2, y1 - o()), (x2, y2 + o()), col, w)
    sline((x2 + o(), y2), (x1 - o(), y2), col, w); sline((x1, y2 + o()), (x1, y1 - o()), col, w)

def scircle(cx, cy, r, col, w=3, fill=None):
    _t(cx + r)
    if fill: D.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    a0 = R.uniform(0, 6.28); pts = []
    for i in range(41):
        a = a0 + 2 * math.pi * i / 38; rr = r * (1 + R.uniform(-0.025, 0.025))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    D.line(pts, fill=col, width=w, joint="curve")

def arrow(p1, p2, col, w=3, head=13):
    sline(p1, p2, col, w)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for s in (-1, 1):
        a = ang + math.pi + s * 0.45
        D.line([p2, (p2[0] + head * math.cos(a), p2[1] + head * math.sin(a))], fill=col, width=w)

def ctext(cx, cy, s, sz, col, head=False, mono=False):
    f = M(sz) if mono else F(sz, head); bb = f.getbbox(s); _t(cx + (bb[2] - bb[0]) / 2)
    D.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), s, font=f, fill=col)

def ltext(x, y, s, sz, col, head=False):
    f = F(sz, head); _t(x + f.getlength(s)); D.text((x, y), s, font=f, fill=col)

# ---------------- code formatting + highlighting ----------------
try:
    from pygments.lexers import get_lexer_by_name
    from pygments.token import Token
except ImportError:  # plain mono fallback
    get_lexer_by_name = None

def tok_color(tt):
    if tt in Token.Comment: return MUT
    if tt in Token.Keyword or tt in Token.Operator.Word: return KW
    if tt in Token.Name.Function or tt in Token.Name.Class: return FUNC
    if tt in Token.Name.Builtin: return BUILTIN
    if tt in Token.Literal.String: return STR
    if tt in Token.Literal.Number: return NUM
    if tt in Token.Punctuation or tt in Token.Operator: return PUNCT
    return CODE

def lex(text, lang="python"):
    if not get_lexer_by_name:
        return [(c, CODE) for c in text]
    lx = get_lexer_by_name(lang, ensurenl=False, stripnl=False)
    out = []
    for tt, val in lx.get_tokens(text):
        col = tok_color(tt)
        if tt in Token.Comment and val.lower().startswith(("# step", "// step")):
            col = STEPC
        out += [(ch, col) for ch in val]
    return out

def format_code(src, lang="python", line_length=79):
    """Validate + PEP 8-format a full solution. Raises SyntaxError on invalid Python."""
    src = textwrap.dedent(src).strip("\n") + "\n"
    if lang == "python":
        ast.parse(src)
        try:
            import black
            src = black.format_str(src, mode=black.Mode(line_length=line_length))
        except ImportError:
            print("WARNING: black not installed; code validated but not reformatted", file=sys.stderr)
    return src.rstrip("\n").split("\n")

# ---------------- rich text (handwritten + inline/line code) ----------------
TAG = re.compile(r'<(hl|r|g|m|b|c)>(.*?)</\1>')
COL = {'r': RED, 'g': GRN, 'm': MUT, 'b': BLUE}

def parse(s):
    out, pos = [], 0
    for m in TAG.finditer(s):
        if m.start() > pos: out.append((s[pos:m.start()], 'ink'))
        out.append((m.group(2), m.group(1))); pos = m.end()
    if pos < len(s): out.append((s[pos:], 'ink'))
    return out

def styled(line, code):
    """-> list of (ch, color, hl, mono)"""
    out = []
    for text, sty in parse(line):
        if sty == 'hl':
            out += [(ch, DARK, True, code) for ch in text]
        elif sty == 'c':
            out += [(ch, col, False, True) for ch, col in lex(text)]
        elif sty in COL:
            out += [(ch, COL[sty], False, code) for ch in text]
        elif code:
            out += [(ch, col, False, True) for ch, col in lex(text)]
        else:
            out += [(ch, INK, False, False) for ch in text]
    return out

def layout(lines, width, size):
    """Lines starting with '> ' are code lines (monospace, PEP 8 spacing kept)."""
    hf, mf = F(size), M(size - 7)
    mcw = mf.getlength("M")
    cwid = lambda c: mcw if c[3] else hf.getlength(c[0])
    blocks, total = [], 0
    for line in lines:
        code = line.startswith("> ")
        if code: line = line[2:]
        st = line.lstrip(" "); nind = len(line) - len(st)
        ind = nind * (mcw if code else size * 0.32)
        words, cur = [], []
        for c in styled(st, code):
            if c[0] != " " and cur and cur[-1][0] == " ":
                words.append(cur); cur = []
            cur.append(c)
        if cur: words.append(cur)
        rows, row, x = [], [], ind
        for wd in words:
            ww = sum(cwid(c) for c in wd if c[0] != " ") if wd[0][0] != " " else 0
            if row and x + ww > width:
                rows.append(row); row = []; x = ind + (4 * mcw if code else 26)
            row.append((x, wd)); x += sum(cwid(c) for c in wd)
        if row: rows.append(row)
        lh = int(size * 1.38)
        blocks.append((rows, lh, hf, mf, mcw))
        total += lh * len(rows) + 4
    return blocks, total

def draw_blocks(blocks, x, y):
    for rows, lh, hf, mf, mcw in blocks:
        ha = hf.getmetrics()[0]; ma = mf.getmetrics()[0]
        for row in rows:
            for (tx, wd) in row:
                cx = x + tx; i = 0
                while i < len(wd):
                    j = i
                    while j < len(wd) and wd[j][1:] == wd[i][1:]: j += 1
                    run = "".join(c[0] for c in wd[i:j]); _, col, hl, mono = wd[i]
                    f = mf if mono else hf
                    rw = len(run) * mcw if mono else hf.getlength(run)
                    ty = y + (ha - ma if mono else 0)
                    if hl:
                        tw = len(run.rstrip()) * mcw if mono else hf.getlength(run.rstrip())
                        D.rectangle([cx - 4, y + 4, cx + tw + 4, y + lh - 6], fill=YEL)
                    D.text((cx, ty), run, font=f, fill=col); _t(cx + rw)
                    cx += rw; i = j
            y += lh
        y += 4

# ---------------- diagrams (each returns height; width tracked) ----------------
def _ptrs(cxs, by, ptrs):
    for i, labs in ptrs.items():
        if isinstance(labs, tuple): labs = [labs]
        cx = cxs(i); col = labs[0][1]
        arrow((cx, by + 56), (cx, by + 12), col, 3)
        ctext(cx, by + 76, ",".join(l for l, _ in labs), 26, col)

def array_diag(x, y, vals, cell=72, hl=None, ptrs=None, window=None, dim=(), cross=(), label=None, idx=True, fs=34):
    hl = hl or {}; ptrs = ptrs or {}; yy = y
    if label: ltext(x, yy, label, 27, MUT); yy += 38
    if idx:
        for i in range(len(vals)): ctext(x + i * cell + cell / 2, yy + 11, str(i), 23, MUT)
        yy += 30
    for i, v in enumerate(vals):
        x1 = x + i * cell; c = hl.get(i); dm = i in dim or i in cross
        srect(x1 + 3, yy, x1 + cell - 3, yy + cell, c if c else (LINE if dm else INK), 3 if c else 2,
              fill=blend(c, 0.3) if c else None)
        ctext(x1 + cell / 2, yy + cell / 2, str(v), fs, MUT if dm and not c else INK)
        if i in cross: sline((x1 + 12, yy + cell - 12), (x1 + cell - 12, yy + 12), RED, 3)
    if window:
        l, r, c = window
        srect(x + l * cell - 5, yy - 9, x + (r + 1) * cell + 5, yy + cell + 9, c, 4)
    by = yy + cell + (9 if window else 0)
    _ptrs(lambda i: x + i * cell + cell / 2, by, ptrs)
    return by + (96 if ptrs else 6) - y

def ll_diag(x, y, vals, r=28, gap=38, hl=None, ptrs=None, dim=()):
    hl = hl or {}; ptrs = ptrs or {}; cy = y + r + 6; st = 2 * r + gap
    cxs = lambda i: x + r + i * st
    for i, v in enumerate(vals):
        cx = cxs(i); c = hl.get(i)
        scircle(cx, cy, r, c or (LINE if i in dim else INK), 3, fill=blend(c, 0.3) if c else None)
        ctext(cx, cy, str(v), 32, MUT if (i in dim and not c) else INK)
        arrow((cx + r + 4, cy), (cx + st - r - 6, cy), MUT, 2, 10)
    ctext(cxs(len(vals)) + 6, cy, "None", 28, MUT)
    _ptrs(cxs, cy + r, ptrs)
    return 2 * r + 6 + (100 if ptrs else 10)

def tree_diag(x, y, w, levels, hl=None, dim=(), notes=None, r=31, dy=100):
    hl = hl or {}; notes = notes or {}; pos = {}
    for k, lev in enumerate(levels):
        n = 2 ** k
        for i, v in enumerate(lev):
            if v is None: continue
            pos[(k, i)] = (x + w * (i + 0.5) / n, y + r + 4 + k * dy, v)
    for (k, i), (cx, cy, v) in pos.items():
        if k and (k - 1, i // 2) in pos:
            px, py, _ = pos[(k - 1, i // 2)]
            L = math.hypot(cx - px, cy - py); ux, uy = (cx - px) / L, (cy - py) / L
            sline((px + ux * r, py + uy * r), (cx - ux * r, cy - uy * r), LINE, 3)
    for (k, i), (cx, cy, v) in pos.items():
        c = hl.get(v)
        scircle(cx, cy, r, c or (LINE if v in dim else INK), 3, fill=blend(c, 0.3) if c else None)
        ctext(cx, cy, str(v), 30, MUT if (v in dim and not c) else INK)
        if v in notes: ctext(cx + r + 26, cy - r + 6, notes[v], 28, YEL)
    return 2 * r + 8 + (len(levels) - 1) * dy

def grid_diag(x, y, rows, cell=64, hl=None, dim=(), idx=True, fs=32):
    hl = hl or {}; off = 30 if idx else 0
    if idx:
        for c in range(len(rows[0])): ctext(x + off + c * cell + cell / 2, y + 11, str(c), 22, MUT)
        for r_ in range(len(rows)): ctext(x + 11, y + off + r_ * cell + cell / 2, str(r_), 22, MUT)
    for r_, row in enumerate(rows):
        for c, v in enumerate(row):
            col = hl.get((r_, c)); x1 = x + off + c * cell; y1 = y + off + r_ * cell
            srect(x1 + 2, y1 + 2, x1 + cell - 2, y1 + cell - 2, col or LINE, 3 if col else 2,
                  fill=blend(col, 0.32) if col else None)
            ctext(x1 + cell / 2, y1 + cell / 2, str(v), fs, MUT if ((r_, c) in dim and not col) else INK)
    return off + len(rows) * cell

def seq_diag(x, y, items, label, hl=(), fs=24):
    """Queue / map / result strip. Items are code values -> monospace."""
    ltext(x, y, label, 26, MUT); yy = y + 36; cx = x
    if not items: ctext(x + 50, yy + 26, "(empty)", 26, MUT)
    for i, s in enumerate(items):
        tw = M(fs).getlength(s) + 26; c = YEL if i in hl else None
        srect(cx, yy, cx + tw, yy + 52, c or INK, 2, fill=blend(c, 0.3) if c else None)
        ctext(cx + tw / 2, yy + 26, s, fs, CODE, mono=True); cx += tw + 10
    return 36 + 52

def plane_diag(x, y, pts, sel=(), unit=34):
    ox = x + 3 * unit + 10; oy = y + 5 * unit + 14
    arrow((x, oy), (x + 9.5 * unit, oy), MUT, 2); arrow((ox, y + 7.5 * unit), (ox, y + 4), MUT, 2)
    ctext(ox - 34, oy + 20, "(0, 0)", 22, MUT)
    for i, (px, py) in enumerate(pts):
        cx, cy = ox + px * unit, oy - py * unit; c = GRN if i in sel else RED
        sline((ox, oy), (cx, cy), blend(c, 0.6), 2)
        D.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=c)
        ctext(cx + 52, cy - 18, f"[{int(px):d}, {int(py):d}]", 26, c)
    return int(7.5 * unit) + 10

CANVAS = [None]
def image_diag(x, y, path, width=500):
    """Embed an external PNG (e.g. a schemdraw circuit or matplotlib plot) scaled to width."""
    im = Image.open(path).convert("RGBA")
    h = int(im.height * width / im.width); _t(x + width)
    if CANVAS[0] is not None and not isinstance(D, _Null):
        CANVAS[0].paste(im.resize((width, h)), (int(x), int(y)), im.resize((width, h)))
    return h

def IMG(**k): return lambda x, y: image_diag(x, y, **k)
def A(**k): return lambda x, y: array_diag(x, y, **k)
def LL(**k): return lambda x, y: ll_diag(x, y, **k)
def T(**k): return lambda x, y: tree_diag(x, y, **k)
def G(**k): return lambda x, y: grid_diag(x, y, **k)
def S(**k): return lambda x, y: seq_diag(x, y, **k)
def P(**k): return lambda x, y: plane_diag(x, y, **k)
def V(*parts, gap=18):
    def f(x, y):
        h = 0
        for p in parts: h += p(x, y + h) + gap
        return h - gap
    return f
def H(left, right, dx):
    return lambda x, y: max(left(x, y), right(x + dx, y))

def dry(fn):
    """Measure a diagram without drawing -> (height, width)."""
    global D
    real = D; D = _Null(); TRACK[0] = 0.0
    try:
        h = fn(0, 0)
        return h, TRACK[0]
    finally:
        D = real

# ---------------- boxes + code panel ----------------
def box(x, y, w, h, col, title=None, tcol=None, wid=3, fill=None):
    if fill: D.rectangle([x, y, x + w, y + h], fill=fill)
    if wid: srect(x, y, x + w, y + h, col, wid)
    if title:
        f = F(32, True); tw = f.getlength(title)
        D.rectangle([x + 22, y - 23, x + 22 + tw + 28, y + 21], fill=BG)
        D.text((x + 36, y - 29), title, font=f, fill=tcol or col)

def _norm(t):
    return re.sub(r"\s+", "", t).replace("'", '"')

def _code_part(line, cmt):
    i = line.find("  " + cmt)
    return line if i < 0 else line[:i]

def _fmt_steps(ns):
    ns = sorted(set(ns)); parts = []; i = 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1: j += 1
        parts.append(str(ns[i]) if i == j else f"{int(ns[i]):d}-{int(ns[j]):d}"); i = j + 1
    return ("step " if len(ns) == 1 else "steps ") + ", ".join(parts)

def annotate_code(lines, steps, max_chars, cmt="#"):
    """Attach a '# step N: ...' comment to the code line(s) each step exercises.

    Each step lists refs in st["lines"]: (match, comment) or (match, comment, occurrence).
    match is compared whitespace- and quote-insensitively against the formatted code; an
    exact whole-line match wins over a substring match. Comments go inline (aligned) when
    they fit, otherwise on their own line(s) directly above at the same indent.
    Returns (new_lines, marked_line_indices).
    """
    hits = {}
    for n, st in enumerate(steps, 1):
        refs = st.get("lines") or []
        if not refs:
            raise ValueError("step {:d} ({!r}) has no code reference: add 'lines': [(match, comment)]".format(int(n), st.get("title")))
        for ref in refs:
            match, text = ref[0], ref[1]; occ = ref[2] if len(ref) > 2 else None
            code = [_norm(_code_part(l, cmt)) for l in lines]
            idxs = [i for i, c in enumerate(code) if c == _norm(match)] or \
                   [i for i, c in enumerate(code) if _norm(match) in c]
            if not idxs:
                raise ValueError("step {:d}: {!r} matches no line of the formatted code:\n{}".format(int(n), match, "\n".join(lines)))
            if occ is None and len(idxs) > 1:
                raise ValueError(f"step {int(n):d}: {match!r} matches {len(idxs):d} lines; add an occurrence number")
            i = idxs[(occ or 1) - 1]
            hits.setdefault(i, {}).setdefault(text, []).append(n)
    cm = {i: [f"{cmt} {_fmt_steps(ns)}: {t}" for t, ns in d.items()] for i, d in hits.items()}
    has_cmt = lambda l: ("  " + cmt) in l
    fits = [i for i, c in cm.items() if len(c) == 1 and not has_cmt(lines[i])
            and len(lines[i]) + 2 + len(c[0]) <= max_chars]
    col = max([len(lines[i]) + 2 for i in fits], default=0)
    out, marked = [], set()
    for i, line in enumerate(lines):
        cs = cm.get(i)
        if not cs:
            out.append(line); continue
        if i in fits:
            c = col if col + len(cs[0]) <= max_chars else len(line) + 2
            out.append(line.ljust(max(c, len(line) + 2)) + cs[0]); marked.add(len(out) - 1); continue
        ind = " " * (len(line) - len(line.lstrip(" ")))
        for c in cs:
            out.append(ind + c); marked.add(len(out) - 1)
        out.append(line); marked.add(len(out) - 1)
    return out, marked

def prepare_code(src, lang, inner_w, steps=(), pref=26, min_size=19):
    gutter_chars = 3
    cw = M(pref).getlength("M")
    max_chars = int(inner_w / cw) - gutter_chars - 1
    lines = format_code(src, lang, line_length=max(40, min(88, max_chars)))
    cmt = "#" if lang in ("python", "ruby", "bash", "r") else "//"
    lines, marked = annotate_code(lines, list(steps), max_chars, cmt)
    if lang == "python":
        ast.parse("\n".join(lines) + "\n")  # comments must never break the code
    longest = max(len(l) for l in lines) + gutter_chars + 1
    size = pref
    while size > min_size and longest * M(size).getlength("M") > inner_w:
        size -= 1
    return lines, size, marked

def draw_code(lines, size, lang, x, y, marked=(), width=None):
    f = M(size); cw = f.getlength("M"); lh = int(size * 1.5)
    chars = lex("\n".join(lines), lang)
    gx = x + 3 * cw  # gutter
    if width:
        for n in marked:
            D.rectangle([gx + cw * 0.5, y + n * lh - 3, x + width, y + n * lh + lh - 5], fill=blend(STEPC, 0.09))
    row, col = 0, 0
    for n in range(len(lines)):
        s_ = str(n + 1); D.text((gx - len(s_) * cw - cw * 0.6, y + n * lh + 2), s_, font=M(size - 5), fill=LINE)
    sline((gx + cw * 0.2, y - 4), (gx + cw * 0.2, y + len(lines) * lh), blend(BLUED, 0.5), 1)
    tx0 = gx + cw
    for ch, c in chars:
        if ch == "\n":
            row += 1; col = 0; continue
        if ch != " ":
            D.text((tx0 + col * cw, y + row * lh), ch, font=f, fill=c)
        col += 1
    return len(lines) * lh

# ---------------- one problem block ----------------
def render_problem(spec, x, y, w):
    y0 = y
    lang = spec.get("lang", "python")
    ltext(x, y, spec["title"], 54, BLUE, True)
    tag = spec.get("tag", "")
    if tag: ltext(x + w - F(30).getlength(tag), y + 24, tag, 30, MUT)
    y += 82
    ltext(x, y, spec["crumb"], 30, BLUED); y += 46
    gb, gt = layout(["<b>Goal:</b> " + spec["goal"]], w, 36); draw_blocks(gb, x, y); y += gt + 4
    sline((x, y), (x + w, y), BLUED, 2); y += 58

    # Row A: Given + Formulas (left) | Solution code (right)
    if not spec.get("code"):
        lw = int(w * 0.6); fx = x + lw + 32; fw = w - lw - 32
        gh, _ = dry(spec["given"]["draw"]) if spec["given"].get("draw") else (0, 0)
        gtb, gth = layout(spec["given"]["text"], lw - 60, 33)
        fb, fth = layout(spec["formula"], fw - 60, 32)
        Hrow = max(gh + 20 + gth, fth) + 44 + 24
        box(x, y, lw, Hrow, BLUE, "Given")
        if spec["given"].get("draw"): spec["given"]["draw"](x + 30, y + 44)
        draw_blocks(gtb, x + 30, y + 44 + gh + (20 if gh else 0))
        box(fx, y, fw, Hrow, BLUE, "Formulas / pattern"); draw_blocks(fb, fx + 28, y + 44)
        y += Hrow + 62
        return y - y0 + render_rest(spec, x, y, w)
    lw = int(w * 0.36); cx = x + lw + 32; cw = w - lw - 32
    code_lines, csize, marked = prepare_code(spec["code"], lang, cw - 60, spec["steps"])
    code_h = len(code_lines) * int(csize * 1.5)
    gh, _ = dry(spec["given"]["draw"])
    gtb, gth = layout(spec["given"]["text"], lw - 60, 33)
    given_bh = gh + 20 + gth + 44 + 24
    fb, fth = layout(spec["formula"], lw - 60, 32)
    form_bh = fth + 44 + 24
    code_bh = code_h + 44 + 30
    left_total = given_bh + 58 + form_bh
    Hrow = max(left_total, code_bh)
    form_bh += Hrow - left_total
    box(x, y, lw, given_bh, BLUE, "Given")
    spec["given"]["draw"](x + 30, y + 44); draw_blocks(gtb, x + 30, y + 44 + gh + 20)
    fy = y + given_bh + 58
    box(x, fy, lw, form_bh, BLUE, "Formulas / pattern"); draw_blocks(fb, x + 28, fy + 44)
    box(cx, y, cw, Hrow, BLUE, f"Solution ({lang.capitalize()})", fill=PANEL)
    draw_code(code_lines, csize, lang, cx + 30, y + 46, marked, cw - 50)
    y += Hrow + 62
    return y - y0 + render_rest(spec, x, y, w)


def render_rest(spec, x, y, w):
    y0 = y
    # Row B: step cards, two per row
    cardw = (w - 40) // 2
    steps = spec["steps"]
    for i in range(0, len(steps), 2):
        row = steps[i:i + 2]; meas = []
        for st in row:
            if st.get("draw"):
                dh, dwid = dry(st["draw"]); dw = max(260, int(dwid) + 24)
            else:
                dh, dw = 0, 0
            tb, th = layout(st["text"], cardw - 60 - dw - (36 if dw else 0), 32)
            meas.append((dh, dw, tb, th))
        rowh = max(max(dh, th) for dh, dw, tb, th in meas) + 44 + 26
        for j, (st, (dh, dw, tb, th)) in enumerate(zip(row, meas)):
            bx = x + j * (cardw + 40)
            box(bx, y, cardw, rowh, BLUE, "Step {:d}  -  {}".format(int(i + j + 1), st["title"]))
            if st.get("draw"):
                st["draw"](bx + 30, y + 44)
                sline((bx + 30 + dw + 10, y + 30), (bx + 30 + dw + 10, y + rowh - 20), blend(BLUED, 0.6), 2)
            draw_blocks(tb, bx + 30 + dw + (36 if dw else 0), y + 44)
        y += rowh + 62

    # Row C: answer | watch out
    note = spec.get("note")
    aw = int(w * 0.56) if note else w
    ab, ah = layout([spec["answer"]], aw - 60, 48)
    sb, sh = layout(spec["answer_sub"], aw - 60, 32)
    a_h = ah + sh + 44 + 30
    if note:
        nw = w - aw - 32
        nb, nh = layout([note], nw - 60, 31); n_h = nh + 44 + 26
        hh = max(a_h, n_h)
    else:
        hh = a_h
    srect(x, y, x + aw, y + hh, RED, 4); srect(x + 8, y + 8, x + aw - 8, y + hh - 8, RED, 2)
    box(x, y, aw, hh, RED, "ANSWER", RED, 0)
    draw_blocks(ab, x + 34, y + 44); draw_blocks(sb, x + 34, y + 44 + ah + 6)
    if note:
        box(x + aw + 32, y, nw, hh, ORG, "Watch out", ORG, 2); draw_blocks(nb, x + aw + 62, y + 44)
    y += hh + 30
    return y - y0

# ---------------- pages ----------------
def render_pages(sheets, out_dir, deck="Method Sheets", source=None, per_page=2):
    """sheets: list of (slug, spec). Writes page_XX_<slugs>.png; returns paths."""
    global D, R
    os.makedirs(out_dir, exist_ok=True)
    pages = [sheets[i:i + per_page] for i in range(0, len(sheets), per_page)]
    paths = []
    for pn, group in enumerate(pages, 1):
        R = random.Random(pn * 7919)
        img = Image.new("RGB", (W, HMAX), BG); D = ImageDraw.Draw(img); CANVAS[0] = img
        for gx in range(0, W, 30): D.line([(gx, 0), (gx, HMAX)], fill=GRIDB if gx % 150 == 0 else GRID, width=1)
        for gy in range(0, HMAX, 30): D.line([(0, gy), (W, gy)], fill=GRIDB if gy % 150 == 0 else GRID, width=1)
        y = 34
        hdr = f"{deck}   |   page {int(pn):d} of {len(pages):d}"
        ltext(W - X0 - F(28).getlength(hdr), y, hdr, 28, MUT); y += 60
        for k, (slug, spec) in enumerate(group):
            if k:
                y += 30
                for sx in range(X0, W - X0, 46): sline((sx, y), (sx + 26, y), BLUED, 2)
                y += 70
            y += render_problem(spec, X0, y, IW)
        y += 30
        if source:
            fb, fh = layout(["<m>" + source + "</m>"], IW, 27); draw_blocks(fb, X0, y); y += fh
        y += 40
        name = "page_{:02d}_{}.png".format(int(pn), "__".join(s for s, _ in group))
        p = os.path.join(out_dir, name)
        img.crop((0, 0, W, y)).save(p, optimize=True)
        paths.append(p); print("wrote", p, "height", y)
        D = _Null()
    return paths
