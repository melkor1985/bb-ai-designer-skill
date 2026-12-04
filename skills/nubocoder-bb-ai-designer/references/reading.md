# Reading a design and checking the result

## The design's files

The design is a local folder with an `.html` file (Claude Design export, a hand-written page, a converted Figma file, a page saved with "Save as"/SingleFile). Images and stylesheets next to it are served with it. A live URL on another site can't be measured from here: ask the user for a saved copy.

## Extract (the digest)

```
nbai digest design.html > digest.txt          # --width 1195 --phone 400 by default
```
One file, short enough to read whole (the exam design, ~9,600px tall: ~370 lines). It holds:
- `palette`: the design's `:root` colors; colors everywhere else use these names (`ocean`), else hex (`#ffffff/0.78` = alpha).
- `text styles`: T1, T2… = `family weight size/line-height-ratio [ls …] [uppercase] color`, most used first. A text line says `T7` instead of its font.
- `tree`: one line per element that has a look of its own: `tag#id.firstclass [x,y,w,h]` then only what is set: `inline` (it flows in its parent's line of text: write it inside the parent's rich-text, e.g. `<p>on Toptal <a style="display:inline-block;margin-top:6px">Verify</a></p>`, not as a module of its own; it goes beside the text when the line has room, as on a phone's wider column), `pad`, `mar`, `bg`, `bgimg`, `radius`, `border` (as the IR's `border`: `0 0 1px 0 solid #hex` when not all sides), `shadow`, `flex=direction,justify,align,gap`, `grid=3×358px,gap 24px`, `maxw`, `pos`, `transform` (as rotate/scale/translate), `clip`, `opacity`, `anim` (`loop` = infinite: no BB equivalent), `before`/`after` (pseudo-content), `wrap=balance`, `align`, `src`, `href`, `icon`, `svg <color>` (inline SVG icon; its size is the box). Plain wrappers and SVG insides are left out.
- `×N more like it at [x,y] …: "texts" | "texts"`: siblings with the same structure and look (cards, list items): the first is printed in full, the rest only by position and texts.
- `@sm{…}`: what changes at 400px on that element (another text style, padding, margin, flex/grid, `hidden`); `phone only:` lists texts shown only on phones. No `@sm` = same as desktop.

Images: the digest lists the ones the page shows (`src=`); a file in the design's folder that no element uses is not part of the design.

`--phone <px>` sets the phone width (`0`: none). Texts are cut at 80 characters (`…`): for the full copy of the content you write, run `nbai extract design.html --root "<section>" --text 0` (`--text N` on `digest` and `extract`; `0` = no cut) on that section only. `nbai extract design.html --root "<selector>"` dumps one section element by element, for a detail the digest doesn't answer; don't read the design's raw HTML/CSS.

## Map structure

| In the design | In BB |
|---|---|
| Full-width band with its own background | row, `width: full` |
| Centered container (`max-width: 1180px; padding: 0 32px`) | `content_width` = the width **inside** its padding (border-box: 1180 − 64 = `1116`; content-box: `1180`); its side padding is the row's side padding (`32`), which BB adds outside `content_width` |
| Side by side blocks | columns (width % = block / container), or a `box` with `layout: grid`/flex + `gap` for equal cards or a flex row |
| `align-items: center` between blocks | column `valign: center` |
| Content above a grid in the same section | `groups: [[title col], [col, col, col]]`, or a box inside one column |
| h1–h6 · paragraphs, lists, inline links · link styled as a button · `<img>` · icon glyph or small inline SVG · `<hr>` | `heading` + `tag` · `rich-text` (HTML) · `button` · `photo` · `icon` (`fas fa-…`, nearest Font Awesome) · `separator` |
| Two things at opposite ends | box `justify: space-between`, or two columns with the second `align: right` |
| Tabs, FAQ, one-at-a-time slider, lightbox gallery, pricing | the BB module (`tabs`, `accordion`, `testimonials`, `gallery`, `pricing-table`) with a preset (`components.md`, "Presets"). A static card grid or a gallery with fixed columns: boxes (`photo` items with `link_type: lightbox`) |
| Nav, footer link columns | the user's WordPress menus (intake): `menu` modules styled to the design (ir.md, "Menu"); the same menu may serve several places. None given: the look with links/buttons, and tell the user to swap in BB's Menu module |
| Anything else | a style key, then a class + the design CSS file (`css.md`), then `html` module (last resort) |

