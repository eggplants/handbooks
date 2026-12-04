#!/usr/bin/env python3
"""Check that the English edition of a handbook follows the Japanese one.

  check_translation.py books/<id> [--lang en] [--partial] [--built] [--keep-ja TEXT ...]

The Japanese book (ja/) is the source. This compares structure, not meaning, so
it catches what a translator drops, adds or leaves behind. Whether the English
is right and reads well is still the writer's job.

ERROR (exit 1)
  summary    SUMMARY.md lists different pages, or a title differs from the page's H1
  pages      a page of ja/ has no English page (a page only in en/ is also reported)
  headings   a different number or level of headings
  code       a console block has a different number of lines, or a line of it that has no
             Japanese in the Japanese page differs (commands and output stay verbatim;
             lines with Japanese sample text or labels may be translated)
  links      the relative links of a page differ from the Japanese page
  cjk        Japanese characters left in prose or in an SVG figure (see --keep-ja)
  images     a figure is missing from en/images/

WARN
  code-other a non-console code block differs after comments are dropped
  code-cjk   lines in code blocks that still contain Japanese; keep only demonstrations of
             multibyte text and output that depends on the exact bytes
  inline     the inline code of a page differs from the Japanese page
  blocks     a different number of paragraphs, list items, table rows or quote lines
  bold       a different number of bold spans (bold is reserved for caveats)
  style      an em dash count over one per paragraph, or a phrase that slop detectors flag
  inline     (see above) a placeholder written in Japanese and translated is not reported
  table-pipe a table row contains \\|, which HonKit turns into a cell break
  tables     (--built) a row of a built table has a different number of cells than its header
  url        external links differ

With --partial (a translation in progress), pages and figures missing from en/ are
not errors, and the "work in progress" notice (a quote and a link to ja/) is ignored;
the pages that exist are still checked.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

CJK_CLASS = "\u3000-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff00-\uffef"
CJK_RE = re.compile("[" + CJK_CLASS + "]")
CJK_RUN_RE = re.compile("[" + CJK_CLASS + "]+")
# runs of Japanese text that the writer has decided to keep (--keep-ja), e.g. a sample string
# in a figure that shows how a command treats multibyte characters
KEEP: set[str] = set()


def leftover(text: str) -> list[str]:
    return [r for r in CJK_RUN_RE.findall(text) if r not in KEEP]
FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})\s*([\w+-]*)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
INLINE_RE = re.compile(r"(`+)(.+?)\1")
LINK_RE = re.compile(r"(?<!!)\[(?:[^\]]|\[[^\]]*\])*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")
RAW_TAG_RE = re.compile(r"\{%-?\s*(?:end)?raw\s*-?%\}")
LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
SUMMARY_RE = re.compile(r"^\s*[-*]\s+\[(.*?)\]\(([^)\s]+)\)\s*$")
BOLD_RE = re.compile(r"\*\*[^*\n]+\*\*")
# a small slice of what slop detectors flag; the full catalogue is in refs/sloptrim
SLOP_RE = re.compile(
    r"\b(delve[sd]?|tapestry|testament|seamless(?:ly)?|robust|leverag(?:e|es|ed|ing)|utiliz(?:e|es|ed|ing)"
    r"|crucial|pivotal|vibrant|meticulous(?:ly)?|game-changer|supercharge|"
    r"it(?:'s| is) worth noting|in order to|note that|simple yet)\b", re.I)


@dataclass
class Report:
    errors: int = 0
    warns: int = 0
    lines: list[str] = field(default_factory=list)

    def add(self, level: str, where: str, kind: str, msg: str) -> None:
        self.lines.append(f"{level:5} {where} [{kind}] {msg}")
        if level == "ERROR":
            self.errors += 1
        else:
            self.warns += 1

    def error(self, where: str, kind: str, msg: str) -> None:
        self.add("ERROR", where, kind, msg)

    def warn(self, where: str, kind: str, msg: str) -> None:
        self.add("WARN", where, kind, msg)


@dataclass
class Page:
    headings: list[tuple[int, str]] = field(default_factory=list)
    fences: list[tuple[str, str]] = field(default_factory=list)   # (lang, body)
    prose: list[str] = field(default_factory=list)                # lines outside fences


def parse(text: str) -> Page:
    page, fence, buf, lang = Page(), None, [], ""
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if fence:
            if m and m.group(2)[0] == fence[0] and len(m.group(2)) >= len(fence) and not m.group(3):
                page.fences.append((lang, "\n".join(buf)))
                fence, buf = None, []
            else:
                buf.append(line)
            continue
        if m:
            fence, lang, buf = m.group(2), m.group(3), []
            continue
        page.prose.append(line)
        h = HEADING_RE.match(line)
        if h:
            page.headings.append((len(h.group(1)), h.group(2)))
    if fence:
        page.fences.append((lang, "\n".join(buf)))
    return page


def prose_text(page: Page) -> str:
    return "\n".join(page.prose)


def without_code(text: str) -> str:
    return INLINE_RE.sub("", text)


def inline_codes(page: Page) -> Counter:
    return Counter(m.group(2).strip() for m in INLINE_RE.finditer(prose_text(page)))


def links(page: Page) -> tuple[list[str], list[str]]:
    rel, ext = [], []
    for target in LINK_RE.findall(without_code(prose_text(page))):
        (ext if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) else rel).append(target)
    # drop the fragment: anchors follow the heading text, which is translated
    return [t.split("#", 1)[0] for t in rel if not t.startswith("#")], ext


def blocks(page: Page) -> Counter:
    c, para = Counter(), False
    for line in page.prose:
        s = line.strip()
        if not s:
            para = False
            continue
        if s.startswith("#") or RAW_TAG_RE.fullmatch(s) or s.startswith("<!--"):
            para = False
        elif s.startswith("|"):
            c["table rows"] += 1
            para = False
        elif s.startswith(">"):
            c["quote lines"] += 1
            para = False
        elif LIST_RE.match(line):
            c["list items"] += 1
            para = False
        elif not para:
            c["paragraphs"] += 1
            para = True
    return c


def summary_entries(path: Path) -> list[tuple[str, str]]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = SUMMARY_RE.match(line)
        if m:
            out.append((unescape(m.group(1)), m.group(2).split("#", 1)[0]))
    return out


def summary_parts(path: Path) -> int:
    return sum(1 for ln in path.read_text(encoding="utf-8").splitlines() if ln.startswith("## "))


def page_files(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for p in root.rglob("*.md")
            if "node_modules" not in p.parts and p.name != "SUMMARY.md"}


def svg_cjk(path: Path) -> list[str]:
    try:
        tree = ET.parse(path)
    except ET.ParseError as e:
        return [f"not well-formed XML: {e}"]
    found = []
    for el in tree.iter():
        if el.tag.rsplit("}", 1)[-1] == "style":
            continue
        for t in (el.text, el.tail):
            if t and leftover(t):
                found.append(t.strip())
    return found


class TableParser(HTMLParser):
    """The number of cells of every row of every table in a built page."""

    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[int]] = []
        self.rows: list[int] | None = None
        self.cells: int | None = None

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "table":
            self.rows = []
        elif tag == "tr" and self.rows is not None:
            self.cells = 0
        elif tag in ("td", "th") and self.cells is not None:
            self.cells += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "tr" and self.rows is not None and self.cells is not None:
            self.rows.append(self.cells)
            self.cells = None
        elif tag == "table" and self.rows is not None:
            self.tables.append(self.rows)
            self.rows = None


def built_table_problems(root: Path) -> list[str]:
    out = []
    for page in sorted(root.rglob("*.html")):
        parser = TableParser()
        parser.feed(page.read_text(encoding="utf-8"))
        for t, rows in enumerate(parser.tables, 1):
            if rows and any(n != rows[0] for n in rows):
                bad = [f"row {i} has {n}" for i, n in enumerate(rows, 1) if n != rows[0]]
                out.append(f"{page.relative_to(root).as_posix()}: table {t} has {rows[0]} column(s) in the header, "
                           + ", ".join(bad[:4]))
    return out


def short(s: str, n: int = 60) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"


def check_page(rep: Report, rel: str, ja: Page, en: Page, where: str, partial: bool = False) -> None:
    # headings
    if [lv for lv, _ in ja.headings] != [lv for lv, _ in en.headings]:
        rep.error(where, "headings",
                  f"{len(en.headings)} heading(s) at levels {[lv for lv, _ in en.headings]}, "
                  f"the Japanese page has {len(ja.headings)} at {[lv for lv, _ in ja.headings]}")
    # code blocks
    if len(ja.fences) != len(en.fences):
        rep.error(where, "code", f"{len(en.fences)} code block(s), the Japanese page has {len(ja.fences)}")
    else:
        for n, ((jl, jb), (el, eb)) in enumerate(zip(ja.fences, en.fences), 1):
            if jl != el:
                rep.error(where, "code", f"code block {n} is `{el}`, the Japanese one is `{jl}`")
                continue
            # a console block is commands and real output: a difference is an error.
            # In other blocks (config files, scripts) it is a warning, since a comment may be split or merged.
            strict = jl == "console"
            report, kind = (rep.error, "code") if strict else (rep.warn, "code-other")
            what = f"{'console' if strict else '`' + jl + '`'} block {n}"
            jlines, elines = jb.split("\n"), eb.split("\n")
            if len(jlines) != len(elines):
                report(where, kind, f"{what} has {len(elines)} line(s), the Japanese one has {len(jlines)}")
                continue
            pairs = list(enumerate(zip(jlines, elines), 1))
            # a line without Japanese is a command, real output or code: it stays verbatim
            for k, (jline, eline) in pairs:
                if not CJK_RE.search(jline) and jline != eline:
                    report(where, kind, f"{what}, line {k} differs from the Japanese page: {short(eline)!r}")
                    break
            # a translated line keeps its numbers: a changed digit is a changed result
            for k, (jline, eline) in pairs:
                if CJK_RE.search(jline) and Counter(re.findall(r"\d+", jline)) != Counter(re.findall(r"\d+", eline)):
                    rep.warn(where, "code", f"{what}, line {k}: the numbers differ from the Japanese line {short(jline)!r}")
                    break
    left = [ln for _, body in en.fences for ln in body.split("\n") if leftover(ln)]
    if left:
        rep.warn(where, "code-cjk", f"{len(left)} line(s) in code blocks still contain Japanese, e.g. {short(left[0])!r}: "
                 "keep only demonstrations of multibyte text and output that depends on the exact bytes")
    # relative links and images
    jr, ju = links(ja)
    er, eu = links(en)
    if partial:
        # the notice at the top of an unfinished page points to the Japanese edition
        er = [t for t in er if "/ja/" not in "/" + t.lstrip("./")]
    # compared as sets of occurrences: English often reorders clauses, so two links may swap places
    if Counter(jr) != Counter(er):
        rep.error(where, "links", f"relative links {sorted(er)} differ from the Japanese page's {sorted(jr)}")
    if Counter(ju) != Counter(eu):
        rep.warn(where, "url", "external links differ from the Japanese page")
    ji = IMAGE_RE.findall(prose_text(ja))
    ei = IMAGE_RE.findall(prose_text(en))
    if ji != ei:
        rep.error(where, "images", f"images {ei} differ from the Japanese page's {ji}")
    # inline code
    ci_j, ci_e = inline_codes(ja), inline_codes(en)
    if ci_j != ci_e:
        gone = sorted((ci_j - ci_e).elements())
        new = sorted((ci_e - ci_j).elements())
        # a placeholder or sample written in Japanese (`変数=値`) is translated, so each such span
        # accounts for one span that is new in English; only the rest is reported
        translated = [g for g in gone if CJK_RE.search(g)]
        gone = [g for g in gone if not CJK_RE.search(g)]
        for item in translated:
            runs = list(CJK_RUN_RE.finditer(item))
            pre, post = item[: runs[0].start()].rstrip(), item[runs[-1].end():].lstrip()
            # the translation keeps the ASCII around the Japanese (`-e スクリプト` -> `-e SCRIPT`)
            match = next((x for x in new if not CJK_RE.search(x) and x.startswith(pre) and x.endswith(post)
                          and len(x) >= len(pre) + len(post)), None)
            if match is None:
                gone.append(item)
            else:
                new.remove(match)
        if gone or new:
            rep.warn(where, "inline", f"inline code differs; only in ja: {gone[:6]}, only in en: {new[:6]}")
    # block counts, bold
    bj, be = blocks(ja), blocks(en)
    if partial:
        bj["quote lines"], be["quote lines"] = 0, 0   # the "work in progress" notice
    if bj != be:
        diff = [f"{k}: {be.get(k, 0)} vs {bj.get(k, 0)}" for k in sorted(set(bj) | set(be)) if bj.get(k, 0) != be.get(k, 0)]
        rep.warn(where, "blocks", "en vs ja " + ", ".join(diff))
    if len(BOLD_RE.findall(prose_text(ja))) != len(BOLD_RE.findall(prose_text(en))):
        rep.warn(where, "bold", "the number of bold spans differs from the Japanese page")
    # Japanese left in prose (inline code is allowed only if the Japanese page has it too)
    text = prose_text(en)
    for n, line in enumerate(en.prose, 1):
        bare = INLINE_RE.sub("", line)
        if leftover(bare):
            rep.error(where, "cjk", f"Japanese in prose (quote it in `code`, or pass --keep-ja): {short(bare)}")
            break
    # a table cell with \| : kramed (HonKit) ignores the backslash and splits the cell
    for n, line in enumerate(en.prose, 1):
        if line.lstrip().startswith("|") and "\\|" in line:
            rep.warn(where, "table-pipe", f"line {n}: a table row contains \\|, which HonKit renders as a cell "
                     "break (check with --built); the Japanese page may have the same problem")
            break
    # style
    for para in re.split(r"\n\s*\n", without_code(text)):
        if para.count("—") > 1:
            rep.warn(where, "style", f"{para.count('—')} em dashes in one paragraph: {short(para)}")
    for m in SLOP_RE.finditer(without_code(text)):
        rep.warn(where, "style", f"phrase to reconsider: {m.group(0)!r}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("book_dir", type=Path, help="the handbook, books/<id>")
    ap.add_argument("--lang", default="en", help="edition to check (default: %(default)s)")
    ap.add_argument("--partial", action="store_true", help="a translation in progress: missing pages are not errors")
    ap.add_argument("--built", action="store_true",
                    help="also check the built pages in _site/<id>/<lang>/ (run build.mjs first): "
                         "every table row has as many cells as its header")
    ap.add_argument("--keep-ja", action="append", default=[], metavar="TEXT",
                    help="a run of Japanese text that is meant to stay in prose or in a figure "
                         "(e.g. a sample string); repeatable; list each one in the report")
    a = ap.parse_args()
    KEEP.update(a.keep_ja)

    book = a.book_dir.resolve()
    ja_root, root = book / "ja", book / a.lang
    for r in (ja_root, root):
        if not (r / "SUMMARY.md").exists():
            print(f"{r}/SUMMARY.md not found", file=sys.stderr)
            return 2
    rep = Report()
    bid = book.name

    # SUMMARY.md
    sj, se = summary_entries(ja_root / "SUMMARY.md"), summary_entries(root / "SUMMARY.md")
    pj, pe = [p for _, p in sj], [p for _, p in se]
    where = f"{bid}:{a.lang}/SUMMARY.md"
    if a.partial:
        order = {p: i for i, p in enumerate(pj)}
        unknown = [p for p in pe if p not in order]
        if unknown:
            rep.error(where, "summary", f"pages that the Japanese SUMMARY.md does not list: {unknown}")
        elif [order[p] for p in pe] != sorted(order[p] for p in pe):
            rep.error(where, "summary", "pages are in a different order from the Japanese SUMMARY.md")
    else:
        if pe != pj:
            rep.error(where, "summary", f"lists {len(pe)} page(s) that differ from the Japanese SUMMARY.md's {len(pj)}: "
                      f"missing {[p for p in pj if p not in pe][:5]}, extra {[p for p in pe if p not in pj][:5]}")
        if summary_parts(ja_root / "SUMMARY.md") != summary_parts(root / "SUMMARY.md"):
            rep.error(where, "summary", "the number of parts (## headings) differs from the Japanese SUMMARY.md")

    # pages
    jfiles, efiles = page_files(ja_root), page_files(root)
    for rel in sorted(jfiles - efiles):
        if not a.partial:
            rep.error(f"{bid}:{a.lang}/{rel}", "pages", "no English page for this Japanese page")
    for rel in sorted(efiles - jfiles):
        rep.error(f"{bid}:{a.lang}/{rel}", "pages", "no Japanese page for this English page")
    h1 = {}
    for rel in sorted(jfiles & efiles):
        ja = parse((ja_root / rel).read_text(encoding="utf-8"))
        en = parse((root / rel).read_text(encoding="utf-8"))
        check_page(rep, rel, ja, en, f"{bid}:{a.lang}/{rel}", a.partial)
        first = next((t for lv, t in en.headings if lv == 1), None)
        h1[rel] = unescape(first) if first else None
    # the SUMMARY title is the page's H1
    for title, path in se:
        if path in h1 and h1[path] is not None and h1[path] != title:
            rep.error(where, "summary", f"{path}: SUMMARY title {short(title)!r} differs from the H1 {short(h1[path])!r}")

    # figures
    jimg, eimg = ja_root / "images", root / "images"
    for src in sorted(jimg.glob("*")) if jimg.is_dir() else []:
        dst = eimg / src.name
        if not dst.exists():
            (rep.warn if a.partial else rep.error)(f"{bid}:{a.lang}/images/{src.name}", "images",
                                                   "missing from the English images/")
        elif src.suffix == ".svg":
            for t in svg_cjk(dst):
                rep.error(f"{bid}:{a.lang}/images/{src.name}", "cjk", f"Japanese left in the figure: {short(t)}")
        elif dst.read_bytes() == src.read_bytes():
            rep.warn(f"{bid}:{a.lang}/images/{src.name}", "images", "identical to the Japanese image; does it contain text?")
    for dst in sorted(eimg.glob("*.svg")) if eimg.is_dir() else []:
        if not (jimg / dst.name).exists():
            rep.warn(f"{bid}:{a.lang}/images/{dst.name}", "images", "no Japanese figure of this name")

    if a.built:
        built = book.parent.parent / "_site" / bid / a.lang
        if not built.is_dir():
            print(f"{built} not found: build first (node scripts/build.mjs {bid})", file=sys.stderr)
            return 2
        for problem in built_table_problems(built):
            rep.warn(f"{bid}:_site/{a.lang}/{problem.split(':', 1)[0]}", "tables", problem.split(": ", 1)[1])

    for line in rep.lines:
        print(line)
    print(f"\n{len(jfiles & efiles)} page(s) compared, {len(jfiles - efiles)} not yet translated; "
          f"{rep.errors} error(s), {rep.warns} warning(s)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
