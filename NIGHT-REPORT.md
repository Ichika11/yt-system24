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

## 2. Prune pass A (duplicates / overridden): no CSS changes

Method: a throwaway parser (/tmp/night-tools/dupes.py, not committed). It handles `{{ }}`,
strips comments and blanks data-URI strings. It parsed 470 rules, then split every
selector list into single selectors and checked each (context, selector, property) for a
later same-context declaration of equal or higher importance. Same selector means same
specificity, so the later one always wins.

- Exact duplicate rules (same selector list + same declarations): **0**.
- Rules where every (selector, property) is overridden later: **0**. Nothing is provably dead.
- The same property twice inside one block: **0**.
- 7 rules have partly shadowed pairs. All are intentional or not safe to touch:
  - 227 → 469 / 1194 / 1242: guide/drawer `background`. 469 repeats the same value for
    `ytd-mini-guide-renderer`, and the others re-set `transparent` deliberately. Harmless.
  - 546 → 551: chip-bar `margin-left` set in a shared list, then zeroed for
    `#chips-wrapper` only. A generic-then-specific pattern; intentional.
  - 597 → 632: watch-page label `top`/`left`. Commented override ("margin-boxed, not
    inset-boxed"). Intentional.
  - 1030 → 1113: `ytd-multi-page-menu-section-renderer { border: 0 }` set twice, same
    value. Redundant but harmless. Removing it means splitting a selector list, which isn't
    worth it.
  - 2312 → 2361: `.ytp-volume-slider-handle` gets `background: var(--yt-hot)`, then
    `background-color: transparent` + a gradient image. The colour is dead, but the
    `background` SHORTHAND also resets repeat/size/position to their initial values, and
    the gradient stripe may rely on that. **Needs live check** before dropping the handle
    from the progress-bar list.
  - 3118 → 3130: `ytd-shorts` transparent, then `--yt-bg`. Intentional.
  - 3635 → 3663: §14 YT Music, inert.

Not covered: overrides across different selector strings that match the same element
(e.g. `ytd-foo` vs `ytd-app ytd-foo`). Telling those apart needs a live DOM.

## 3. Prune pass B (ring/border widths): 2 lines changed

The grammar is already almost fully tokenized. 140 uses of `--s24-ring/--s24-hair/--s24-border`.
No `border`/`outline`/`outline-offset`/`box-shadow` in the template uses a px literal
for a ring or border. No 3px stragglers.

- Changed: lines 1762 and 3167, `padding-left: calc(var(--s24-ring) + 1px)` →
  `calc(var(--s24-ring) + var(--s24-hair))`. Same computed value today (3px). The comment
  at ~1753 already describes it as "the ring's own width plus a hair". Now it follows
  `--s24-hair` too.
- Left: `::-webkit-scrollbar-thumb { border: 2px solid var(--yt-bg) }` (line 260). It is
  thumb inset padding, not a ring or structural border, so tying it to `--s24-border` would
  be a semantic stretch. Note that Firefox doesn't render `::-webkit-scrollbar-*` anyway,
  so this rule is Chromium-only.
- Left: the `2px` text-shadow/drop-shadow blur radii on the player halo (2232/2235/2336).
  These are blur sizes, not rings.
