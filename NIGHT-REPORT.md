# Night report — 2026-11-01


## 1. Light-mode audit — no CSS changes

Static grep of the template (3904 lines) for `#000`/`#0f0f0f`/`#1xx…`, any hex/rgb/hsl
literal, `black`/`white`, `invert()`, `mix-blend-mode`, `filter:`.

Result: the template is already clean. Every colour outside §1 reads from a token.
The only dark literals are the two deliberate ones in §1, both commented as black on purpose:
`--s24-scrim` (rgba 0,0,0,.35) and `--s24-halo` (rgba 0,0,0,.55). No `invert()` or
`mix-blend-mode` hacks. `filter:` uses are `none`, `saturate(1.1)` on cinematics, and
`drop-shadow(var(--s24-halo))` on player chrome. All fine in both modes.
`--yt-on-accent` does not exist; text on `--yt-hot` fills uses `--yt-bg` (7 places),
which works in both modes as long as bg/hot contrast holds (see the contrast item).

Needs live check (light palette, e.g. catppuccin-latte / gruvbox-light):
- §1 `--yt-spec-static-overlay-text-primary/secondary: var(--yt-text/--yt-muted)`.
  YouTube's "static overlay" tokens are meant to stay light on scrim/video. With a light
  palette they become dark text on the black 35% scrim (`--s24-scrim`). Where YouTube
  still consumes them (player overlays, end-screen and hover-preview text) this could be
  dark-on-dark. Thumbnail duration badges are NOT affected; they are themed explicitly
  (bg/text, line ~1586). Possible fix if confirmed: point them at a fixed light value
  (or `--yt-bg` on dark palettes only). Not changed tonight.
- §1 `--yt-spec-static-brand-white: var(--yt-text)`: same family. The comment at ~3385
  already documents why it stays (it would bleach the player's white controls).
- `--yt-hover-fill` is defined (line 84) but never consumed anywhere in the template.
  It is in the hand-edit token block, so it might be meant as a public knob. Left in
  place. Owner to decide: wire it up or drop it.
