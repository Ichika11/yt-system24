#!/usr/bin/env python3
"""Refresh the section map comment at the top of templates/youtube.user.css.

The map lives between the SECTION MAP markers and lists every numbered
section header (`   N. TITLE` under a ══ rule) with its line range. Line
numbers go stale on every edit, so re-run this after moving things around:

    python3 tools/section-map.py          rewrite the map in place
    python3 tools/section-map.py --check  exit 1 if the map is stale

Comment-only: it never touches a rule, and it writes nothing else.
"""
import pathlib
import re
import sys

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "templates" / "youtube.user.css"
BEGIN = "/* ── SECTION MAP"
END = "   ── end of section map (tools/section-map.py) ── */"
ANCHOR = '@-moz-document domain("www.youtube.com") {{\n'
HEAD = re.compile(r"^   (\d+[a-z]?)\. (\S.*)$")
RULE = "/* ═══"


def strip_map(text):
    if BEGIN not in text:
        return text
    a = text.index(BEGIN)
    b = text.index(END, a) + len(END) + 1  # + newline
    if text[b:b + 1] == "\n":
        b += 1
    return text[:a] + text[b:]


def sections(lines):
    out = []
    for i, line in enumerate(lines):
        m = HEAD.match(line)
        if m and i > 0 and lines[i - 1].startswith(RULE):
            out.append((m.group(1), m.group(2).strip(), i))  # i = 0-based header line; box opens at i-1
    return out


def build_map(body_lines, offset):
    secs = sections(body_lines)
    last = len(body_lines) - (1 if body_lines and body_lines[-1] == "" else 0)
    rows = []
    for n, (num, title, i) in enumerate(secs):
        start = i - 1 + 1 + offset            # 1-based line of the ══ rule
        end = (secs[n + 1][2] - 1 + offset) if n + 1 < len(secs) else last + offset
        rows.append(f"   §{num:<3} {start:>5}–{end:<5} {title}")
    return "\n".join(
        [BEGIN + " " + "─" * 58,
         "   Line ranges of every numbered section. Generated — refresh with",
         "   `python3 tools/section-map.py` after edits (build.py does not).",
         ""] + rows + [END, ""]
    ) + "\n"


def render(text):
    base = strip_map(text)
    if ANCHOR not in base:
        sys.exit("section-map: @-moz-document anchor not found")
    pre, post = base.split(ANCHOR, 1)
    pre += ANCHOR + "\n"
    post = post.lstrip("\n")
    # the map's own height shifts everything below it; iterate to a fixed point
    map_txt = ""
    for _ in range(5):
        offset = pre.count("\n") + map_txt.count("\n")
        new = build_map(post.split("\n"), offset)
        if new == map_txt:
            break
        map_txt = new
    return pre + map_txt + post.lstrip("\n")


def main():
    text = TEMPLATE.read_text()
    out = render(text)
    if "--check" in sys.argv:
        if out != text:
            print("section map is stale — run python3 tools/section-map.py")
            sys.exit(1)
        print("section map OK")
        return
    if out != text:
        TEMPLATE.write_text(out)
        print("section map refreshed")
    else:
        print("section map already current")


if __name__ == "__main__":
    main()
