#!/usr/bin/env python3
"""Verify a translated handbook from the outside, as a reviewer who did not do the translation.

  verify_translation.py books/<id> [--keep-ja TEXT ...]

Run it in the repository (or git worktree) that holds the English edition. It rebuilds the
book and runs every check, then prints a short report:

  scope        only books/<id>/en/ and books/<id>/LANGS.md changed; ja/ untouched
  build        node scripts/build.mjs <id>, and the number of pages in _site/<id>/en
  translation  check_translation.py --built (counts per kind, every ERROR)
  rumdl        rumdl check on en/ and LANGS.md
  check_book   add-handbook's check_book.py --lang en (version-note and crossref are for Japanese)
  slop         slop_report.py: how many pages score above 20 (needs refs/sloptrim)
  notices      leftovers such as "work in progress" or "not yet translated"
  length       the English/Japanese length ratio of each page's prose; a page far below the
               median is probably under-translated

--keep-ja is passed to check_translation.py. The exit status is 1 when the build or any
ERROR-level check fails.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
from collections import Counter
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
AH = SKILL.parent / "add-handbook"


def run(cmd: list[str], cwd: Path, timeout: int = 900) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout + p.stderr


def last_line(text: str) -> str:
    lines = text.strip().splitlines()
    return lines[-1] if lines else ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("book_dir", type=Path, help="the handbook, books/<id>, inside the repository or worktree")
    ap.add_argument("--keep-ja", action="append", default=[], metavar="TEXT")
    a = ap.parse_args()

    book = a.book_dir.resolve()
    bid = book.name
    repo = book.parent.parent
    failed = False
    out: list[str] = []

    # scope
    _, status = run(["git", "status", "--short"], repo)
    outside = [ln for ln in status.splitlines() if f"books/{bid}/en/" not in ln and f"books/{bid}/LANGS.md" not in ln]
    out.append(f"scope: {len(status.splitlines())} changed path(s); outside en/ and LANGS.md: {outside or 'none'}")
    _, diff = run(["git", "diff", "--stat", "--", f"books/{bid}/ja"], repo)
    out.append(f"ja/ untouched: {'yes' if not diff.strip() else 'NO ' + diff.strip()}")

    # build (check_translation --built needs it)
    rc, o = run(["node", "scripts/build.mjs", bid], repo)
    site = repo / "_site" / bid / "en"
    pages = len(list(site.rglob("*.html"))) if site.is_dir() else 0
    out.append(f"build: rc={rc}, {pages} html page(s) in _site/{bid}/en")
    if rc != 0:
        failed = True
        out.append(o[-800:])

    # check_translation
    cmd = [sys.executable, "-I", str(SKILL / "scripts" / "check_translation.py"), str(book), "--built"]
    for t in a.keep_ja:
        cmd += ["--keep-ja", t]
    rc, o = run(cmd, repo)
    kinds = Counter(re.findall(r"^(ERROR|WARN)\s+\S+ \[([a-z-]+)\]", o, re.M))
    out.append(f"check_translation: rc={rc}; " + (", ".join(f"{lv} {k} x{n}" for (lv, k), n in sorted(kinds.items())) or "no findings"))
    out.append("  " + last_line(o))
    for ln in o.splitlines():
        if ln.startswith("ERROR"):
            out.append("  " + ln[:300])
    failed |= rc != 0

    # rumdl
    rc, o = run(["rumdl", "check", f"books/{bid}/en", f"books/{bid}/LANGS.md"], repo)
    out.append(f"rumdl: rc={rc}; {last_line(o)}")
    if rc != 0:
        failed = True
        out.append(o[-600:])

    # check_book
    rc, o = run([sys.executable, "-I", str(AH / "scripts" / "check_book.py"), str(book), "--lang", "en", "--command", bid], repo)
    out.append(f"check_book --lang en: rc={rc}; {last_line(o)}")
    for ln in o.splitlines():
        if re.match(r"^(ERROR|WARN)", ln) and not re.search(r"\[(version-note|crossref)\]", ln):
            out.append("  " + ln[:260])
    failed |= rc != 0

    # slop
    if (repo / "refs" / "sloptrim" / "scripts" / "detect.py").exists():
        rc, o = run([sys.executable, "-I", str(SKILL / "scripts" / "slop_report.py"), str(book)], repo)
        band = r"(clean|light tells|mixed|heavy tells|pervasive tells)"
        rows = [(int(m.group(1)), ln.strip()[:150]) for ln in o.splitlines() if (m := re.match(r"^\s*(\d+)\s+" + band, ln))]
        scores = [s for s, _ in rows]
        above = [t for s, t in rows if s > 20]
        out.append(f"slop: {len(scores)} page(s), max {max(scores) if scores else '-'}, "
                   f"median {statistics.median(scores) if scores else '-'}, above 20: {len(above)}")
        out += ["  " + t for t in above[:8]]
    else:
        out.append("slop: skipped (refs/sloptrim is not installed here)")

    # leftover notices
    _, o = run(["grep", "-rniE", r"work in progress|not been translated|not yet translated|Japanese edition", f"books/{bid}/en"], repo)
    hits = [h for h in o.strip().splitlines() if h]
    out.append(f"notices: {len(hits)}")
    out += ["  " + h[:200] for h in hits[:8]]

    # length ratio of the prose (fenced code removed)
    def prose(s: str) -> str:
        return re.sub(r"^\s*(```|~~~).*?^\s*\1\s*$", "", s, flags=re.S | re.M)

    ratios = []
    for p in sorted((book / "ja").rglob("*.md")):
        if p.name == "SUMMARY.md":
            continue
        e = book / "en" / p.relative_to(book / "ja")
        if e.exists():
            jp, tp = prose(p.read_text(encoding="utf-8")), prose(e.read_text(encoding="utf-8"))
            ratios.append((len(tp) / max(1, len(jp)), p.relative_to(book / "ja").as_posix(), len(jp)))
    if ratios:
        med = statistics.median(r[0] for r in ratios)
        low = [f"{r[0]:.2f} {r[1]} (ja prose {r[2]} chars)" for r in sorted(ratios) if r[0] < 0.65 * med and r[2] > 300]
        out.append(f"length: en/ja prose median {med:.2f}; suspiciously short pages: {len(low)}")
        out += ["  " + x for x in low[:10]]

    conf = book / "en" / "book.json"
    desc = json.loads(conf.read_text(encoding="utf-8")).get("description") if conf.exists() else None
    out.append(f"en/book.json description: {desc!r}")
    print("\n".join(out))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
