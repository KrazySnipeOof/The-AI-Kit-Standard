"""Check an app-network-map spec for gaps, then build the HTML page.

  python build.py spec.json out.html --inv vps=vps.tsv --inv pc=pc.tsv --inv code=code.tsv [--png out.png] [--allow-gaps]

The check fails (exit 1, nothing built) when:
  - the spec is malformed: unknown place/band/layer/state/kind, duplicate ids,
    an edge to a box that does not exist, a box with no details;
  - a machine place is missing a box in any of the transport, network and link bands;
  - an inventory line is neither covered by a box ("covers") nor listed in "left_out";
  - a question from the checklist is unanswered.
Patterns in "covers" and "left_out" are shell globs on "<inventory>/<key>", e.g.
"server/service:myapp-*" or "pc/task:myapp*". A pattern that matches nothing is reported as stale.
"""
import argparse
import fnmatch
import json
import os
import subprocess
import sys
from pathlib import Path

PLACE_KINDS = {'people', 'machine', 'outside'}
BANDS = {'app', 'transport', 'network', 'link', 'between'}
LAYERS = {None, 'client', 'presentation', 'business', 'integration', 'data'}
STATES = {'running', 'ondemand', 'off', 'infra', 'problem', 'store'}
KINDS = {'g', 'r', 'u', 'x'}
# Every map answers these. "none" and "unknown: <why>" are answers; blank is not.
QUESTIONS = [
    'Who uses it, and from which devices?',
    'Every way in: which ports are open to the internet, to the VPN, and to loopback only?',
    'Remote admin: SSH/RDP open where, root or password login allowed, failed logins seen?',
    'Firewall on each machine: on, and what does it allow?',
    'Every outside service it calls, and which are blocked or rate-limited?',
    'Where do keys and tokens live, and which have expired?',
    'Every data store: where, how big, backed up where?',
    'What runs on a schedule (cron, timers, Task Scheduler), and when?',
    'How do you know it is up (health checks, alerts), and who gets told?',
    'How does new code reach each machine (deploy path), and does it work today?',
    'What is in the code but not running, and is that on purpose?',
    'What happens if each machine goes down?',
]
HERE = os.path.dirname(os.path.abspath(__file__))


def load_inv(specs):
    inv = []
    for s in specs:
        name, path = s.split('=', 1)
        for line in Path(path).read_text(encoding='utf-8', errors='ignore').splitlines():
            line = line.rstrip('\n').lstrip('\ufeff')
            if '\t' not in line:
                continue
            k, d = line.split('\t', 1)
            inv.append((name + '/' + k, d))
    return inv


