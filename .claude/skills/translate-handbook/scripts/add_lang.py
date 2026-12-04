#!/usr/bin/env python3
"""Lay out the English edition of a handbook that already has a Japanese book.

Creates books/<id>/en/ next to books/<id>/ja/ and lists English in LANGS.md,
so the site serves /<id>/en/ and the language menu shows both. Existing files
are kept unless --force is given.

  books/<id>/en/book.json           the English description
  books/<id>/en/README.md           Introduction (stub)
  books/<id>/en/SUMMARY.md          Summary (stub)
  books/<id>/en/styles/website.css  copied from ja/
  books/<id>/en/images/             the SVG figures of ja/, copied as a starting point
  books/<id>/LANGS.md               "- [English](en/)" added

Example:
  add_lang.py ghq --description "Using ghq, which decides where each repository lives from its URL"
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

# .claude/skills/translate-handbook/scripts/add_lang.py -> the repository
DEFAULT_REPO = Path(__file__).resolve().parents[4]
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
LANG_NAMES = {"en": "English"}
LANG_ITEM_RE = re.compile(r"^\s*-\s*\[([^\]]+)\]\(\.?/?([^/)]+)/?\)")


def add_to_langs(langs: Path, lang: str) -> str:
    """Append the language to LANGS.md. Returns a note for the report."""
    item = f"- [{LANG_NAMES[lang]}]({lang}/)"
    if not langs.exists():
        return "LANGS.md is missing"
    lines = langs.read_text(encoding="utf-8").rstrip("\n").splitlines()
    if any((m := LANG_ITEM_RE.match(ln)) and m.group(2) == lang for ln in lines):
        return ""
    lines.append(item)
    langs.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "added"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("id", help="the handbook, books/<id>")
    p.add_argument("--lang", default="en", choices=sorted(LANG_NAMES), help="language to add (default: %(default)s)")
    p.add_argument("--description", default="",
                   help="one English sentence for en/book.json, e.g. \"Using acme, which runs the tasks in acme.toml\"")
    p.add_argument("--repo", type=Path, default=DEFAULT_REPO, help="the handbooks repository (default: %(default)s)")
    p.add_argument("--no-images", action="store_true", help="do not copy the figures of ja/ into the new book")
    p.add_argument("--force", action="store_true", help="overwrite files that already exist")
    a = p.parse_args()

    if not ID_RE.match(a.id):
        p.error(f"id must be lowercase letters, digits and hyphens: {a.id!r}")
    book = a.repo.expanduser().resolve() / "books" / a.id
    ja = book / "ja"
    if not (ja / "SUMMARY.md").exists():
        p.error(f"{ja}/SUMMARY.md not found: write the Japanese book first")
    root = book / a.lang

    files = {
        "book.json": json.dumps({"description": a.description}, ensure_ascii=False, indent=2) + "\n",
        "README.md": "# Introduction\n",
        "SUMMARY.md": "# Summary\n\n- [Introduction](README.md)\n",
    }
    written, kept = [], []
    for rel, text in files.items():
        target = root / rel
        if target.exists() and not a.force:
            kept.append(rel)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        written.append(rel)

    css_src, css = ja / "styles" / "website.css", root / "styles" / "website.css"
    if css.exists() and not a.force:
        kept.append("styles/website.css")
    elif css_src.exists():
        css.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(css_src, css)
        written.append("styles/website.css")
    (root / "images").mkdir(parents=True, exist_ok=True)

    copied = 0
    if not a.no_images and (ja / "images").is_dir():
        for src in sorted((ja / "images").iterdir()):
            dst = root / "images" / src.name
            if src.is_file() and (a.force or not dst.exists()):
                shutil.copyfile(src, dst)
                copied += 1

    print(f"edition: {root}")
    for rel in written:
        print(f"  wrote books/{a.id}/{a.lang}/{rel}")
    for rel in kept:
        print(f"  kept  books/{a.id}/{a.lang}/{rel} (exists; pass --force to overwrite)")
    if copied:
        print(f"  copied {copied} figure(s) from ja/images/ (still Japanese: translate them with svg_strings.py)")
    note = add_to_langs(book / "LANGS.md", a.lang)
    if note == "added":
        print(f"  listed {LANG_NAMES[a.lang]} in books/{a.id}/LANGS.md")
    elif note:
        print(f"WARN {note}", file=sys.stderr)
    if not a.description:
        print(f"WARN {a.lang}/book.json has an empty description (pass --description)", file=sys.stderr)
    print(f"next: translate page by page in the order of ja/SUMMARY.md, then check_translation.py books/{a.id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
