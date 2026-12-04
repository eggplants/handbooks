#!/usr/bin/env python3
"""List and replace the visible strings of an SVG figure, to translate it.

  svg_strings.py extract FIGURE.svg > strings.json
  svg_strings.py apply   FIGURE.svg strings.json OUT.svg

extract prints a JSON list of {"i": n, "text": "..."}: every text node outside
<style> (text, tspan, title and desc), in document order, with XML entities
decoded. apply writes OUT.svg with each string replaced by the "text" of the
same "i" in the JSON (entities are escaped again); a string that is left out, or
left unchanged, keeps its original text byte for byte. Coordinates, classes and everything else are copied
as they are, so after applying, render the figure and look for text that no
longer fits (English runs longer or shorter than Japanese).

Both commands exit with 1 when the SVG is not well-formed XML.
"""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from html import unescape
from pathlib import Path

STYLE_RE = re.compile(r"<style\b.*?</style>", re.S | re.I)
SEGMENT_RE = re.compile(r">([^<>]*[^<>\s][^<>]*)<")


def segments(src: str) -> list[tuple[int, int, str]]:
    """(start, end, text) of each text node with something visible, outside <style>."""
    skip = [m.span() for m in STYLE_RE.finditer(src)]
    out = []
    for m in SEGMENT_RE.finditer(src):
        if any(a <= m.start() < b for a, b in skip):
            continue
        out.append((m.start(1), m.end(1), m.group(1)))
    return out


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def load(path: Path) -> str:
    src = path.read_text(encoding="utf-8")
    try:
        ET.fromstring(src)
    except ET.ParseError as e:
        print(f"{path}: not well-formed XML: {e}", file=sys.stderr)
        sys.exit(1)
    return src


def main() -> int:
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "extract":
        src = load(Path(args[1]))
        items = [{"i": i, "text": unescape(t.strip())} for i, (_, _, t) in enumerate(segments(src))]
        print(json.dumps(items, ensure_ascii=False, indent=2))
        return 0
    if len(args) == 4 and args[0] == "apply":
        src = load(Path(args[1]))
        items = json.loads(Path(args[2]).read_text(encoding="utf-8"))
        new = {int(it["i"]): it["text"] for it in items}
        segs = segments(src)
        bad = [i for i in new if not 0 <= i < len(segs)]
        if bad:
            print(f"no such string index: {bad}", file=sys.stderr)
            return 1
        parts, pos, changed = [], 0, 0
        for i, (a, b, text) in enumerate(segs):
            parts.append(src[pos:a])
            if i in new and new[i].strip() != unescape(text.strip()):
                changed += 1
                lead = text[: len(text) - len(text.lstrip())]
                trail = text[len(text.rstrip()):]
                parts.append(lead + escape(new[i].strip()) + trail)
            else:
                parts.append(text)
            pos = b
        parts.append(src[pos:])
        out = "".join(parts)
        try:
            ET.fromstring(out)
        except ET.ParseError as e:
            print(f"the result is not well-formed XML: {e}", file=sys.stderr)
            return 1
        Path(args[3]).write_text(out, encoding="utf-8")
        print(f"wrote {args[3]} ({changed} of {len(segs)} strings changed)")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
