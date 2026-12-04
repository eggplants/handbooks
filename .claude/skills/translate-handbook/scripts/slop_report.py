#!/usr/bin/env python3
"""Score the English pages of a handbook with sloptrim's detect.py, one page at a time.

  slop_report.py books/<id> [--lang en] [--page PATH ...] [--detail] [--min-score N]
                 [--detect PATH]

detect.py (https://github.com/seyedehsanhadi/sloptrim, pinned by install_sloptrim.sh and
cloned to refs/sloptrim/) is run as `python3 -I detect.py <page>`. It reads one file,
uses only the standard library, and writes to standard output. This wrapper only runs it
and tabulates the result:

  score  band  page  the flagged patterns with their counts

Sorted by score, highest first. With --detail, each flagged pattern's samples are shown
too. The score is a triage heuristic for where to look, not a verdict: pages under about
120 words give a low-confidence score, and a `clean` page (20 or less) is not rewritten.
It says nothing about who wrote a page.

Run it only when the person who owns the repository has allowed running detect.py.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

DEFAULT_REPO = Path(__file__).resolve().parents[4]


def pages_of(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.md") if "node_modules" not in p.parts and p.name != "SUMMARY.md")


def scan(detect: Path, page: Path) -> dict | None:
    proc = subprocess.run([sys.executable, "-I", str(detect), str(page)], capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        return None
    return json.loads(proc.stdout)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("book_dir", type=Path, help="the handbook, books/<id>")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--page", type=Path, action="append", default=[],
                    help="only this page (path under the book or relative to --lang); repeatable")
    ap.add_argument("--detail", action="store_true", help="show the samples of each flagged pattern")
    ap.add_argument("--min-score", type=int, default=0, help="hide pages scoring below this (default: show all)")
    ap.add_argument("--detect", type=Path, help="path to detect.py (default: <repo>/refs/sloptrim/scripts/detect.py)")
    a = ap.parse_args()

    book = a.book_dir.resolve()
    root = book / a.lang
    repo = book.parent.parent
    detect = (a.detect or repo / "refs" / "sloptrim" / "scripts" / "detect.py").resolve()
    if not detect.exists():
        print(f"{detect} not found; run install_sloptrim.sh first", file=sys.stderr)
        return 2
    if a.page:
        pages = [p if p.is_absolute() else (book / p if (book / p).exists() else root / p) for p in a.page]
    else:
        pages = pages_of(root)

    rows = []
    for page in pages:
        result = scan(detect, page)
        rel = page.resolve().relative_to(book).as_posix() if page.exists() else str(page)
        if result is None:
            rows.append((-1, "-", rel, {}, {}))
            continue
        m = result["_metrics"]
        found = {k: v for k, v in result.items() if not k.startswith("_")}
        rows.append((m["ai_tell_score"], m["ai_tell_band"], rel, found, m))

    rows.sort(key=lambda r: (-r[0], r[2]))
    shown = 0
    for score, band, rel, found, m in rows:
        if score < a.min_score:
            continue
        shown += 1
        names = ", ".join(f"{k.split('_', 1)[0]}:{v['label']} x{v['count']}" for k, v in found.items())
        conf = f" [{m.get('confidence')}]" if m else ""
        print(f"{score:4}  {band:<15} {rel}{conf}" + (f"  <- {names}" if names else ""))
        if a.detail:
            for k, v in found.items():
                for sample in v["samples"][:4]:
                    print(f"        {k}: {sample if isinstance(sample, str) else json.dumps(sample, ensure_ascii=False)}")
    scores = [r[0] for r in rows if r[0] >= 0]
    clean = sum(1 for s in scores if s <= 20)
    print(f"\n{len(scores)} page(s) scanned, {clean} clean (<= 20), {len(scores) - clean} above; "
          f"{sum(1 for r in rows if r[0] < 0)} unreadable; {shown} shown")
    return 0


if __name__ == "__main__":
    sys.exit(main())
