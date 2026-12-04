# IR reference

```
nbai api POST /validate '{"ir": …}'                          # or: nbai write page.ir.json --dry-run
nbai write page.ir.json --title "Home" --description "…"     # a new layout template; prints its id
nbai write page.ir.json --id <id>                            # rewrite a layout template this plugin built (backed up first); row/column/module templates and components: patch (references/patch.md)
nbai write header.ir.json --as row --title "Header"          # a section template (see components.md)
```
Only describe what differs from BB's defaults (and, on a site whose defaults came from the design, from those). Select settings take BB's stored value, not the editor's label (`"open_first": "1"`, not `"Yes"`; the error lists `value (label)`). Errors name the path: `rows[0].cols[1].items[2]: unknown setting "tagg" for heading (did you mean "tag"?)`.

## Shape

```json
{ "title": "Page title", "template": "tpl-no-header-footer.php",
  "palette": { "Brand": "#0f766e" },
  "base": { "font": { "family": "Inter", "weight": 400, "size": "16px", "line_height": 1.6 }, "color": "#1c1c1c" },
  "components": { },
  "rows": [
    { "style": { }, "style@sm": { },
      "cols": [ { "w": 60, "style": { }, "items": [
        { "type": "heading", "heading": "Hello", "tag": "h1", "style": { } },
        { "cols": [ { "items": [ ] }, { "items": [ ] } ] } ] } ] } ] }
```

