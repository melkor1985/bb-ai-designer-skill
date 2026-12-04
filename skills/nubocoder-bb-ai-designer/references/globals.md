# Site defaults from a design

For a new site whose look is the design: write the design's defaults to BB (Global Styles, global colors, Global Settings, fonts) before the page. The site then matches the design wherever someone adds content by hand, and the IR gets much shorter. It changes the whole site, so the plugin never writes it by itself: it becomes a **proposal** the admin applies in wp-admin.

```
nbai globals design.html                  # → globals.json (a proposal; nothing is written)
# review it against the digest, fix what's wrong, then, after the user's yes:
nbai write-globals globals.json --dry-run   # what would change
nbai write-globals globals.json             # → proposal id + link; nothing written yet
nbai proposal <id>                          # after the user says they applied it
```
Tell the user: "open <link>, check the list and click Apply. The fonts box downloads the design's Google Fonts to your
site (off by default; without it the text shows a fallback font until you add them)". Recommend ticking it when the
design uses Google Fonts. Build the templates while you wait; measure only after it is applied (the page depends on it).
The previous defaults are kept: `nbai api POST /globals/restore` makes a proposal that puts them back.

## Format

```json
{ "text":     { "font": { "family": "Inter", "weight": "400", "size": "17px", "line_height": 1.7 }, "color": "#2D3142" },
  "headings": { "font": { "family": "Georgia", "weight": "700" }, "color": "#1B4332" },
  "h1":       { "font": { "size": "52px", "line_height": 1.1 } },  "h1@sm": { "font": { "size": "36px" } },
  "link":     { "color": "#2D6A4F", "hover_color": "#40916C", "font": { "decoration": "underline" } },
  "button":   { "bg": "#E76F51", "hover_bg": "#C8553D", "color": "#FFFFFF", "font": { … }, "padding": "14 30", "radius": "6px", "border": "none" },
  "layout":   { "row_width": "full", "content": "fixed", "content_width": "1040px", "row_padding": "64px 40px", "module_margin": "0 0 16px 0" },
  "layout@sm": { "row_padding": "40px 20px" },
  "palette":  { "Forest": "#1B4332", "Coral": "#E76F51" },
  "fonts":    [ "https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,700" ] }
```
`@lg/@md/@sm` per group (fonts, padding, margins; colors are desktop only). Fluid heading sizes in the design (`clamp()`, `vw`): the proposal holds one width's value; set the design's maximum as the base and the value at 1195 as `@lg` (and at 992 as `@md` if it differs), or the headings stay small on wide screens. `--replace` resets the named groups first; without it the file merges over what's set.

## Review before writing

`--from-design` reads the design's base CSS rules (`body`/`p`, `a`, `hN`) and its most common styles; it's a proposal. Check against the extraction:
- `text`, `link`, `h1…h6`: the base rules, not a styled section's (white text on dark bands is never a default).
- `button`: the design's main button (`.btn`-like). Two kinds (a filled primary and an outline secondary; the proposal warns "covers only N% of buttons"): the default is the filled one of the main calls to action, and every outline button gets its own `style`.
- `layout`: content width without its padding; that padding is the rows' side padding, also at `@sm`.
- `palette`: a label that already exists on the site with another value stops the write (`--update-palette` would recolor the whole site): rename it in the file (e.g. "Ink" → "Ink Dark") unless the user wants the site's color changed.
- Font smoothing: if the design's `body` has `-webkit-font-smoothing: antialiased`, the site needs it too (text looks heavier without it on Macs): `nbai css add nbai-site-base` with `body { -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }` (the only section that may style `body`/`html`; `references/css.md`).
- `fonts`: keep the design's css2 URLs: they install variable fonts with every axis (optical size), which BB's own Google loading drops.

## Then, in the IR

Leave out what the defaults give: text and heading fonts/colors, button style, module margins outside boxes, row padding and width, and the page `base`. Keep what differs (a white heading on a dark band, a bigger hero title, backgrounds, grids). Inside a box, spacing is the box `gap`. A whole landing page on such a site is often 2–3 KB of IR.