def check(spec, inv):
    errs, warns = [], []
    places = {p['id']: p for p in spec.get('places', [])}
    for p in places.values():
        if p.get('kind') not in PLACE_KINDS:
            errs.append(f"place {p['id']}: kind must be one of {sorted(PLACE_KINDS)}")
    ids = set()
    for n in spec.get('nodes', []):
        nid = n.get('id')
        if nid in ids:
            errs.append(f'duplicate box id {nid}')
        ids.add(nid)
        pl = n.get('place')
        for p in (pl if isinstance(pl, list) else [pl]):
            if p not in places:
                errs.append(f'box {nid}: unknown place {p}')
        if n.get('band') not in BANDS:
            errs.append(f'box {nid}: band must be one of {sorted(BANDS)}')
        if n.get('layer') not in LAYERS:
            errs.append(f'box {nid}: unknown layer {n.get("layer")}')
        if n.get('layer') and n.get('band') != 'app':
            errs.append(f'box {nid}: only app-band boxes take an app layer')
        if n.get('state') not in STATES:
            errs.append(f'box {nid}: state must be one of {sorted(STATES)}')
        if n.get('state') == 'store' and n.get('layer') != 'data':
            errs.append(f'box {nid}: stores go in the data layer')
        if not (n.get('details') or '').strip():
            errs.append(f'box {nid}: no details (say what it is, where it runs, and how that was checked)')
        if isinstance(pl, list) and n.get('band') != 'between':
            errs.append(f'box {nid}: only between-band boxes sit between places')
    for p in places.values():
        if p.get('kind') == 'machine':
            for b in ('transport', 'network', 'link'):
                if not any(n.get('place') == p['id'] and n.get('band') == b for n in spec['nodes']):
                    errs.append(f"machine {p['id']} has no {b}-band box")
    groups = {f"group:{n['place']}:{n.get('layer') or 'other'}" for n in spec['nodes'] if isinstance(n.get('place'), str)}
    for i, e in enumerate(spec.get('edges', [])):
        if e.get('kind') not in KINDS:
            errs.append(f'arrow {i}: kind must be one of {sorted(KINDS)}')
        for end in ('from', 'to'):
            for v in (e.get(end) if isinstance(e.get(end), list) else [e.get(end)]):
                if v not in ids and v not in groups:
                    errs.append(f'arrow {i} ({e.get("label", "")}): {end} {v} is not a box or group')
    touched = set()
    for e in spec.get('edges', []):
        for end in ('from', 'to'):
            for v in (e[end] if isinstance(e[end], list) else [e[end]]):
                if v.startswith('group:'):
                    _, gp, gl = v.split(':')
                    touched |= {n['id'] for n in spec['nodes'] if n.get('place') == gp and (n.get('layer') or 'other') == gl}
                touched.add(v)
    for n in spec['nodes']:
        if n['id'] not in touched and n.get('state') not in ('store', 'off') and n.get('band') == 'app' and not n.get('alone'):
            warns.append(f"box {n['id']} ({n['label']}) has no arrows; add one or set \"alone\": true")
    # coverage
    pats = [(c, 'box ' + n['id']) for n in spec['nodes'] for c in n.get('covers', [])]
    pats += [(l['match'], 'left_out') for l in spec.get('left_out', [])]
    for l in spec.get('left_out', []):
        if not (l.get('why') or '').strip():
            errs.append(f"left_out {l['match']}: give a reason")
    used = set()
    missing = []
    for k, d in inv:
        hit = [p for p, _ in pats if fnmatch.fnmatchcase(k, p)]
        used.update(hit)
        if not hit:
            missing.append(f'{k}\t{d[:110]}')
    if missing:
        errs.append(f'not on the map and not left out on purpose ({len(missing):d}):\n    ' + '\n    '.join(missing))
    for p, who in pats:
        if p not in used and inv:
            warns.append(f'{who}: pattern {p} matches nothing in the inventories (stale?)')
    qs = spec.get('questions', {})
    for q in QUESTIONS:
        if not str(qs.get(q, '')).strip():
            errs.append(f'checklist not answered: {q}')
    return errs, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec'); ap.add_argument('out')
    ap.add_argument('--inv', action='append', default=[], help='name=file.tsv from an inventory script')
    ap.add_argument('--png', help='also save a screenshot (needs Chrome)')
    ap.add_argument('--allow-gaps', action='store_true', help='build even if the check fails (marks the page as incomplete)')
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding='utf-8'))
    errs, warns = check(spec, load_inv(a.inv))
    for w in warns:
        print('warn:', w)
    for e in errs:
        print('GAP:', e)
    if errs and not a.allow_gaps:
        print(f'\n{len(errs)} gap(s); nothing built. Fix the spec or pass --allow-gaps.')
        sys.exit(1)
    if errs:
        spec['subtitle'] = f'INCOMPLETE: {len(errs):d} gap(s) not resolved. ' + spec.get('subtitle', '')
    if not a.inv:
        spec['subtitle'] = 'Not checked against an inventory. ' + spec.get('subtitle', '')
    tpl = Path(HERE, '..', 'template', 'template.html').read_text(encoding='utf-8')
    page = tpl.replace('__TITLE__', spec['title'].replace('<', '&lt;')).replace('__SPEC__', json.dumps(spec, ensure_ascii=False).replace('</', '<\\/'))
    Path(a.out).write_text(page, encoding='utf-8')
    print('built', a.out, '({:d} boxes, {:d} arrows, {:d} inventory lines)'.format(len(spec['nodes']), len(spec['edges']), int(sum(1 for _ in load_inv(a.inv)))))
    if a.png:
        chrome = next((c for c in [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'] if os.path.exists(c)), None)
        if chrome:
            subprocess.run(check=False, args=[chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1900,1400', '--virtual-time-budget=8000',
                            '--screenshot=' + os.path.abspath(a.png), 'file:///' + os.path.abspath(a.out).replace('\\', '/')], capture_output=True)
            print('screenshot', a.png)


if __name__ == '__main__':
    main()
