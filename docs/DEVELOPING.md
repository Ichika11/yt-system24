# developing

Everything the README leaves out.

## Layout

| path | what it is |
|---|---|
| `templates/youtube.user.css` | **Source of truth.** A pywal template — every literal CSS brace is doubled (`{{`/`}}`) so `str.format()` can substitute the palette. Not installable as-is. |
| `dist/youtube-pywal.snapshot.user.css` | Rendered snapshot for people who don't use pywal. |
| `dist/flavours/*.user.css` | Eight fixed palettes, generated. |
| `assets/` | Banner and flavour previews, generated. |
| `userscripts/` | Hover-preview sync, and the player tint. |
| `tools/` | Build, flavour and preview generators, plus the screenshot helper. |

## Editing the template

Two rules, both easy to forget:

1. **Double every literal CSS brace.** The template goes through Python's
   `str.format()`, so `{` and `}` must be written `{{` and `}}`. Only palette
   placeholders like `{color4}` stay single.
2. **Bump `@version` on every change.** Stylus will not reload a style whose
   version hasn't moved, and a stale cache looks exactly like a broken
   selector. A fix that "doesn't work" twice running is a cache smell before
   it's a selector smell.

## Build

```bash
python3 tools/build.py           # validate + write dist/
python3 tools/build.py --check   # validate only, write nothing
python3 tools/flavours.py        # regenerate dist/flavours/
python3 tools/preview.py         # regenerate assets/ (needs rsvg-convert)
python3 tools/section-map.py     # refresh the § line-range map at the top of the template
```

`build.py` checks brace balance, renders through `.format()`, parses the result
with tinycss2 if present, and appends `@updateURL` — **to `dist/` only.**

That asymmetry is deliberate and load-bearing. Stylus auto-updates from
`@updateURL`, so a pywal user whose local copy carried one would have their
wallpaper palette periodically overwritten by the published snapshot. The
template has no such line; pywal is what updates the local copy.

Adding a flavour is six hex values in `tools/flavours.py` — the template only
consumes `background`, `color0`, `foreground`, `color4`, `color5`, `color6`.
A light flavour also needs an entry in `MUTED_ALPHA`, or its muted text is too
faint to read.
Each flavour needs a distinct `@name`: Stylus keys style identity on
`@name` + `@namespace`, so same-named builds overwrite each other on install
instead of sitting side by side.

## Working on the live theme

The author's pywal template path is a symlink into this repo:

```bash
ln -sfn ~/yt-system24/templates/youtube.user.css ~/.config/wal/templates/youtube.user.css
```

so there is exactly one file and the repo can't drift from what's installed.
Drift is how a two-month-old copy of this theme ended up in a dotfiles repo.

### Auto-build on save

Saving the template is the whole loop. A systemd user service watches it and,
on every save: validates through `.format()`, bumps `@version`, renders with
`wal -n --theme ~/.cache/caelestia-wal.json`, and copies the result to
`~/.cache/wal/yt-stylus.user.css` for Stylus live reload. A desktop
notification reports the new version, or `build FAILED` if the template
doesn't format — in which case nothing is rendered, so a stray brace can't
take the other wal templates down with it.

Never bump `@version` by hand any more; the build does it.

| file (copies in `tools/live/`) | installed at |
|---|---|
| `yt-build.sh` | `~/.config/scripts/yt-build.sh` |
| `yt-autobuild.sh` | `~/.config/scripts/yt-autobuild.sh` |
| `yt-autobuild.service` | `~/.config/systemd/user/yt-autobuild.service` |

```bash
ytb               # validate + bump + render + copy (fish alias)
ytb --no-bump     # same, keep the current version
ytb --status      # @version of template / wal output / Stylus copy
systemctl --user restart yt-autobuild     # after editing the watcher
journalctl --user -u yt-autobuild -n 20   # what the last saves did
```

Install on a new machine:

```bash
install -Dm755 tools/live/yt-build.sh      ~/.config/scripts/yt-build.sh
install -Dm755 tools/live/yt-autobuild.sh  ~/.config/scripts/yt-autobuild.sh
install -Dm644 tools/live/yt-autobuild.service ~/.config/systemd/user/yt-autobuild.service
systemctl --user daemon-reload && systemctl --user enable --now yt-autobuild
```

Two traps:

- **The watcher watches the symlink's target**, resolved with `readlink -f`.
  inotify on `~/.config/wal/templates/` never sees writes to the real file in
  this repo — the first version of the watcher sat there silently doing
  nothing.
- **The bump is itself a write.** The build stores the template's hash after
  bumping, and the watcher skips any save whose hash matches, so a build
  doesn't trigger another build.

