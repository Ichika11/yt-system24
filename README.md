<img src="assets/banner.png" alt="yt-system24">

# yt-system24

a tui-style youtube theme, themeable from your wallpaper. inspired by
[refact0r's system24](https://github.com/refact0r/system24) for discord.

covers `youtube.com`

## install

1. install [stylus](https://addons.mozilla.org/firefox/addon/styl-us/) —
   firefox or chrome
2. open a flavour link below. it's a raw `.user.css`, so stylus intercepts it
   and shows an install page — click **install style**
3. if stylus doesn't offer (some browsers open the file as plain text instead),
   select all, copy, then in stylus: **write new style** → paste → save

the two files in `userscripts/` are optional and go in tampermonkey or
violentmonkey. the stylesheet works without them, but hover previews behave
better with `yt-panel-scroll-sync` installed.

## flavours

click a name to open its install page, or an image to view it full size.

| [catppuccin mocha](https://raw.githubusercontent.com/Ichika11/yt-system24/main/dist/flavours/catppuccin-mocha.user.css) | [catppuccin latte](https://raw.githubusercontent.com/Ichika11/yt-system24/main/dist/flavours/catppuccin-latte.user.css) | [tokyo night](https://raw.githubusercontent.com/Ichika11/yt-system24/main/dist/flavours/tokyo-night.user.css) |
|:--|:--|:--|
| [![](assets/flavours/catppuccin-mocha.png)](assets/flavours/catppuccin-mocha.png) | [![](assets/flavours/catppuccin-latte.png)](assets/flavours/catppuccin-latte.png) | [![](assets/flavours/tokyo-night.png)](assets/flavours/tokyo-night.png) |
| [**gruvbox dark**](https://raw.githubusercontent.com/Ichika11/yt-system24/main/dist/flavours/gruvbox-dark.user.css) | [**gruvbox light**](https://raw.githubusercontent.com/Ichika11/yt-system24/main/dist/flavours/gruvbox-light.user.css) | [**nord**](https://raw.githubusercontent.com/Ichika11/yt-system24/main/dist/flavours/nord.user.css) |
| [![](assets/flavours/gruvbox-dark.png)](assets/flavours/gruvbox-dark.png) | [![](assets/flavours/gruvbox-light.png)](assets/flavours/gruvbox-light.png) | [![](assets/flavours/nord.png)](assets/flavours/nord.png) |
| [**dracula**](https://raw.githubusercontent.com/Ichika11/yt-system24/main/dist/flavours/dracula.user.css) | [**rosé pine**](https://raw.githubusercontent.com/Ichika11/yt-system24/main/dist/flavours/rose-pine.user.css) | |
| [![](assets/flavours/dracula.png)](assets/flavours/dracula.png) | [![](assets/flavours/rose-pine.png)](assets/flavours/rose-pine.png) | |

previews are drawn from each palette rather than screenshotted, so they always
match what ships.

## your own colours

edit the `:root` block at the top of any flavour, in stylus:

```css
--yt-bg:    #1a1b26;   /* page background         */
--yt-panel: #16161e;   /* panels, raised surfaces */
--yt-hot:   #7aa2f7;   /* accent, hover rings     */
--yt-text:  #c0caf5;
```

border weights, ring thickness, panel padding, motion and the `[ panel ]`
labels are all `--s24-*` tokens in the same block.

## with pywal

`templates/youtube.user.css` is a pywal template. it reads six keys out of
`~/.cache/wal/colors.json` and doesn't care what wrote them — pywal's own
extraction, a preset, or an external scheme generator:

```bash
cp templates/youtube.user.css ~/.config/wal/templates/
wal -i ~/Pictures/wallpaper.jpg
wl-copy < ~/.cache/wal/youtube.user.css    # macos: pbcopy · x11: xclip -sel clip
```

then paste into a new stylus style.

**don't install the pywal build from a url.** it carries an `@updateURL`, so
stylus would auto-update over your palette. let pywal be what updates that
copy.

there's no light/dark switch and nothing reads your system theme — light mode
just means light colours.

### windows

pywal runs on windows too, and stylus live-reloads a userstyle installed from a
`file://` url — so wallpaper-driven theming works there, it just needs
something to notice the wallpaper changed:

```powershell
git clone https://github.com/Ichika11/yt-system24
cd yt-system24

pip install pywal
mkdir -Force $env:USERPROFILE\.config\wal\templates
copy templates\youtube.user.css $env:USERPROFILE\.config\wal\templates\

powershell -ExecutionPolicy Bypass -File tools\windows-wal-watch.ps1
```

with imagemagick installed you can drop the pure-python backend and use
pywal's default, which is better at picking colours:

```powershell
powershell -ExecutionPolicy Bypass -File tools\windows-wal-watch.ps1 -Backend wal
```
(without imagemagick: `pip install colorthief` first, and leave the default)

the script polls the registry key explorer writes on a wallpaper change,
re-runs pywal, and copies the result to a fixed path. install *that* path in
stylus as a `file://` url and grant stylus local-file access
(`about:addons` → stylus → permissions) — it then reloads on every wallpaper
change with nothing else to run.

that permission is the whole trick. stylus keeps styles in the browser's own
database, not as files, so pywal writing a stylesheet normally changes nothing
— unlike a bar or a terminal, which read their config off disk. a style
*installed from* a `file://` url is the one case stylus polls a real file.

> **untested.** written on linux, never run on windows. if you try it, please
> open an issue either way — working or not, the result is worth recording.

## docs

[developing.md](docs/DEVELOPING.md) — editing the template, the build scripts,
and the debugging traps this theme has already fallen into.

## licence

MIT. with thanks to [refact0r/system24](https://github.com/refact0r/system24).
