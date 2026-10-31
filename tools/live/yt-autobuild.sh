#!/bin/bash
# rebuild the YouTube theme whenever the template is saved
# template is a symlink -> watch the REAL file's folder
T="$(readlink -f "$HOME/.config/wal/templates/youtube.user.css")"
NAME="$(basename "$T")"
HASH="$HOME/.cache/yt-build.hash"
inotifywait -qm -e close_write,moved_to --format %f "$(dirname "$T")" | while read -r f; do
  [ "$f" = "$NAME" ] || continue
  sleep 0.3
  cur=$(sha1sum "$T" | cut -d" " -f1)
  [ "$cur" = "$(cat "$HASH" 2>/dev/null)" ] && continue
  "$HOME/.config/scripts/yt-build.sh" || notify-send -u critical "yt-theme" "build FAILED - run ytb in a terminal"
done
