#!/bin/bash
# yt-build: validate -> bump @version -> render -> copy to Stylus
T="$HOME/.config/wal/templates/youtube.user.css"
SCHEME="$HOME/.cache/caelestia-wal.json"
OUT="$HOME/.cache/wal/youtube.user.css"
STY="$HOME/.cache/wal/yt-stylus.user.css"
HASH="$HOME/.cache/yt-build.hash"

status() {
  for f in "$T" "$OUT" "$STY"; do
    printf "%-44s %s\n" "${f/#$HOME/~}" "$(grep -m1 -oP "@version\s+\K\S+" "$f")"
  done
}
[ "$1" = "--status" ] && { status; exit 0; }
BUMP=1; [ "$1" = "--no-bump" ] && BUMP=0

python3 - "$T" "$BUMP" <<"PY" || exit 1
import re, sys
path, bump = sys.argv[1], sys.argv[2] == "1"
src = open(path).read()
class C:
    def __init__(s, h): s.h = h
    def __str__(s): return s.h
    def __format__(s, sp): return s.h
    def __getattr__(s, n): return "1,2,3" if n == "rgb" else s.h
keys = ["background","foreground","cursor","wallpaper","alpha","checksum"] + ["color%d" % i for i in range(16)]
try:
    out = src.format(**{k: C("#123456") for k in keys})
except Exception as e:
    print("FORMAT FAIL (unescaped brace?):", repr(e)); sys.exit(1)
if out.count("{") != out.count("}"):
    print("FORMAT FAIL: unbalanced braces"); sys.exit(1)
if bump:
    m = re.search(r"(@version\s+)(\d+)\.(\d+)\.(\d+)", src)
    if m:
        new = "%s.%s.%d" % (m.group(2), m.group(3), int(m.group(4)) + 1)
        open(path, "w").write(src[:m.start()] + m.group(1) + new + src[m.end():])
        print("bumped ->", new)
print("format OK")
PY

wal -n --theme "$SCHEME" >/dev/null 2>&1
cp "$OUT" /tmp/yt-stylus.tmp && mv /tmp/yt-stylus.tmp "$STY"
sha1sum "$T" | cut -d" " -f1 > "$HASH"
status
command -v notify-send >/dev/null && notify-send "yt-theme" "built $(grep -m1 -oP "@version\s+\K\S+" "$STY")"

