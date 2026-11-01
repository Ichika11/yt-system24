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

## 4. Keyboard `:focus-visible`: +33 / -5 lines, all additive selectors

Root cause found: many hover rules were written `HOST:is(:hover, :focus-visible)`. Here
HOST is a YouTube custom element wrapper (`ytd-notification-topbar-button-renderer`,
`yt-icon-button`, `ytd-mini-guide-entry-renderer`, `ytd-guide-entry-renderer`, the
chip-bar arrow wrappers). The wrapper is never the focused element. Its inner
`button#button` / `a#endpoint` is. So the `:focus-visible` half never matches, and §6
also hides YouTube's own `[class*="FocusRing"]`. Result: keyboard focus was invisible on
those controls. The fix follows the pattern the lockups already use
(`yt-lockup-view-model:is(:hover, :has(:focus-visible))`). It adds a twin selector next
to each existing one, so hover behaviour is untouched and the focus state reuses the
same box (no second outline, per the NOTE in §6).

Added:
- Bell / mic: `… button#button:focus-visible` added to the existing border-colour rule.
- Icon-button glyphs: `yt-icon-button:has(:focus-visible) :is(yt-icon, svg)` → accent.
- Chip-bar arrows: `:has(:focus-visible)` twins on the ring rule and the glyph rule.
- Rail (`ytd-mini-guide-entry-renderer`) and drawer (`ytd-guide-entry-renderer`):
  `:has(:focus-visible)` twins on the ring and icon-colour rules.
- Hamburger: `#guide-button:has(:focus-visible)`.
- Player controls had NO keyboard state at all, only `:hover`. Added a rule mirroring the
  hover ring: `.ytp-chrome-controls button:focus-visible`, `a.ytp-button:focus-visible`,
  `.ytp-volume-area:has(:focus-visible)`. It is placed ABOVE the "inner layers never nest
  a second box" volume nuke block, on purpose. Both are specificity (1,2,1), so the nuke
  block still wins for buttons inside `.ytp-volume-area`. The mute button stays boxless
  and the ring lands on the whole volume area: one box. Commented in place.

Validated: build.py --check OK, and with tinycss2 on the path (installed to
/tmp/night-tools/py, not system-wide): 460 rules, 0 parse errors.

Needs live check (Tab through the page in Firefox):
- Each control above shows exactly ONE ring/recolour on Tab, and nothing on mouse click.
- Player: YouTube may draw its own keyboard-focus style on `.ytp-button` (the
  `ytp-probably-keyboard-focus` player class). If it does, there may now be two rings.
- Drawer: `ytd-guide-entry-renderer[active]:not(:hover)` (0,2,1) beats the new
  `:has(:focus-visible)` twin (0,1,2). The ACTIVE entry still shows no keyboard ring.
  The old `:focus-visible` branch had the same issue. Left alone.
- Still without a keyboard state (left as-is, need DOM confirmation of which node takes
  focus): menu rows (`ytd-menu-service-item-renderer`, `ytd-compact-link-renderer`;
  wrappers whose inner `tp-yt-paper-item` likely takes focus), chips
  (`yt-chip-cloud-chip-renderer`), history-page action buttons (~3238/3306), search
  expand/collapse buttons (~3036).

## 5. Lockup audit (static): report only, no CSS changes

36 rules name `ytd-video-renderer` / `ytd-rich-item-renderer` / `ytd-compact-video-renderer`
/ `ytd-grid-video-renderer`. 10 already carry a `yt-lockup-view-model` arm. The 26
without one fall into three groups:

- **Rich-item feed wrapper** (1344, 1383, 1386, 1788): intentional. The lockup sits
  INSIDE `ytd-rich-item-renderer` on the feed, and the ring is deliberately the wrapper's
  `#content::after` (measured, commented in §9). Standalone lockups have their own
  "standalone-card ring". No mapping needed.
- **Watch sidebar compact renderers** (2135–2168): already mirrored by the separate
  `#secondary yt-lockup-view-model` block (2180–2200: border, rose ring, inner-layer
  strip) and 1508/1785/1880. Equivalent exists.
- **Search rows** (717, 2788–2871, 3025) and the search/browse list rows (3102–3126):
  **no lockup equivalent, and the mapping is NOT clear.** The search grammar is keyed to
  `ytd-video-renderer`'s inner `#dismissible`, `.text-wrapper`, `#expandable-metadata`,
  which have no 1:1 lockup counterparts. If YouTube moves search results to
  `yt-lockup-view-model`, the generic lockup card rules (1447/1532) would still give
  them a box and ring. They would lose the fixed `--s24-searchthumb` row layout and the
  `#dismissible::after` ring. **Needs live check** whenever search results start showing
  `yt-lockup-view-model` in the DOM. Then write a lockup arm against measured boxes.

Nothing added. Every candidate either already has an equivalent or would be a guess
about DOM that doesn't exist yet.

## 6. Class-name rot: +6 / -2 lines

Searched for dashed-BEM classes (`__elem`, `--mod`) and dashed `.yt-*` classes, and
checked each against its camelCase twin.

- Only two BEM classes remain: `.yt-spec-touch-feedback-shape__focus` (§6 focus-blob
  kill) and `[class*="badge-shape-wiz__text"]` (duration badges). The second already
  sits next to `[class*="ThumbnailBadgeViewModel"]`.
- `.yt-spec-button-shape-next` (9 uses). The surface and hover rules already have
  `[class*="ytSpecButtonShapeNext"]` twins. **Added** twins for the two masthead-only
  rules that lacked them: the hover glyph accent (`:is(yt-icon, yt-icon-shape, svg)`),
  and the grey hover-disc `::before/::after` kill.
- `.yt-icon-shape`: 1017 (menu-popup icon hover) was the one place without the element
  form next to it. Added `yt-icon-shape`.
- `.yt-core-image`: already paired with `.ytCoreImageHost` everywhere.

