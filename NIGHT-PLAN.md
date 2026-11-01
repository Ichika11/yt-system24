# Night plan — 2026-11-01

Unattended work on branch `night` in `~/yt-system24-night` (a git worktree).
The live theme (`~/yt-system24`, branch `main`) is NOT touched — owner reviews
`git diff main..night` in the morning and merges what they like.

## Rules for every run

- Work ONLY in `~/yt-system24-night`. Never edit `~/yt-system24`, `~/.config`, or `~/.cache`.
- Never edit `@version` (the live auto-build bumps it on merge).
- Template = `templates/youtube.user.css`. Every literal brace doubled `{{ }}`.
- After every edit: `python3 tools/build.py --check` must print OK. If it fails, fix or revert.
- No live browser is available — static analysis only. Be conservative: when unsure whether a
  rule is dead or load-bearing, LEAVE IT and list it in the report instead.
- Settled design decisions (don't change): search box and video container get NO ring;
  structural chrome quiet, interactive elements ringed.
- Commit after each item: `git commit -am "night: <item>"` (git add new files first).
- Log each item in `NIGHT-REPORT.md`: what changed, line counts, what needs a live check.
- Take the first unchecked item, finish it, tick it here (`[x]`), commit, then take the next.
  Stop after ~45 min of work or when every item is ticked.

## Backlog (in order)

- [x] 1. Light-mode audit: find hardcoded dark literals (#000, #0f0f0f, #111…, rgba(0,0,0,…)),
       dark-only scrims/overlays, `filter: invert()` / `mix-blend-mode` hacks, and
       `--yt-on-accent` / `--yt-hover-fill` derivations that assume a dark bg. Replace with
       tokens where safe; list the rest.
- [x] 2. Prune pass A: exact-duplicate rules and selectors declared more than once with
       identical or fully-overridden declarations. Merge/remove only provably dead ones.
- [x] 3. Prune pass B: unify ring/border widths (2px vs 3px stragglers) onto
       `--s24-hair` / `--s24-ring` tokens.
- [x] 4. Keyboard `:focus-visible`: re-assert visible focus rings in the bell / mic / volume
       "nuke zones" and anywhere outline is killed without a :focus-visible replacement.
- [x] 5. Lockup audit (static): list every `ytd-video-renderer` / `ytd-rich-item-renderer` /
       `ytd-compact-video-renderer` / `ytd-grid-video-renderer` rule with no
       `yt-lockup-view-model` equivalent; add equivalents where the mapping is clear.
- [x] 6. Class-name rot: find dashed-BEM YouTube classes (`yt-spec-*__*`, `--` modifiers) that
       now have camelCase versions; add `[class*="..."]` fallbacks next to them.
- [x] 7. Section map: add/refresh a table-of-contents comment at the top of the template
       listing every section with its line range.
- [x] 8. Docs: update `README.md` / `docs/DEVELOPING.md` "Known open" with tonight's findings.
- [x] 9. Userscripts: lint `userscripts/*.js` (node --check), fix obvious bugs, note risks.
- [x] 10. Publish prep checklist: confirm license, credit to refact0r's system24,
       @homepageURL/@updateURL handling in build.py, flavours build cleanly.
- [x] 11. Contrast check (static): WCAG ratios of the token pairs the theme actually paints
       (text/bg, text/panel, muted/bg, hot/bg, hot/panel, bg-on-hot, alert badge) for all 8
       flavours. Report failures; no palette changes.
- [x] 12. Dead-token hunt: custom properties defined but never read, and read but never
       defined (outside YouTube's own --yt-spec-* family).
- [x] 13. Hover/focus consistency: list `:hover` rules on interactive elements that have no
       `:focus-visible` / `:has(:focus-visible)` twin. Report-only unless the twin is trivial.
- [x] 14. Case-sensitivity audit: `[class*=…]` / `[class^=…]` attribute selectors whose
       camelCase YouTube class name is written with a capital first letter (the
       `ShortsLockupViewModel` trap in DEVELOPING.md › Debugging). Fix provable ones.
- [x] 15. Wrapper `:focus-visible` audit: `ytd-*-renderer:focus-visible`,
       `yt-icon-button:focus-visible` etc. that can never match (host never takes focus).
       Rewrite as `HOST:has(:focus-visible)` where the intent is unambiguous; list the rest.
- [x] 16. `position … !important` audit: list every `position` declared `!important` on an
       element YouTube may move at runtime (Debugging trap). Report only.
- [x] 17. Duplicate-property audit: the same property declared twice inside one rule block
       (the earlier one is dead unless it is a deliberate fallback with a different value).
       Remove exact duplicates only; list differing-value pairs.
- [x] 18. Selector-list poisoning: comma lists where one selector Firefox can't parse
       (`::-webkit-*`, `:host`, unknown pseudo) would drop the whole rule. Report; split
       only where the intent is unambiguous.
- [x] 19. Stale cross-references in comments: `§N` / "see …" / `~line` pointers that no
       longer point at the right section. Fix the comment text only.
- [x] 20. Property/value lint: unknown or misspelled property names, invalid keywords/units,
       parser errors inside declaration blocks, animation names without `@keyframes`.
       Fix provable typos only.
- [x] 21. Reduced-motion audit: every `transition` / `animation` whose duration doesn't go
       through `--s24-motion` / `--s24-slide` (so the `prefers-reduced-motion` block can't
       reach it). Route through the media block where trivially safe; list the rest.
- [x] 22. z-index inventory: table of every `z-index` with its selector and stacking
       context; flag ties between overlapping layers. Report only.
- [x] 23. `:has()` cost audit: list `:has()` selectors anchored high in the tree (`ytd-app`,
       `html`, `body`, `ytd-page-manager`) with descendant-wide arguments, which force
       re-evaluation on every DOM mutation. Report only.
- [x] 24. Magic-number audit: px literals that repeat a value already held by a token
       (rail width, masthead height, `--s24-hair`/`--s24-ring`, gaps). Report; tokenise only
       exact, same-meaning matches.
- [x] 25. Comment hygiene: TODO/FIXME/XXX markers, commented-out CSS, and version-stamp
       comments (`(2.6.x)`) that only record history. Report; fix typos in comments only.
- [x] 26. Shorthand-reset audit: within one rule block, a shorthand (`background`, `border`,
       `margin`, `padding`, `inset`, `font`, `transition`, `outline`…) declared AFTER one of its
       own longhands silently resets it. Fix only when the order is provably accidental; list rest.
- [x] 27. `var()` fallback drift: `var(--token, fallback)` whose fallback differs from the
       token's value in §1 TOKENS (stale fallbacks mislead readers). Report; fix only exact
       stale copies where the token is always defined.
- [ ] 28. Firefox-prefix audit: `-webkit-*` properties with no unprefixed twin that Firefox
       needs (or vice versa), and `-moz-*` properties Firefox has since dropped. Report only.