If Stylus still shows the old version after a successful build, the install
tab is gone — reinstall from `file:///home/ichika/.cache/wal/yt-stylus.user.css`,
tick Live reload, pin the tab.

## Screenshots

`tools/demo-mode.js` replaces titles, channel names and thumbnails with
generated placeholders, so the theme can be photographed without publishing a
real feed or watch history. Open the file, copy its **contents**, paste into
the console — browsers make you type `allow pasting` the first time. Call
`s24demo()` again after scrolling; YouTube re-renders as you go.

For pages that exist logged out, a private window is simpler and shows real
content. The script is for pages that need a session: history, Watch Later,
subscriptions, playlists.

## Debugging

**Measure, don't guess.** Nearly every fix in this project that stuck came
after a `getBoundingClientRect()` / `getComputedStyle()` dump from a live page;
nearly every one that failed came from a plausible guess about YouTube's DOM.
A selector that matches nothing fails *silently* — it looks like working code
forever.

Traps this theme has already fallen into:

- **Stylus injects with user-origin `!important`**, which beats an
  author-origin `!important` from a `<style>` injected via the console. Live
  tests that try to override the theme silently do nothing. Setting an
  inherited custom property inline on the element *does* win — and always
  print a verification in the same snippet before trusting a result.
- **DevTools docked to the side** drops the viewport below the 900px
  breakpoint, where the whole panel grammar deliberately stands down. Measure
  with DevTools in a separate window, or you are measuring the wrong layout.
- **Outlines paint below descendants.** A card ring is a positioned `::after`
  overlay, not an `outline`, because an opaque thumbnail would cover an
  outline. This cost about twenty versions before it was understood.
- **Never `!important` a `position`** on anything YouTube moves at runtime.
  Drag-and-drop, hover previews and sticky columns all set inline positions,
  and a stylesheet `!important` beats inline.
- **"Only border in the stack" is not "the thing that's painting."** A stale
  line was blamed on the card ring across two sessions; it was a JS-positioned
  `<div>` from the userscript, which appears in no CSS audit of the row. When
  something paints and you can't find it, list every element *and pseudo* with
  a border, outline **or background** — and check whether zeroing your suspect
  actually removes it.
- **`:hover` is never re-evaluated on layout change**, only on the next mouse
  event. Anything that resizes under a stationary cursor can show a stale
  frame, and no stylesheet can revoke it.
- **Attribute matching is case-sensitive.** `[class*="ShortsLockupViewModel"]`
  matched nothing for months; the real class starts lowercase.
- **`:focus-visible` on a wrapper never matches.** `ytd-*-renderer` and
  `yt-icon-button` hosts are not what takes focus — their inner `button#button`
  or `a#endpoint` is. Write the keyboard state as `HOST:has(:focus-visible)` (or
  target the inner button), next to the `:hover` selector, not inside it.

## Known open

- Notification bell paints a dark box on light palettes; both obvious elements
  compute transparent backgrounds, so the source is still unidentified.
- The exhaustive dead-selector sweep was only run on the home feed.
- **Keyboard focus is only partly covered.** Masthead, bell/mic, chip arrows,
  rail, drawer and player controls now ring on `:focus-visible`; menu rows,
  chips, the history-page actions and search expand/collapse still rely on
  states that may never match. The active drawer entry shows no keyboard ring.
  Untested by Tab-through.
- **Light palettes:** `--yt-spec-static-overlay-text-*` are repointed to
  `--yt-text`/`--yt-muted`, which go dark on a light palette over the black
  scrim. Unconfirmed whether any surface still consumes them.
- **Search rows have no lockup arm.** If YouTube moves search results to
  `yt-lockup-view-model`, they fall back to the generic card and lose the
  fixed-thumbnail row layout.
- Two 2.6.71 blocks (`watch-actions-bar`, `player-popups-sharp`) sit at the end
  of §15 BRANDING rather than in §10/§11.
- Chromium and Windows are untested — everything here was measured in Firefox
  on Linux.
- **YouTube Music is unfinished and unmatched.** `music.youtube.com` was
  removed from `@-moz-document` in 2.6.64: the theme applied, but shelf
  thumbnails failed to render and card positioning was wrong throughout. §14 of
  the template still holds ~250 lines of `ytmusic-*` rules — inert while the
  domain is unmatched, and kept as the starting point rather than deleted.
  Re-add the domain when they work.
- **`m.youtube.com` was dropped in 2.6.65.** On desktop it redirects to www, so
  the match did nothing; on a phone it serves a different DOM with no rail, no
  drawer and no hover — and sits under the 900px breakpoint where the panel
  grammar stands down regardless. A mobile version would be a separate
  stylesheet sharing only the palette.
