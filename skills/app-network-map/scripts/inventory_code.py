"""Inventory of an application's code for app-network-map.

Prints TSV lines: <key> TAB <detail>, the same format as the machine inventories.
  python inventory_code.py <repo> > code.tsv

Keys:
  code:entry:<path>      a runnable program (__main__, main(), server, add-on, deploy unit)
  code:deploy:<name>     a service/timer/compose/Procfile/scheduled-task definition
  code:host:<domain>     an outside host the code calls (from URLs in the source)
  code:port:<n>          a port the code binds or serves
  code:store:<name>      a database or data file the code opens
  code:secret:<NAME>     the NAME of a key/token the code reads (never its value)
Only tracked files are read (git ls-files), so build output and data are skipped.
"""
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

SRC = ('.py', '.js', '.mjs', '.ts', '.tsx', '.jsx', '.java', '.go', '.rs', '.rb', '.php', '.cs', '.kt',
       '.sh', '.ps1', '.bat', '.vbs', '.service', '.timer', '.yml', '.yaml', '.toml', '.json', '.env.example', '.html', '.conf', '.ini')
SKIP_HOST = re.compile(r'(^|\.)(localhost|example\.(com|org)|w3\.org|schema\.org|'
                       r'gstatic\.com|cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com|python\.org|'
                       r'mozilla\.org|stackoverflow\.com|wikipedia\.org|youtube\.com|tradingview\.com|twitter\.com|x\.com)$')
URL = re.compile(r'\b(?:https?|wss?)://([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})(?::(\d+))?')
PORT = re.compile(r'(?:port\s*[=:]\s*|--port[ =]|listen\(\s*|bind\(\s*\(?["\'][^"\']*["\'],\s*|:)(\d{4,5})\b', re.IGNORECASE)
STORE = re.compile(r'["\']([\w./-]+\.(?:db|sqlite3?|duckdb|parquet|csv\.gz|jsonl))["\']|sqlite3\.connect\(\s*["\']([^"\']+)', re.IGNORECASE)
SECRET = re.compile(r'(?:os\.environ(?:\.get)?\(|getenv\(|process\.env\.|\$env:|os\.environ\[)\s*["\']?([A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASS(?:WORD)?|API|AUTH)[A-Z0-9_]*)')
ENTRY = re.compile(r'if __name__ == ["\']__main__["\']|^func main\(\)|public static void main|app\.listen\(|uvicorn\.run|\.run\(host=|implements CustomModule|@Layer1', re.MULTILINE)

def main(repo):
    files = subprocess.run(['git', '-C', repo, 'ls-files'], capture_output=True, text=True, check=False).stdout.split('\n')
    out = defaultdict(set)
    for f in files:
        if not f or not f.lower().endswith(SRC) or re.search(r'(^|/)(tests?|fixtures?|spec|__tests__)/|(^|/)test_[^/]*$|_test\.\w+$', f):
            continue  # test files describe fake hosts, ports and stores
        p = os.path.join(repo, f)
        try:
            if os.path.getsize(p) > 2_000_000:
                continue
            s = Path(p).read_text(encoding='utf-8', errors='ignore')
        except OSError:
            continue
        low = f.lower()
        if low.endswith(('.service', '.timer', '.vbs')) or os.path.basename(low) in ('docker-compose.yml', 'compose.yml', 'procfile'):
            out['code:deploy:' + os.path.basename(f)].add(f)
        if low.endswith(('.py', '.js', '.mjs', '.ts', '.java', '.go', '.rs', '.cs', '.kt')) and ENTRY.search(s):
            out['code:entry:' + f].add('runnable')
        for m in URL.finditer(s):
            h = m.group(1).lower().rstrip('.')
            if SKIP_HOST.search(h) or re.fullmatch(r'[\d.]+', h) or re.search(r'(^|\.)(example|evil|attacker|test|invalid)(\.|$)', h):
                continue
            out['code:host:' + h].add(f)
        if low.endswith(('.py', '.js', '.mjs', '.ts', '.go', '.java', '.service', '.yml', '.yaml', '.toml', '.conf', '.ini', '.ps1', '.sh')):
            for m in PORT.finditer(s):
                n = int(m.group(1))
                if 1024 <= n <= 65535 and n not in (2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027, 1000, 10000, 86400, 3600):
                    out[f'code:port:{int(n):d}'].add(f)
        for m in STORE.finditer(s):
            name = os.path.basename(m.group(1) or m.group(2))
            if name and '{' not in name:
                out['code:store:' + name].add(f)
        for m in SECRET.finditer(s):
            out['code:secret:' + m.group(1)].add(f)
    for k in sorted(out):
        v = sorted(out[k])
        print('{}\t{}'.format(k, ', '.join(v[:4]) + (f' +{int(len(v) - 4):d} more' if len(v) > 4 else '')))

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
