# Styles BB has no setting for: style keys, then the site's design CSS file

The plugin never takes CSS (`style.css`, `css` in a patch, module or theme CSS are refused): WordPress.org doesn't allow
a plugin to save CSS it receives. Two ways instead, in this order:

1. **Style keys** (below): the plugin turns them into the node's CSS itself. They cover most of what node CSS did.
2. **A class + the site's design CSS file**: give the node `"class": "nbai-…"` and write the rules in the local file with
   `nbai css add`. The **user pastes** that file in Appearance → Customize → Additional CSS (it loads on every page).
   `compare`, `shot` and `fonts` already add the file when measuring, so you check the result before the user pastes it.

## Style keys (in `style` and `style@lg/@md/@sm`; any node unless noted)

| Key | Value | Does |
|---|---|---|
| `text_wrap` | `balance` `pretty` `nowrap` `wrap` | `text-wrap` |
| `nowrap` | `true` | `white-space: nowrap` |
| `clamp` | 1–20 | cut the text after N lines |
| `grow` | `true` | fills its box or column (`flex-grow: 1`) |
| `flex` | `"none"` `"auto"` `"1"` `"0 0 240px"` | modules (a box has its own `flex`) |
| `push` | `top` `bottom` `left` `right` `x` | `margin: auto` on that side (a card's button at the bottom: `"push": "top"`) |
| `order` | integer | order in its box or grid (reorder on phones, in `style@sm`) |
| `position`, `offset`, `z` | `relative` `absolute` `fixed` `sticky`; `{ "top": 0, "right": "8px" }`; integer | positioning |
| `rotate`, `opacity` | `"1.5deg"`; 0–1 | |
| `clip` | `"polygon(0 48px, 100% 0, 100% 100%, 0 100%)"` | clip-path (a row clips its background: diagonal or overlapping bands with a negative row `margin`) |
| `hover` | `{ "color", "bg", "border_color", "shadow", "lift": 4, "scale": 1.02 }` | box and modules; adds a transition |
| `dividers` | `{ "color", "width": 1, "side": "left"\|"top"\|"none" }` | box: lines between its children (resets itself in `style@sm` when the side changes) |
| `p_margin` | `"0"` or a margin shorthand | rich-text: its paragraphs' margins |
| `link_weight` | 100–900 | rich-text: links' weight (colors: `link_color` / `link_hover_color`) |
| `list` | `{ "style": "none", "gap": 8, "indent": 0 }` | rich-text: lists inside the text |
| `icon_size` | length | button: its icon (BB sizes it from the theme, larger than the text) |
| `tight_line` | `true` | line-height 0 around a button or icon in a text column (the button that sits ~3px low) |

A patch `set` of one key changes only that key's CSS; the rest of the node's styles stay.

## The design CSS file

One file per site, kept on the user's computer: `nbai css path` (`~/NuboCoder/<site>/site.css`). It is one block from
`/* BEGIN NuboCoder AI Designer … rev N … */` to `/* END NuboCoder AI Designer */`, made of sections, one per base class:

```
nbai css add nbai-c-pricing-card card.css --what 'component "Pricing card"; used in Home (#123)' --why "badge drawn with ::before"
nbai css show [base]    nbai css remove <base>    nbai css status    nbai css rebuild
```

- `add` replaces the section of that base class (never twice), bumps `rev` and the date. `-` reads the CSS from stdin.
- **Class names**: prefix `nbai-`, lowercase-hyphen from titles/slugs, never ids: `nbai-c-<component>`,
  `nbai-t-<template>-<part>`, `nbai-m-<module>`, `nbai-site-<part>`; parts and variants BEM-style
  (`nbai-c-card__badge`, `nbai-c-card--featured`). The node gets it with `"class"` (rows, columns, modules; several
  separated by spaces).
- **Every selector starts with the section's class** (`css add` refuses the whole section if one doesn't; `nbai-site-header`/`-footer` may start with the theme's `.fl-page…`, `nbai-site-base` may style `body`/`html`): never `.fl-node-…`, ids or bare tags,
  since the file loads on every page. Plain CSS: no SCSS `&`; native nesting is fine.
- **BB's selectors win inside a module** (pattern C): put our class then BB's (`.nbai-c-card .fl-button:hover`), and
  `!important` for what BB writes per node (colors, fonts, margins). `::before`/`::after` on a module lose to BB's clearfix:
  `.nbai-c-card.fl-module:before { … }` with `content` set.
- Phones: `@media (max-width: 768px) { … }` inside the section.
- Keep it short and to what BB can't do: it is CSS the user has to paste and keep.
- Delete a template or component → `css remove` its sections. File lost (another computer) → `nbai css rebuild` takes
  the block already pasted on the site.

**Tell the user** in the final report, every time the file changed: "For security the plugin can't write CSS. Open
`<path>`, copy it all and paste it in Appearance → Customize → Additional CSS, replacing the previous NuboCoder block
(from BEGIN to END); your own CSS there stays. Without it the design looks simpler: <what changes>." `nbai css status`
tells whether the site has the latest revision (`GET /environment` → `site_css`).

## BB quirks

- **Interactive modules** (tabs, pricing, testimonials, accordion, gallery): prefer the presets (`components.md`); otherwise a class and our class then BB's selector.
- **`margin: auto`** on a module loses to the margin the plugin writes: use box `place`, or `push`.
- **Quotes and dashes**: WordPress curls straight quotes and `--` in content (wptexturize); expected, compare ignores it.
- **Non-ASCII in CSS** (`content: "\201C"`): write escapes, not the literal character.
- **rich-text and `\n`**: WordPress turns a newline inside a `<p>` into `<br>`. Keep each paragraph's HTML on one line.
- **Units**: one unit per padding/margin; border width and radius in px only (≥50% radius is mapped to a circle/pill). Others are refused with a hint.
- **Icons**: the IR gives icon modules `line-height: 0` and a square glyph box; nothing to compensate. Inline SVG icons → nearest Font Awesome icon at the SVG's size (report the swap).
- **Pseudo-content in the design** (quote marks, +/−, dots, counters): build it as real text or an icon if it matters; `compare` lists it as `extra`, which is expected.
- **Lists in rich-text**: the theme's list margins change the item pitch (~7px): `"list": { "gap": …, "indent": 0 }` and `p_margin`.
- **Code blocks** (`<pre>` in an `html` or rich-text module) take the theme's monospace font: a class and `font-family` on the `pre` in the file, as the digest's text style says (`monospace` when the design's `<code>` doesn't inherit).
- **Fonts**: a Google Font by name works; for optical-size or other axes use the design's css2 URL in the globals `fonts` (downloaded only if the admin ticks Google Fonts when applying the site defaults). Never load fonts from an `html` module or the CSS file.
- **A font that isn't a Google Font** (.woff files): the plugin can't install it. Use the closest Google Font, tell the user, and point them to BB's guide for adding custom fonts (the `fl_builder_font_families_system` filter); once added, one patch (or one site-defaults proposal) switches to it. A write that names a font the site doesn't have says so in `warnings`. When the user says it's added: `nbai env` lists it under `fonts`; switch to it, then `nbai fonts <template id>` tells whether the browser loads it (`NOT LOADED`: registered but no `@font-face` file served).
- **No BB equivalent** (report, don't fake): fixed nav turning solid on scroll, dropdowns/mobile menu without a WordPress menu (with one: the `menu` module does both), looping animations, "read more" expansion, noise/film-grain textures.
- **Clamped text** (`clamp`) drops a block `::before` (a big quote mark): put the mark `position: absolute` on the module and give the text a `padding-top`.