| Key | Where | Meaning |
|---|---|---|
| `palette` | page | Global colors this page defines; `write` adds missing ones and stops if a label exists with another value (`--update-palette` changes it site-wide). Use them as `"@global:<label>"` |
| `base` | page | Body text font + color, written on every top-level row/box so BB's wrappers inherit it. Leave out when the site's defaults came from this design |
| `rows` | page | Sections top to bottom: rows, top-level boxes, or row-component instances |
| `cols` / `groups` | row | One column group / several stacked: `[[col, col], [col]]` |
| `w` | column | Width %; all or none (none = equal); sums to 100. Max 6 per group |
| `items` | column, box | Modules; `{ "cols": [...] }` nests columns (one level, max 4) |
| `type` | module | `heading`, `rich-text`, `photo`, `button`, `icon`, `separator`, `html`, `cta`, `callout`, `list`, `video`, `box`, `accordion`, `tabs`, `testimonials`, `gallery`, `pricing-table`, `button-group`, `icon-group`, `menu` |
| module keys | module | BB settings, flat (next to `style`, not inside it): `heading`, `tag`, `text` (HTML; an `html` module takes `html`, not `text`), `link`, `photo` (`"@image:<slug>"`), `icon` (`"fas fa-bolt"`; a button's icon too, with `icon_position: before|after`; its size: style `icon_size`), `link_type: lightbox` |
| `style`, `style@lg/@md/@sm` | any node | CSS-like styling; overrides at ≤1200 / ≤992 / ≤768px |
| `class` | row, column, module | CSS classes for the design CSS file (`nbai-…`, `references/css.md`). No `css` key: refused |
| style keys | any node | `hover`, `clip`, `order`, `push`, `grow`, `position`… in `style`: `references/css.md` |
| `style.show` | any node | in `style` only: `desktop` (hidden at 768px and below), `mobile` (only there), or a list of BB's devices `desktop, large, medium, mobile` |
| `style.animation` | any node | `"fade-up 0.8s 0.3s"`. Names: `fade-in/left/right/up/down`, `slide-in-*`, `zoom-in/left/right/up/down`, `bounce`, `bounce-in*`, `rotate-in`, `flip-vertical/horizontal`, `fancy-pulse`… Desktop `style` only |
| `settings` | any node | Raw BB settings (a module's keys: `nbai api GET /schema/<type>`), applied last. Escape hatch; e.g. an anchor for `#services` links: `"settings": { "id": "services" }` |
| `editable` | node in a component definition | The instance fields (components.md); refused outside a definition |

Interactive modules take their items flat: `tabs`/`accordion` `"items": [{"label","content"}]`, `testimonials` `"testimonials": [{"testimonial"}]`, `gallery` `"photos": ["@image:a"]`, `pricing-table` `"pricing_columns": [{"title","price","duration","button_text","button_url","extended_features": [{"description","icon","tooltip"}], "style": {…}}]`, `button-group` `"items"`, `icon-group` `"icons"`. Their IR style keys:

| Module | Style keys |
|---|---|
| tabs | `label_color`, `label_bg`, `active_color`, `active_bg`, `border_color`, `border_width` (BB draws folder tabs), `bg`, `label_font`, `label_padding`, `content_color`, `content_font`, `content_padding`; module key `layout: horizontal\|vertical` |
| accordion | `label_color`, `label_bg`, `label_font`, `label_padding`, `content_color`, `content_font`, `content_padding` (fonts without `color`: use the `_color` keys; `label_font` inherits the site's h3 letter-spacing and family: set both); `border` (each item's border, BB's `item_border`; lines between items: the `lines` preset). A `<details>` FAQ without +/−: a class (`nbai-c-faq`) and in the CSS file `.nbai-c-faq .fl-accordion-button-icon { display: none !important; } .nbai-c-faq .fl-accordion-content { margin-top: -12px; } .nbai-c-faq .fl-accordion-content p { margin: 0; }` (BB's 12px gap and paragraph margin); the `lines` preset also draws a line above the first item: `.nbai-c-faq .fl-accordion-item:first-child { border-top-width: 0 !important; }` when the design has lines only between and below |
| testimonials | `color`, `font`, `arrow_color`, `dot_color`; module keys `arrows`, `dots`, `auto_play`, `transition` (`horizontal\|fade`) |
| gallery | `spacing`, `radius`; module key `layout: collage\|grid` |
| pricing-table | `feature_color`, `feature_icon_color`, `feature_font`; per column `style` (above) |
| icon-group | `size`, `color`, `spacing`, `align` |
| contact-form | none: `style` takes `margin` only. Module keys (`nbai api GET /schema/contact-form`): `name_toggle`, `subject_toggle`, `email_toggle`, `phone_toggle` (`show`/`hide`; the message is always there), `*_placeholder`, `placeholder_labels`, `btn_text`, `btn_bg_color`, `btn_text_color`, `btn_width`, `label_typography`. Fixed fields only (name, subject, email, phone, message): no custom fields; style the inputs with a class and the CSS file (`.nbai-c-contact input, .nbai-c-contact textarea { … }`); say what's missing in the report |

BB's own inner spacing in these modules: the presets (`components.md`) replace it. A static card grid or swipe row is closer to a design as boxes.

## Style keys

Numbers without unit are px. Colors: `#hex`, `rgba()`, `transparent`, `"@global:<label>"` (also inside `border`, `shadow`, gradients).

| Key | Nodes | Value |
|---|---|---|
| `padding`, `margin` | all (padding: row, column, box, button, callout) | `"80 24"`, `"0 0 20 0"`, `32`. One unit per key |
| `bg` | row, column, box | color, `"linear-gradient(…)"`, or `{ "image": "@image:x" or URL, "size", "position", "repeat", "overlay", "color" }` |
| `bg`, `hover_bg` | button, icon, cta, callout | color |
| `color` | row, column (text inside), heading, rich-text, button, icon, separator, box | color |

A heading or rich-text takes only `margin`, `color`, `font`, `align` (+ style keys): no padding, background, border or radius. A chip, pill or badge = a box with those styles around the text. **Heading only for real titles** (BB allows h1–h6 only); labels, badges, data, prices, short lines → `rich-text` (`<p>`; `"p_margin": "0"` in its `style`), so the page's outline keeps only true headings. A heading's text keeps inline HTML: an accent word or a forced break is `"heading": "Build <span style=\"color:#e8604c\">faster</span><br>sites"`, no rich-text needed. Inline `style=""` takes hex colors (`@global:` works only in IR keys). A heading's font goes in `style.font`: CSS font rules lose to the site's heading style (pattern C).
| `link_color`, `hover_color`, `heading_color` | row, column | color |
| `link_color`, `link_hover_color` | rich-text | links inside the text (style keys: inside `style`) |
| `hover_color` | button, icon | color |
| `font` | heading, rich-text, button (h5/h6: always give `family`; the site defaults cover h1–h4) | `{ "family", "weight", "size": "48px", "line_height": 1.2, "letter_spacing": "1px", "align", "transform", "decoration", "style" }` (`family`: a Google Font, a font the site has, or a generic `monospace`/`serif`/`sans-serif`) |
| `align` | heading, rich-text, button, photo, icon, separator, callout, cta | `left` / `center` / `right` |
| `border`, `radius`, `shadow` | row, column, box, button, photo, cta, callout | `"1px solid #ddd"`, one side only `"0 0 1px 0 solid #ddd"` (widths in CSS order), `"none"`; `8` or `"8 8 0 0"` (px; ≥50% = circle/pill); `"0 4px 12px 0 rgba(0,0,0,.2)"` |
| `width` | row | `full` (background edge to edge) / `fixed` |
| `content_width` | row | `full`, `fixed`, or a max width `1140` |
| `min_height` | row, column | `"500px"`, `"100vh"` |
| `valign` | row, column | `top` / `center` / `bottom` (column: also equal heights) |
| `width` | button | `auto`, `full`, `"250px"` |
| `width` | photo, separator | `"300px"`, `"50%"` |
| `size` | icon | `28` |
| `height`, `style` | separator | `2`; `solid`/`dashed`/`dotted`/`double` |

## Box (flex/grid container)

A `box` holds modules in `items` (boxes nest; columns can't go inside a box). It can be a top-level entry in `rows` or an item.
```json
{ "type": "box", "style": { "layout": "grid", "columns": 3, "gap": 24 }, "style@sm": { "columns": 1, "gap": 16 },
  "items": [ { "type": "box", "style": { "direction": "column", "gap": 0, "padding": 32, "bg": "#f9fafb", "radius": 12 }, "items": [ … ] } ] }
```

| Box style | Value |
|---|---|
| `layout` | `flex` (default) / `grid` |
| `direction`, `wrap` | CSS values (a box is a row by default) |
| `gap` | `24` or `"24 16"` (row column, as CSS). Always set it (BB default 10). A grid keeps both; a flex box keeps one, its main axis's (the column gap of a row): a wrapping row with a different row gap: a class and `row-gap: 20px !important;` in the CSS file (inside `@media (max-width: 768px)` for phone only) |
| `justify`, `align` | CSS `justify-content` / `align-items` values |
| `columns`, `rows` | grid: a count or a track list (`"1fr 2fr"`) |
| `width`, `min_width`, `max_width`, `height`, `min_height`, `max_height` | lengths (boxes only: a heading or rich-text has no width keys; wrap it in a box with `max_width`) |
| `place` | `left` / `center` / `right` in its parent (instead of `margin: auto`) |
| `grid_col`, `grid_row` | in a grid parent: `"span 4"`, `"2 / span 3"`; responsive |
| `flex`, `child_flex` | `"1 1 0"` for the box / for all its children; also `none` (= `0 0 auto`) and `auto` (= `1 1 auto`) |
| `link` | **node key**, next to `style` (not inside it): the whole box links somewhere. `editable` too |

## Menu (a WordPress menu)

`{ "type": "menu", "menu": "<slug from env menus>", "style": { … } }`: BB's Menu module on the user's menu; its items, order and submenus come from WordPress (the user edits them in Appearance → Menus). Map the design's nav/link list to it:

| Key | Value |
|---|---|
| `layout` | `horizontal` (nav) / `vertical` (footer column, sidebar) |
| `gap` | px between items, as the design's gap/margin (the plugin removes BB's 1px separators; horizontal: above the mobile breakpoint) |
| `link_padding` | each link's padding: `"(item height − line height) / 2"` top/bottom when the design's items are taller than their text |
| `font`, `color`, `hover_color`, `hover_bg`, `bg`, `align`, `margin` | links' font and colors, menu background, `left`/`center`/`right` |
| `submenu_font`, `submenu_color`, `submenu_hover_color`, `submenu_hover_bg`, `submenu_bg`, `submenu_border`, `submenu_padding`, `submenu_link_padding` | dropdown |
| `mobile_bg`, `toggle_color`, `toggle_hover_color`, `toggle_bg`, `toggle_padding`, `toggle_border` | phone menu and its toggle button |

`settings`: `mobile_toggle` (`hamburger`, `hamburger-label`, `text`, `expanded` = always the links: use it for vertical footer menus), `mobile_breakpoint` (`mobile`, `medium-mobile`, `large-mobile`, `always`), `submenu_hover_toggle` (`arrows`, `plus`, `none`), `mobile_full_width` (`no`, `below`, `yes`, `flyout-overlay`…), `drop_shadow` (`no` unless the design's dropdown has one). Dropdown width/radius/centering are not keys: a class and the CSS file (`.nbai-c-nav .sub-menu { min-width: 220px; border-radius: 8px; }`). The plugin removes BB's invisible 1px separators between items (unless `show_separator: yes`). A footer link column = a box with a heading and a vertical menu; repeated columns → a component with `editable: { "title": "heading", "menu": "menu" }` (components.md).

## Carousel

When `env` → `companions` shows the NuboCoder BB Carousel active: `references/carousel.md`.

## Phone

Pattern D (SKILL.md): a node's own `font.size` and section paddings that shrink on phone (`@sm{pad=…}` in the digest) need their `style@sm`, or every section below is pushed down (the site's phone heading sizes reach only headings without their own size). Columns stack at ≤768px and touch each other: give them a `style@sm` margin (`"0 0 16 0"`). No setting for it: a style key in `style@sm` (`order`, `push`, `text_wrap`…; same for `@md`/`@lg`), else a class and an `@media` rule in the CSS file. A grid that has fewer columns on phone: give each child that spans or places itself (`grid_col: "span 2"`, `"2 / span 3"`) a `grid_col` in its `style@sm` (`"1 / -1"` full width, or `"span 1"`), or the grid adds columns and the page runs wide and tall. Completely different mobile layout: separate rows with `style.show: mobile` / `desktop`.

## Media

`"@image:<slug>"` is an image in the site's media library. `photo` takes only that (no URLs); a background `image` also takes a URL. The design's own image: `nbai upload img/hero.jpg` prints its `@image:` (max 5 MB; larger ones get the placeholder). No usable image: `nbai placeholder` once, the same `@image:` everywhere, and list each place in the report with the size it needs. Images already in the library are not searched.