Deliberately NOT added:
- A camelCase twin for `.yt-spec-touch-feedback-shape__focus`. It is a `display:none`
  on YouTube's own focus indicator. Widening it would hide more keyboard focus on
  controls this theme has no replacement ring for yet (see item 4's leftover list).
- A loose `[class*="adgeShape"]` badge twin (the `hortsLockup` trick). It would also
  match `.ytSpecIconBadgeShapeBadge`, the notification count badge. The badge rule is
  later in the file at equal specificity, so it would win and repaint the alert badge
  `--yt-bg`. If badges move to a camelCase class, find the real name live first.
  **Needs live check.**

## 7. Section map: +21 lines in the template, +1 new tool

- New `tools/section-map.py` (comment-only, stdlib). It writes a SECTION MAP comment
  right after the `@-moz-document` line, listing §1–§15 with line ranges. The map's own
  height is solved to a fixed point, so the numbers it prints are the real post-insert
  lines (spot-checked: §2 rule at 201, §15 rule at 3826, EOF 3957). It is idempotent, and
  `--check` exits 1 when stale. build.py does NOT call it. The owner decides whether to
  wire `section-map.py --check` into build.py or the save hook. Without that, the ranges
  drift on every edit.
- Finding: the two 2.6.71 blocks at the end of the file (`watch-actions-bar`, line
  ~3895, and `player-popups-sharp`, ~3941) sit inside **§15 BRANDING**, but they belong
  to §10 WATCH PAGE and §11 PLAYER. Not moved tonight: moving them changes cascade
  order against everything between, so it needs a live check. Suggest relocating them
  after a live comparison.

## 8. Docs: DEVELOPING.md updated (README unchanged)

- Build block: added `python3 tools/section-map.py`.
- Debugging traps: added "`:focus-visible` on a wrapper never matches" (item 4).
- Known open: added keyboard-focus coverage gaps, the light-palette static-overlay
  tokens, search rows with no lockup arm, and the misplaced 2.6.71 blocks.
- README has no "Known open" section; it points at docs/. Left alone.

Note: line numbers quoted in items 1–6 of this report are from BEFORE the 21-line
section map was inserted (item 7). Add ~21 to find them in the current file.

## 9. Userscripts: `node --check` clean, 2 small fixes in videotint

`node --check` passes on `userscripts/videotint.user.js`, `userscripts/yt-panel-scroll-sync.user.js`
(and `tools/demo-mode.js`).

Fixed in **videotint.user.js** (+9 / -2):
- **Stale tint race.** `tintNextTooltip()` checks `nextHover` on entry, then
  `await sampleTint(url)`, which on a cache miss waits for an image load. If the pointer
  left Next during that wait, the tint still landed on the single shared `.ytp-tooltip`,
  which by then can belong to Pause/Subtitles. This is the same class of bug the mouseout
  timer-clearing comment already guards against. Now re-checks `enabled && nextHover`
  after the await.
- **mouseout from child elements.** `mouseout` bubbles when the pointer crosses the
  button's own children (svg → path → button). That cleared the tint mid-hover, and the
  next `mouseover` re-tinted 60 ms later (a flicker). Now ignored when `relatedTarget` is
  still inside `.ytp-next-button`.
- `@version` NOT bumped (night rule). **Bump to 1.11 on merge**, or userscript managers
  won't pick the fix up.

Risks noted, not changed:
- videotint mixes `GM_registerMenuCommand` (old API) with `GM.getValue/GM.setValue`
  (new API). Fine in Violentmonkey/Tampermonkey. Under Greasemonkey 4 `GM_registerMenuCommand`
  is undefined and throws. That happens before the `yt-navigate-finish` listener and the
  first `retint()` are reached, so the theme would never tint. Worth a `typeof` guard
  if GM4 is ever a target.
- videotint `palette()` hard-codes `DARK_ONLY = true`, and `syncMode()` flips
  YouTube's `dark` attribute from palette luminance. On a light pywal palette, a watch
  page will force a dark tint over it. That's intentional per the comment, but it
  interacts with the light-mode findings in item 1.
- panel-scroll-sync: `scrollParent()` runs `getComputedStyle` up the ancestor chain
  on every ring frame (ResizeObserver during transitions). Fine at current DOM depth.
  The capture-phase `wheel` listener dismisses the preview on ANY wheel, including
  over the player volume. Harmless, since dismiss only acts when a preview is visible.
  No bugs found.

## 10. Publish prep checklist

| check | result |
|---|---|
| LICENSE | MIT, "Copyright (c) 2026 ichika". Template `@license MIT` matches. ✅ |
| Credit to refact0r | README line 6 (intro) and line 117 (licence), template `@description`. ✅ System24 is MIT too, and no code is copied, only the grammar, so attribution in the README is enough. |
| `@homepageURL` / `@supportURL` | Present in the template, carried into every build. ✅ |
| `@updateURL` | build.py adds it to `dist/` ONLY (anchored on `@supportURL`), never to the template or the local pywal copy. Each flavour points at its OWN raw URL. ✅ |
| Flavours build cleanly | Ran `tools/flavours.py` in a throwaway `git archive` copy (/tmp/night-tools/fl, so the worktree's dist/ is untouched). All 8: 460 rules, 0 tinycss2 errors, braces balanced, no unrendered `{colorN}`, correct per-file `@updateURL`. ✅ |
| **dist/ is stale** | ⚠️ `dist/` (snapshot + 8 flavours) is at **@version 2.6.65**; the template is 2.6.71. Run `python3 tools/build.py && python3 tools/flavours.py` on main before publishing. Not run tonight: it would rewrite dist/ from the night branch and read the live pywal palette. |
| `@description` | ⚠️→✅ It still said "Covers youtube.com, YouTube Music and Shorts", but YT Music has been unmatched since 2.6.64. **Changed** to "Covers youtube.com, including Shorts." (metadata line only; @version untouched). |
| Flavour `@description` | ⚠️ The flavours inherit "re-themed from the desktop wallpaper by pywal", which is wrong for a fixed palette. Would need `tools/flavours.py` to rewrite the line. Left for the owner. |
| Userscripts | videotint needs its `@version` bumped (item 9) before publishing. |

## 11. Contrast check (static, all 8 flavours): report only, no palette changes

WCAG 2.x relative-luminance ratios. Alpha tokens are composited over their surface
(`--yt-muted` = fg @ 0.55, `--yt-line` = hot @ 0.45, `--yt-line-soft` = hot @ 0.20).
Script: /tmp/night-tools/contrast.py (reads `tools/flavours.py`; not committed).

| pair (need) | mocha | latte | gruv-d | gruv-l | nord | tokyo | dracula | rosé |
|---|---|---|---|---|---|---|---|---|
| text/bg (4.5) | 11.34 | 7.06 | 10.75 | 10.22 | 10.84 | 10.59 | 13.36 | 13.39 |
| text/panel (4.5) | 12.14 | 6.57 | 11.95 | 9.23 | 8.73 | 11.14 | 14.81 | 12.50 |
| **muted/bg (4.5)** | **4.38** | **2.53** | **4.30** | **2.99** | **4.47** | **4.10** | 5.12 | 4.84 |
| **muted/panel (4.5)** | 4.51 | **2.47** | 4.57 | **2.88** | **3.88** | **4.20** | 5.46 | 4.71 |
| hot/bg text (4.5) | 7.79 | **4.34** | 5.48 | 5.82 | 6.24 | 6.79 | 5.90 | 8.43 |
| hot/panel text (4.5) | 8.34 | **4.04** | 6.09 | 5.25 | 5.03 | 7.14 | 6.55 | 7.88 |
| bg-on-hot, active chip (4.5) | 7.79 | **4.34** | 5.48 | 5.82 | 6.24 | 6.79 | 5.90 | 8.43 |
| lime/bg, tier 2 (4.5) | 11.01 | **3.31** | 7.01 | **4.40** | 5.99 | 9.96 | 10.29 | 10.37 |
| rose/bg, tier 3 + alert badge (4.5) | 8.07 | 4.79 | 5.37 | 5.94 | **4.41** | 7.39 | 5.97 | 10.45 |
| hover ring hot/bg (3.0) | pass everywhere (≥4.34) |
| resting border line/bg (3.0) | 1.88–2.73 in every flavour |

Takeaways:
- **`--yt-muted` is the real problem.** At alpha 0.55 it fails 4.5:1 in 6 of 8 flavours.
  It is badly short on the light ones (latte 2.5, gruvbox-light 3.0). It colours view
  counts, dates, channel names and secondary text, so this hits the most text.
  Minimum alpha that passes on both bg and panel: mocha .57, **latte .84**, gruv-d .57,
  **gruv-l .74**, nord .63, tokyo .59, dracula .50, rosé .54. Options for the owner:
  raise the template's 0.55 to ~0.65 (fixes every dark flavour), and/or let flavours.py
  override the muted alpha per flavour for the two light ones. Not changed: it shifts the
  whole visual hierarchy, so it's a design call.
- catppuccin-latte's accent `#1e66f5` sits just under 4.5 (4.0–4.3). It passes as a
  ring/UI colour (3:1) and as large text, but not as body text.
- Resting `--yt-line` borders are 1.9–2.7:1 everywhere. That's fine under the "structural
  chrome quiet" decision: they're decoration, and the interactive state (the full-strength
  hot ring) passes 3:1 in every flavour.
- pywal palettes are wallpaper-dependent and can't be checked statically. The same
  muted-alpha concern applies to them, more so on light wallpapers.
- Doc nit: `tools/flavours.py` docstring calls rose "tier 2" and lime "tier 3". The
  template §1 says lime = tier 2 (queue/playlist), rose = tier 3 (comments/sidebar).

## 12. Dead-token hunt: report only

Custom properties defined in the template vs. `var()` reads (comments stripped). The
userscripts were also checked, since they set some tokens inline.

Defined, never read (excluding YouTube's own `--yt-spec-*`, `--ytmusic-*`, `--yt-brand-*`,
and the `--yt-lightsource-*` repoints, which YouTube reads):
- **`--s24-shelf-meta: 78px`** (§1, line ~134). It has a long comment ("min height of a
  shelf card's metadata block, so one-line and two-line titles produce equal-sized
  hover rings"), but **nothing has ever consumed it**. `git log -G` shows it arrived in
  the initial commit and was never wired up. Either the equal-height rule was lost, or it
  never landed. Owner: wire it to the shelf lockup metadata `min-height`
  (**needs live check** on /feed/you), or drop it.
- **`--yt-hover-fill: var(--yt-panel)`** (§1, line ~105). Never read (also in item 1).

Read, never defined in CSS:
- `--yt-next-tint`, `--yt-next-ink` (~2526). Set inline by videotint.user.js on the
  Next tooltip only, and the rule is gated on `[data-s24-tint]`. `--yt-next-ink` has a
  `var(--yt-text)` fallback. That's the documented contract, so no issue.

Nothing removed: both dead tokens are in the "edit by hand" block, where removing a
knob is a user-facing change.

## 13. Hover/focus consistency: +11 selectors, report for the rest

Scripted: every `:hover` selector that paints (outline/border-color/color/fill/background,
excluding resets) and has no `:focus-visible` or `:has(:focus-visible)` twin anywhere in
the file. 31 hits.

**Twins added** (interactive rows/buttons where the mapping is unambiguous; same rule,
same paint, so no new box):
- `ytd-notification-renderer:has(:focus-visible)`: notification menu rows.
- `ytd-transcript-segment-renderer` / `ytd-macro-markers-list-item-renderer
  :has(:focus-visible)`: transcript and chapter rows (click-to-seek).
- `ytd-playlist-panel-video-renderer:has(:focus-visible)`: queue rows (lime ring).
- `#secondary :is(compact renderers):has(:focus-visible) #dismissible`: legacy sidebar
  cards (rose ring). The lockup sidebar cards already had this.
- `.ytp-menuitem:focus-visible`: player settings/context menu rows.
- `ytd-search … :is(#expand, #collapse):has(:focus-visible) :is(yt-icon, svg)`:
  search strip chevrons (glyph only).
- `ytd-shorts :is(#actions, #menu) button:focus-visible`: Shorts action buttons.
- `ytd-settings-sidebar-renderer a:focus-visible`: settings nav.

Section map refreshed (`tools/section-map.py`) since line counts moved. build.py
--check + tinycss2: 460 rules, 0 errors.

**Left as hover-only, by design** ("structural chrome quiet"; these are panels, not
controls): page/playlist/channel headers (1100, 2603, 3430), drawer `#contentContainer`
(1295, 3890), `ytd-watch-metadata`, `ytd-comments`, `ytd-comment-thread-renderer`,
`ytd-playlist-panel-renderer`, `ytd-watch-next-secondary-results-renderer`,
history feed-actions (3247), live-chat rows (3563), scrollbar thumb (282).

**Left, undecided** (cards with many focusable children; a `:has(:focus-visible)` ring
would light the whole card while tabbing through its like/comment buttons, which is what
lockups do, but posts are larger): `ytd-backstage-post-thread-renderer`,
`ytd-backstage-post-renderer`, `ytd-post-renderer`, `ytd-shared-post-renderer` (2764).
Player `.ytp-time-wrapper` (2320) isn't focusable. Compact-renderer
`ytd-thumbnail:hover yt-img-shadow` is a sub-target of the card ring.

Needs live check: `.ytp-menuitem:focus-visible`. YouTube moves focus into the settings
menu programmatically when it opens. Confirm that a MOUSE-opened menu doesn't show a ring
on its first row (it shouldn't: focus-visible follows the last input modality).

---

## Morning summary

Items 1–13 are done (11–13 were added tonight once 1–10 were ticked). Each one is its own
commit on `night`; review with `git diff main..night`.

Template changes, all additive or value-preserving:
- Keyboard focus rings (item 4) on bell/mic, icon buttons, chip arrows, rail, drawer,
  hamburger and player controls. More twins (item 13) on menu, queue, transcript and
  settings rows.
- camelCase `ytSpecButtonShapeNext` twins for the masthead (item 6).
- `--s24-hair` in two padding calcs (item 3).
- A SECTION MAP comment and the new `tools/section-map.py` (item 7).
- `@description` no longer claims YouTube Music. `@version` was not touched.

videotint.user.js has 2 race/flicker fixes; **bump its @version to 1.11 on merge**.

Top decisions for the owner:
1. `--yt-muted` alpha 0.55 fails WCAG 4.5:1 in 6/8 flavours (latte 2.5:1, gruvbox-light 3.0:1).
2. `dist/` is stale at 2.6.65. Rebuild before publishing.
3. Dead knobs `--s24-shelf-meta` and `--yt-hover-fill`: wire them up or drop them.
4. The 2.6.71 blocks sit in §15 BRANDING instead of §10/§11.

Live checks needed: Tab-through of every new focus ring, light-palette static-overlay
text, the volume-handle `background` shorthand, and search rows if they move to lockups.

---

## Run 2 (2026-11-01, ~03:00): items 14–16 added and done

1–13 were already ticked, so three new static items were appended to the backlog.

## 14. Case-sensitivity audit of `[class*=…]`: report only, no changes

Every `[class*|^|$|~=…]` value that starts with a capital letter (38 occurrences, ~20
distinct strings). A capital-first `*=` fragment is only dead if the real class has the
fragment at its very start, i.e. a camelCase class with no `yt` prefix, like the
`shortsLockupViewModelHost` case that is already fixed (`[class*="hortsLockupViewModel"]`
at ~3184, `[class~="shortsLockupViewModelHost"]` at ~1517).

- **Safe, mid-name fragments** (YouTube ships these as `yt…`-prefixed camelCase, so
  `*=` still matches): `ContentMetadataViewModel`, `TouchFeedbackShape`, `FocusRing`,
  `PageHeaderViewModelTitle`, `ThumbnailBadgeViewModel`, `ThumbnailOverlayBadgeViewModel`,
  `ThumbnailBottomOverlayViewModel`, `ThumbnailOverlayProgressBar`, `ButtonShape`
  (and its lowercase twin `buttonShape` at ~3081 covers both spellings).
- **Needs live check: prefix unknown.** `[class*="ReelMetapanelViewModel"]` (~3182,
  Shorts). If the host class is `reelMetapanelViewModel…` (no `yt`, like the Shorts
  lockup), this selector is dead. Fix would be `[class*="eelMetapanelViewModel"]`, the same
  trick as the lockup. `[class*="ArrowContainer"]` (~367, chip-bar arrows) has the same
  question.
- **Short generic fragments** (`Menu`, `MenuButton`, `Wash`, `Slider`, `TabBar`,
  `Progress`, `Gradient`, `TouchFeedback`): always used mid-name in YouTube's classes.
  Dropping the first letter would broaden them dangerously (`enu`, `ash`), so leave them.
- No `[class^=…]` / `[class$=…]` selectors exist. Those would be the ones most exposed
  to prefix/case drift.

Nothing changed. Every possible fix depends on a live DOM class dump.

## 15. Wrapper `:focus-visible` audit: +7 keyboard twins, report for the rest

Listed every `:focus-visible` not written as `:has(:focus-visible)` (≈80 lines) and kept
the ones on a host element that never takes focus itself (DEVELOPING.md › Debugging:
"`:focus-visible` on a wrapper never matches"). A twin was added only where the host has
exactly one focusable child, so `:has()` can't light up for some other control. It uses the
file's existing form, `:is(:hover, :focus-visible, :has(:focus-visible))`. Specificity
doesn't change (`:has(:focus-visible)` is 0,1,0, the same as `:hover`), and the dead
`:focus-visible` branch was kept, so these rules can only match more often.

- `yt-icon-button:has(:focus-visible) svg *`: glyph `fill: currentColor` twin. The colour
  twin at ~833 already existed, but paths with their own `fill` stayed un-recoloured on
  keyboard focus.
- `ytd-menu-service-item-renderer` / `ytd-menu-navigation-item-renderer`: row ring,
  the "inner paper-item must not draw a second ring" reset, and the hot text/icon rule
  (3 rules). Before this, keyboard focus drew the ring on the inner `tp-yt-paper-item`
  (via the `ytd-menu-popup-renderer tp-yt-paper-item` branch) but left the label and
  icon un-recoloured. Now it matches hover exactly.
- `ytd-compact-link-renderer` (account/overflow menu rows): ring + hot text (2 rules).
  The inner `a#endpoint` is what takes focus.
- `ytmusic-player-bar yt-icon-button`: hot glyph.

Section map refreshed. build.py --check + tinycss2: 460 rules, 0 errors.

**Left as is:**
- `yt-icon-button:is(:hover, :focus-visible)` (~819) and its masthead variants only
  zero background/outline. Those are resets, so a keyboard twin would add nothing.
- `ytd-menu-renderer … :is([class*="Menu"], ytd-menu-renderer, …):is(:hover,
  :focus-visible)` (~1744): `ytd-menu-renderer` holds several buttons (the watch-page
  like/share row), so `:has()` would be ambiguous.
- History feed-actions `:is(ytd-search-box-renderer, ytd-button-renderer,
  ytd-compact-link-renderer)` (~3390): a twin on the search box would ring it whenever the
  input has focus (text inputs always match `:focus-visible`), which conflicts with the
  settled "search box gets NO ring" decision. Splitting out the two button hosts is easy
  but was skipped to keep the selector in one piece. **Owner call.**
- `yt-chip-cloud-chip-renderer:is(:hover, :focus-visible)` (~780) and
  `yt-tab-shape:is(:hover, :focus-visible)` (~2704): unsure whether the host carries
  `tabindex` (older chips did). **Needs live check**: Tab onto a chip and a channel tab,
  then `document.activeElement.tagName`.

Needs live check: Tab/arrow through a ⋮ menu and the avatar menu. Exactly one ring per
row, with the label and icon hot.

## 16. `position … !important` audit: report only

28 `position` declarations carry `!important` (8 relative, 12 absolute, 2 fixed,
8 static, minus pseudo-elements). Each was checked against the Debugging trap: never
`!important` a `position` on anything YouTube moves at runtime (drag-and-drop, hover
previews, sticky columns).

- **Drag-and-drop targets: clean.** `ytd-playlist-video-renderer` (playlist reorder)
  only gets `position` on its `::after` ring (~3518). `ytd-playlist-panel-video-renderer`
  (queue drag) has none. Inline drag transforms are unaffected.
- **Hover previews: clean.** Nothing touches `ytd-video-preview` / the inline player.
- **Ring overlays** (~1415, 1485, 1497, 1520, 3144, 3518): absolute `::after` on
  positioned cards. This is the documented "card ring is an overlay" design.
- **Deliberate, documented un-pinning** (each has a MEASURED/explanatory comment): panel
  grammar `fixed` (~540) and its theater/single-column stand-down `static` (~607, 698,
  718), chip bar pinned `fixed` (~331), tabbed channel header `static` + `transform:
  none` against YouTube's JS parallax (~2587), history `#secondary` put back in flow
  (~3404), search `#secondary` / `#menu` / expand chevrons `absolute` (~3059–3111).
- **Worth a look live:** `ytd-tabbed-page-header tp-yt-app-header` (~2587) is the only
  element where YouTube is *known* to write inline `left/right/transform` on scroll, and
  the theme overrides all of them with `!important`. That's intended (it scrolls inside the
  panel), but if the channel header ever jitters or vanishes on scroll, start here.
- Hover-only `relative` (`ytd-compact-link-renderer` ~1062, `ytd-watch-metadata #actions
  button` ~3942) creates a stacking context only while hovered. That's harmless; neither is
  JS-positioned.

Nothing changed.

### Run 2 summary

Items 14–16 are done (3 commits). The only template change is item 15: 7 rules get a
`:has(:focus-visible)` keyboard twin (icon-button glyph fill, ⋮-menu rows, account-menu
rows, YT Music player-bar buttons), plus a section-map refresh. Everything else is
report-only. New live checks: `[class*="ReelMetapanelViewModel"]` and
`[class*="ArrowContainer"]` class prefixes, whether chip and channel-tab hosts take focus,
and Tab through the ⋮/avatar menus.

---

## Run 3 (2026-11-01, ~04:00): items 17–19 added and done

1–16 were already ticked, so three new static items were appended to the backlog.
(tinycss2 isn't installed system-wide. It was pip-installed with `--target /tmp/night-py`
and `--no-cache-dir`, so nothing landed in `~/.local` or `~/.cache`. Audit scripts live
in `/tmp/night-py` too, outside the repo.)

## 17. Duplicate-property audit: clean, no changes

Parsed all 463 qualified rules (including the ones inside `@media`) with tinycss2 and
looked for the same property declared twice in one block.

- **0 exact duplicates, 0 differing-value pairs.** Every block declares each property once.
- Extra pass: a longhand followed later in the same block by a shorthand that resets it
  (e.g. `border-color` then `border`, at equal or higher importance). There was one hit,
  `border-radius` before `border` in the chip-bar arrows rule (~436), and it's a false
  positive: the `border` shorthand doesn't reset `border-radius`. So no dead longhands.

Nothing changed.

## 18. Selector-list poisoning: clean, no changes

Listed every pseudo-class and pseudo-element used across all 463 rules (`:is` ×354,
`:hover` ×158, `:focus-visible` ×120, `:has` ×56, `:not`, `::before/::after`,
`:focus-within`, `:root`, `::placeholder`, `::selection`, `:first-of-type`, `:focus`,
`:active`, and `::-webkit-scrollbar*`).

- **Vendor pseudos are isolated.** The five `::-webkit-scrollbar*` selectors (~278–283)
  are each their own one-selector rule, so Firefox drops just those, never a mixed list.
  The Firefox path is `* {{ scrollbar-color; scrollbar-width }}` on the next line.
  *Chromium note (untested platform):* since Chrome 121, setting `scrollbar-color` /
  `scrollbar-width` makes Chrome ignore `::-webkit-scrollbar` styling. So on Chromium the
  10px webkit rules are dead and the thin standard scrollbar wins. That's consistent with
  Firefox, so it's harmless, but the webkit block is effectively dead code everywhere.
  **Owner call** whether to keep it (it still helps on Chromium <121).
- No `:host`, `::part`, `::slotted`, `>>>`/`/deep/`, or `::-moz-*` anywhere.
- No `:has()` nested in `:has()` (invalid), no pseudo-element inside `:has/:is/:where/:not`
  (matches nothing), no pseudo-element followed by a further compound.
- Syntax lint: no empty `()`, doubled/trailing commas, or doubled combinators. All
  attribute selectors are well-formed.
- `:has()` appears in comma lists. In browsers without `:has` (Firefox < 121, e.g. old
  ESR 115) those whole lists would drop. Current ESRs (128/140) support it, so no action.

Nothing changed.

## 19. Stale cross-references in comments: 2 comment fixes, 1 noted

Checked every `§N` pointer (24), every `~line`/`~N%` figure, and every named
"see …", "above", "below", "further up/down" pointer (≈50) against the section map and
the rule each one names.

- **Fixed:** `--s24-strip-open` and `--s24-searchthumb` (~120–121) said "see § search".
  The only `search` subsection with that name is the search *box* in §6 (~856), while
  both tokens are consumed in §13 (~2876, ~2960). Both now read "see §13 search".
  Padding was kept so the comment column stays aligned. Comment text only.
- **Verified correct:** §1 token repointing (refs at ~2786, 3127, 3449), §6 chip ring and
  spec-button hover / control border (~466, 1691–1724, 3303; targets ~769–838), §9
  overlay-ring rationale (~3134, 3218), §14 inert (~17), "the standalone-card ring"
  below (~1364/1377 → ~1443), `ytd-rich-item-renderer:hover *` further down (~1360 →
  ~1431), the metadata z-index "further up" (~1799 → `z-index: 61` ~1587), the player
  "inner layers" block below (~2336 → ~2347). Hard-coded "2px ring/border" mentions match
  the current `--s24-ring` / `--s24-border` (both 2px).
- **Noted, not changed:** the player comment at ~2250–2254 says the hypothetical
  `:is(button,a,div,span)[class*="button"]` arm "scores (1,2,1), which outranks the
  (1,1,1) resting-chip rule below". The resting-chip button selector (~2296),
  `… .ytp-chrome-controls button:not(.ytp-volume-icon)`, actually scores (1,2,1) as well,
  probably because `:not()` was added after the comment was written. The rationale ("don't
  set `background` in that block") still holds: at equal specificity, source order and the
  `.ytp-volume-area`/`.ytp-time-wrapper` arms (1,1,0) make it fragile anyway. But the
  numbers are stale. **Owner call** on rewording; it's left alone because it records
  a past bug.

build.py --check + tinycss2: 460 rules, 0 errors. No line counts changed, so the section
map is still accurate.

### Run 3 summary

Items 17–19 are done (3 commits). The only template change is two comment
cross-references (`§ search` → `§13 search`). The duplicate-property and
selector-poisoning audits came back clean. New owner calls: whether to keep the
`::-webkit-scrollbar` block (dead on Firefox and on Chromium ≥121 because
`scrollbar-color` is set), and the stale specificity numbers in the player comment at ~2252.
No new live checks.

## Run 4 (2026-11-01, ~05:00): items 20–22 added and done

All 19 items were already ticked, so three new static items went on the end of the backlog.

## 20. Property/value lint: clean, no changes

Ran tinycss2 over all rules (including `@media` bodies) and listed every property name,
keyword, unit and function the template uses.

- **0 parser errors**, 0 stray tokens inside declaration blocks, 0 empty values,
  0 `!` fragments inside values.
- **All 89 non-custom property names are valid**, with no misspellings. Vendor properties
  (`-webkit-mask-*`, `-webkit-text-fill-color`) all have a standard twin or are deliberately
  WebKit-only.
- **Keywords, units, functions all valid**: units are px/vh/em/lh/s/deg; functions are
  `var calc color-mix linear-gradient url steps drop-shadow saturate translateX/Y`.
  The only unitless numbers outside unitless properties are `grid-column: 1 / -1` (~2647, ~2658),
  which is correct.
- `animation: s24-blink` (~1960) has its `@keyframes` (~1942).
- Noted, not changed: §YT Music sets both `--ytmusic-color-grey4` and
  `--ytmusic-color-grey-4` (~3606/3608). This looks deliberate (covers both spellings
  YouTube Music has used). Harmless if one is unused.

Nothing changed.

## 21. Reduced-motion audit: +5 lines (1 media rule), section map refreshed

Listed every `transition` / `animation` in the template and checked whether its duration
goes through `--s24-motion` / `--s24-slide`, the two tokens the
`@media (prefers-reduced-motion: reduce)` block (~197) zeroes.

- **All transitions are tokenised.** About 40 use `var(--s24-motion)` and 8 use
  `var(--s24-slide)` (drawer reflow ~317/348/556/594/645, search-row expander
  ~2966–2988). Both tokens drop to 0s under reduced motion. None has a literal duration.
- **One escape: the TUI loader.** `tp-yt-paper-spinner(-lite)::after` runs
  `animation: s24-blink 0.9s steps(1) infinite` (~1960). The duration is literal, so the
  `:root` token switch couldn't reach it. Added a scoped
  `@media (prefers-reduced-motion: reduce) {{ … {{ animation: none; }} }}` right after the rule.
  It sits next to the spinner instead of in the ~197 block because the spinner rule comes later
  in source order at equal specificity and would win over it. With `animation: none` the
  `█` stays visible (opacity defaults to 1), so reduced-motion users still see a steady
  loader. The blink is ~1.1 Hz, under the 3 Hz flash threshold either way, so this is a comfort
  fix, not a safety one.
- Not in scope: YouTube's own animations (spinner layers are already `opacity: 0`;
  ripples, skeleton shimmer) aren't touched by the theme.
- **Needs live check (low risk):** with OS "reduce motion" on, a loading spinner should show
  a steady hot-colour block, not a blinking one.

`build.py --check` OK; tinycss2 pass: 461 rules, 0 parse errors (+1 rule). Ran
`tools/section-map.py` because §9 onward shifted by +5 lines.

## 22. z-index inventory: report only, no changes

There are 19 `z-index` declarations. Line numbers are post-item-21.

| z | where | selector (short) | position |
|---|---|---|---|
| 3001 | ~3904 | `ytd-app:has(tp-yt-app-drawer[opened])::before` (drawer art, `pointer-events:none`) | fixed |
| 3000 | ~1288 | `tp-yt-app-drawer` (z-index only, by design: position breaks its slide) | YT's |
| 2400 | ~502 | `ytd-mini-guide-renderer` rail | YT's (fixed) |
| 2360 | ~520 | `ytd-popup-container` | YT's |
| 2350 | ~519 | `ytd-app #masthead-container` (search suggestions live inside) | YT's (fixed) |
| 2310 | ~644 | `[ panel ]` labels, `ytd-browse/ytd-watch-flexy::before` | fixed |
| 2300 | ~347 | chip-bar box `#chips-wrapper` | fixed |
| 61 | ~1587, ~3070, ~3079 | lockup metadata strip; search-row `#menu`; search expander buttons | relative / absolute |
| 60 | ~1419, 1489, 1501, 1524, 3153, 3527 | card / row ring `::after` overlays (rich-item, lockup ×2, grid family, search/browse rows, playlist rows) | absolute |
| 5 | ~3121 | search `#secondary` | absolute |
| 1 | ~1063, ~3948 | sidebar link hover/focus; watch action-bar button hover/focus | relative |

Findings:

- **The chrome band is ordered and documented.** Chip box 2300 < panel labels 2310 <
  masthead 2350 < popups 2360 < rail 2400 < drawer 3000 < drawer art 3001. That matches
  the stacking comment at ~517 and the drawer comment at ~1282. There are no ties in this
  band, and every element in it is fixed-positioned, so each one makes its own stacking
  context at root level.
- **The 60/61 ties are deliberate and non-overlapping.** All the 60s are ring overlays on
  sibling cards (no two rings overlap). 61 is the "lift above the ring" layer for the
  metadata strip and search-row controls, which keeps them clickable over the ring. The
  ring-vs-video-preview problem (~1836) is a stacking-*context* issue, not a value issue,
  and the existing comment already explains it.
- The 1s are local lifts inside a `position: relative` parent. They can't escape.
- **Needs live check (low risk):** the popup layer (2360) sits *under* the rail (2400) on
  purpose. A `⋮` menu or tooltip anchored to a card in the leftmost column, if it opens
  leftwards, could slide under the 73px rail. The same goes for dialogs (they live in
  `ytd-popup-container`) while the guide drawer (3000) is open. Neither case was reported,
  so nothing changed.
- Inconsistency, not changed: 2310 (labels) and 3001 (drawer art) are the only band values
  without `!important`. Both sit on theme-owned pseudo-elements that YouTube never styles,
  so the missing `!important` is harmless.

### Run 4 summary

Items 20–22 are done (3 commits). The only template change is a 5-line
`prefers-reduced-motion` rule that stops the TUI loader's blink (plus a section-map
refresh). The property/value lint came back clean. The z-index layering is coherent and
documented. New live checks (both low risk): the steady loader under OS reduce-motion,
and whether leftmost-column card menus can slide under the rail.

---

## Run 5 (2026-11-01, ~06:00): items 23–25 added and done

All 22 items were already ticked, so three new static items went on the end of the backlog.

## 23. `:has()` cost audit: report only, no changes

There are 62 `:has(` occurrences. I grouped them by the compound they hang off, because
that compound is what the browser re-checks when something inside it changes.

- **Root-anchored (2):**
  - `html:not(:has(ytd-browse:not([hidden]) ytd-feed-filter-chip-bar-renderer #chips-wrapper))`
    (~321). This is the only `:has` on `<html>`, and its argument is a 3-step descendant chain.
    Chromium and Firefox (121+) narrow `:has` invalidation by the tag, id and attribute names
    in the argument. So this one re-runs only when a `ytd-browse` toggles `[hidden]` or a
    chip bar / `#chips-wrapper` is inserted or removed, which is page navigation, not scroll.
    Acceptable. It's load-bearing (it closes the masthead box on chip-less pages), so it stays.
  - `ytd-app:has(tp-yt-app-drawer[opened] #contentContainer:hover)::before` (~3907, drawer
    art border). This is the only **hover-driven** `:has` on the app root. Every pointer
    enter/leave over the open drawer re-matches `ytd-app`. The subject is a pseudo with only
    `border-color`, so the restyle is small, but it is the most expensive-*shaped* selector in
    the file. **Needs live check:** DevTools › Performance, hover over the open drawer, and
    look at "Recalculate Style" cost. There's no `:has`-free rewrite, because the
    art lives on `ytd-app::before`, outside the drawer.
- **`ytd-app:has(ytd-mini-guide-renderer:not([hidden]))` (3) and
  `ytd-app:has(tp-yt-app-drawer[opened])` (8):** these key off a single attribute toggle.
  Several have descendant tails (`… ytd-watch-flexy #columns`, `… #chips-wrapper`), so a
  toggle invalidates a subtree, but only on rail show/hide or drawer open/close. Fine.
- **Page-level:** `ytd-browse:not(:has(ytd-tabbed-page-header))` (×4, ~1092–1112). These re-run
  only when a tabbed header is inserted or removed. Fine.
- **Card-level, broad argument:** the nested-card ring kill (~1555–1571), where
  `:is(11 card types):has(:is(the same 11))::after`. It's evaluated per card subtree, so every
  infinite-scroll batch runs it on the new cards. It's the costliest per-card selector, but
  the comment above it documents it as load-bearing (no double rings). It stays.
- **Focus twins (~45):** `X:has(:focus-visible)` on rows, buttons and cards. Focus moves
  invalidate only the focused element's ancestor chain, so these are cheap and have nothing to act on.

Nothing changed. No `:has()` sits on `body` or `ytd-page-manager`, and no argument is a
bare universal (`:has(*)`).

## 24. Magic-number audit: 1 line tokenised, rest listed

I scanned every px literal outside the token block against the distinctive token values:
rail 73, drawer 240, bar 56, head 58, top 70, inset 85, push 252, chip 36, next-w 204,
searchthumb 360, strip-open 260, pad 16, and gap 12. (1px/2px border and ring widths
were already done in item 3.)

- **Changed (value-preserving):** `ytd-search :is(… ytd-thumbnail, … ytd-playlist-thumbnail)`
  `max-width: 360px` became `var(--s24-searchthumb)` (~2841). The token's own comment says
  "search-row thumbnail width", and the video-row arm of this rule is already pinned
  to the token at ~2881. So the playlist-row arm now follows the knob too. The token is
  defined once, in `:root`, and no flavour or media block overrides it.
- **No literal copies** of 73/58/70/85/252/204 exist. Rail, head, top, inset and push are
  token-only, as they should be.
- **Same number, different meaning (left alone):**
  - `min-width: 240px` on search thumbnails (~2842) is a thumbnail floor. It isn't the drawer width.
  - `max-width: 260px` on the channel-search `#form` (~2757) has nothing to do with
    `--s24-strip-open`.
  - `36px` logo glyph (~3855) is not the chip height. `min-width: 56px` on watch action
    buttons (~3943) is not the bar height.
  - `16px` paddings in the search/settings rows (~3298–3383) are row-internal, not `--s24-pad`.
- **Owner call (not changed):** the `12px` literals could be `--s24-gap`, but none of them
  provably means "gap". They are the chip-arrow margins (~384/385), the watch-metadata and
  comment paddings (~1984, 2015/2016), and the search expander `padding-top` (~2913). Note
  that the responsive block (~680) drops `--s24-gap` to 8px and `--s24-pad` to 12px. If these
  12px values should shrink with it, they need a token. Tokenising them would change the
  narrow-viewport layout, which is a design decision, so they're left as they are.

`build.py --check` OK. Line counts are unchanged, so the section map is still accurate.

## 25. Comment hygiene: +2 comment lines in §14, section map refreshed

- **TODO/FIXME/XXX/HACK markers:** none.
- **Commented-out CSS:** none. No comment block contains a `selector {{ prop: value; }}` or
  bare `prop: value;` line.
- **Typos:** hunspell/aspell have no English dictionary installed on this machine, so I ran a
  doubled-word scan and a common-misspelling list over every comment instead. Both came
  back clean. A real spell-check pass would need `hunspell-en_us` or `aspell-en` installed.
- **Version-stamp comments (13):** the history notes at ~14/21 (dropped domains), ~1358,
  ~1382, ~1468, ~1851–1859 (ring/preview history), ~2920, ~2993, ~3126 and ~3951. Every one
  of them records *why not* to retry something ("2.5.0/2.5.1 broke feed cards by…",
  "chased across 2.6.46-2.6.48 against a stale Stylus cache"). That's the
  "measure, don't guess" record DEVELOPING.md › Debugging relies on, so all of them stay.
  None is pure changelog noise.
- **Fixed: §14 header didn't say it was inert.** The file header (~14) says
  music.youtube.com was unmatched in 2.6.64 and that §14 "is inert", but the §14 box itself
  (~3593) and the section map both read as if YT Music were themed. I added 2 lines to the
  §14 header: "INERT since 2.6.64 … kept as the starting point, not shipped." This is comment-only.
  `tools/section-map.py` refreshed §14/§15 (+2 lines). The map label still says
  "(music.youtube.com)" because it comes from the header title line, which I left alone.
- Noted earlier (item 19) and still open: the stale specificity numbers in the player comment
  at ~2252. That's an owner call.

`build.py --check` OK, `section-map.py --check` OK.

### Run 5 summary

Items 23–25 are done (3 commits). Template changes: one value-preserving tokenisation
(`max-width: var(--s24-searchthumb)` on search playlist thumbnails) and a 2-line "inert"
note in the §14 header. The `:has()` audit found only one expensive-shaped selector, the
hover-driven drawer-art border on `ytd-app`. It needs a live Performance check, and the
other 61 are fine. New owner call: whether the 12px paddings and margins should track
`--s24-gap` (which drops to 8px under the responsive breakpoint).

---

## Run 6 (2026-11-01, ~07:00): items 26–28 added and done

All of 1–25 were ticked, so I added three static items. Process note: running
`tools/build.py --help` is NOT a dry run. It ignores unknown flags and rewrote
`dist/youtube-pywal.snapshot.user.css`. I restored that file with `git checkout`
straight away, so nothing in `dist/` changed. Owner call: should build.py reject
unknown arguments?

## 26. Shorthand-reset audit: clean, no changes

I parsed all 476 leaf rule blocks (1411 declarations) and looked for a shorthand
(`background`, `border*`, `margin`, `padding`, `inset`, `font`, `transition`,
`outline`, `animation`, `flex`, `border-radius`, `overflow`, `gap`, `mask`,
`list-style`, `text-decoration`, `place-items`, `columns`) declared after one of its
own longhands in the same block. **There are 0 hits.** 61 blocks have the safe
order (shorthand first, then longhand override). No `all:` resets anywhere.
Not covered: resets across separate rules with the same selector, where the
cascade decides by specificity and order. Item 2 already covered those.

## 27. `var()` fallback drift: clean, no changes

Only 2 `var()` calls in the template take a fallback, outside the `--yt-spec-*` family.
Neither token is defined in §1, and both fallbacks are deliberate:
- `content: var(--s24-label, "")` (631). The per-page `--s24-label` values are set at
  647–657. The empty fallback covers a page subtype with no label. Correct.
- `color: var(--yt-next-ink, var(--yt-text))` (2540). videotint.user.js sets
  `--yt-next-ink` inline. The rule only matches `[data-s24-tint]`, and the script sets
  that in the same tick as both custom properties (`tintNextTooltip`). `clearTint` removes
  all three together. The contract is consistent.
`--yt-next-tint` (2539) has no fallback, but it can't be unset while the selector
matches, so it needs no fallback.

## 28. Firefox-prefix audit: report only, no changes

The only `-moz-` in the file is `@-moz-document`, which Stylus requires. There are no
`-ms-` properties and no prefixed values (`-webkit-box`, `-moz-fit-content`, prefixed
gradients).
- `-webkit-mask-*` ×4 (§15, 3862–3865): the unprefixed `mask-*` twins sit in the
  same block. Fine.
- `-webkit-text-fill-color` ×5 (866, 1214, 2763, 2810, 3746): this property has no
  unprefixed form, and Firefox supports it with the prefix. Each one copies the
  `color` next to it, so it does its job of beating YouTube's own fill-color on inputs
  and titles. Fine. (3746 is in inert §14.)
- **Needs live check: scrollbars (278–284).** `* {{ scrollbar-color; scrollbar-width }}`
  covers Firefox. But Chromium 121+ ignores `::-webkit-scrollbar*` on any element that
  has a standard `scrollbar-color`/`scrollbar-width`, and `*` gives that to every element.
  So in a Chromium browser the 5 webkit rules, including the `:hover` → `--yt-hot` thumb,
  are probably dead. Firefox is unaffected because it never read them. Owner call:
  1. Keep them for old Chromium.
  2. Drop them.
  3. Wrap the standard pair in `@supports not selector(::-webkit-scrollbar)` so
     Chromium keeps the hover-hot thumb.
  I left the rules as they are.

### Run 6 summary

Items 26–28 are done (3 commits). There are **no template changes** this run, and
`build.py --check` passes. New owner calls:
1. Chromium probably ignores the `::-webkit-scrollbar` rules, because the
   `* {{ scrollbar-color }}` rule is there (item 28).
2. `build.py` treats any argument other than `--check` as "write dist" (run 6 note).
