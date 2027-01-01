#!/usr/bin/env python3
"""Render method-sheet pages from a spec file.

Usage:
  python3 build.py SPEC.py OUTPUT_DIR [--per-page 2] [--zip NAME.zip]

SPEC.py must define:
  SHEETS = [(slug, spec_dict), ...]   # reading order
  DECK   = "Deck title for page headers"
  SOURCE = "Source credit line"       # optional
SPEC.py can `from engine import *` (this directory is put on sys.path).
"""
import argparse
import os
import runpy
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("out_dir")
    ap.add_argument("--per-page", type=int, default=2)
    ap.add_argument("--zip", dest="zip_name")
    a = ap.parse_args()
    ns = runpy.run_path(a.spec)
    paths = engine.render_pages(ns["SHEETS"], a.out_dir, deck=ns.get("DECK", "Method Sheets"),
                                source=ns.get("SOURCE"), per_page=a.per_page)
    if a.zip_name:
        zp = os.path.join(a.out_dir, a.zip_name)
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for p in paths: z.write(p, arcname=os.path.basename(p))
        print("zip", zp)

if __name__ == "__main__":
    main()