## Normalize values

- `rgb(17, 24, 39)` → `#111827`; keep `rgba()` when alpha < 1.
- Px as numbers. One unit per padding/margin (convert em × font size). Radius and border width are px only.
- Line height → ratio (`61.6px / 56px` = 1.1); `normal` → the font's own (a one-line text's height ÷ its size: ≈1.2 most sans, ≈1.4 Young Serif, ≈1.3 mono), not always 1.2.
- Fluid sizes (`clamp(42px, 5.6vw, 72px)`, `vw`): the digest gives the value at its width. Write the design's maximum as the base and the measured value at 1195 as `@lg` (≤1200), and the phone value at `@sm` (globals.md).
- First font family only. Google Fonts load by name; the design's own css2 URL goes in the globals `fonts` (keeps axes such as optical size: without them headings render 5–30% wider).
- Sizes from the extraction boxes, not from CSS values (`content-box` designs render larger than their `max-width`).
- Animations: `fadeInUp`/reveal sliding up → `fade-up`; `fadeIn` → `fade-in`; `slideIn*` → `slide-in-*`; `zoomIn` → `zoom-in`; staggered items: delay grows per item. BB plays them once, on scroll into view.

## Verify

The template is measured through its preview link (valid during the session), the design locally; the plugin pairs the two.
```
nbai compare design.html <template id> > cmp.txt; grep -n '^—' cmp.txt      # --width 1195,400 by default (one block per width; --max is per width)
```
Every text, button, image, icon, border and line, matched by content (texts) or position (the rest). Per width, a summary (`— 1195px: 277 ok, 1 off, 0 missing, 5 extra; max Δ 3px; height 9647 → 9647`), then the differences top to bottom with their y, at most 25 lines (`--max <n>`):
- `y1320 off  <text>: ink Δx+0 Δy+0 Δw+3 Δh+0; font … → …`: one element (box/ink deltas, font, color, background, radius, line). `a → b` = design → page: the design's value comes first.
- `y2188 off ×4 <first> … <last>: …`: several in a row wrong the same way (usually one cause: a style or a component).
- `y2400 moved ×37 <first> … <last>: only Δy, +12…+14 (…)`: right size, pushed down or up by something above; don't fix these. The bracket says where: `likely cause: y2380 <item>` (a line above that changed by about as much: fix it), or `a +19px jump between y941 and y1569` (nothing measured changed: a padding, margin or gap between those two y's, or a border/icon compare doesn't measure; read that part of the digest). The summary counts them: `174 off (153 only moved by a shift above)`.
Fix the biggest causes first: one wrong container width or padding shifts everything below it.

- `extra` for text the design draws with CSS pseudo-elements (quote marks, +/−, dots) is expected.
- Not measured: backgrounds, gradients, transforms, clip-paths, pseudo-content. When the numbers are good, check those with screenshots, **at most 4 in the whole run**, each cropped to a region (PIL): `nbai shot <template id> page.png --width 1195` and `nbai shot design.html design.png --width 1195`. `nbai shot <URL> out.png --height N` shoots a live page (the site's header/footer).
- **The theme's header and footer are not in the preview**: with a theme-built header/footer, `compare` shows every element shifted by the header height and the design's header/footer text as `missing`; ignore those. To measure them, save the live page and extract it: `curl -s <page URL> -o live.html; nbai extract live.html --root ".fl-page-header"` (and `.fl-page-footer`), then compare the numbers with the design's digest by hand. Shots stop at 16000px; at `--width 400` the image is 500px wide with the page in its left 400px (headless Chrome's minimum window).
