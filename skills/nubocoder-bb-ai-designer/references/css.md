# Node CSS and BB quirks

`style.css` is BB's per-node CSS (Advanced → CSS), compiled as SCSS inside `.fl-node-<id> { … }`: write declarations for the node itself, nested selectors for its insides, `&` for the node, `@media (max-width: 768px) { … }` for phones (or the same CSS in `style@sm`, which the plugin wraps for you). Use it for what has no setting: absolute positioning, transforms, clip-paths, `@keyframes`, hover states, `text-wrap: balance`, inner elements' spacing.

## Specificity: BB's own rules often win (pattern C)

- **Inside a module**: the plugin adds `!important` in rich-text (color, font-*, line-height, letter-spacing, text-transform/decoration in nested rules) and to colors inside headings; elsewhere (buttons, lists, html…) add it yourself. Rich-text links: `link_color` / `link_hover_color`.
- **A button's icon** renders larger than its text (BB sizes it from the theme): set it in the button's `css`: `.fl-button-icon { font-size: 14px !important; }`.
- **`::before` / `::after` on a module** lose to BB's clearfix (`.fl-module:…:before { content: " " }`): write `&.fl-module.fl-module:before { … }`.
- **`margin: auto`** on a module loses to the margin the plugin writes: use box `place`, or `!important`.
- **Quotes and dashes**: WordPress curls straight quotes and `--` in content (wptexturize); expected, compare ignores it.
- **Interactive modules** (tabs, pricing, testimonials, accordion, gallery): prefer the presets (`components.md`); otherwise count classes and beat BB's selector (node CSS adds one).

## Known quirks

- **A button in a column** sits ~3px low when the site's text line-height is tall (the button wrap gets a text line box): `"style": { "css": "line-height: 0;" }` on the button module.
- **Non-ASCII in node CSS** (`content: "\201C"`) is fine; write escapes (`\201C`), not the literal character.
- **rich-text and `\n`**: WordPress turns a newline inside a `<p>` into `<br>`. Keep each paragraph's HTML on one line.
- **Units**: one unit per padding/margin; border width and radius in px only (≥50% radius is mapped to a circle/pill). bbgen refuses others with a hint.
- **Icons**: the IR gives icon modules `line-height: 0` and a square glyph box; nothing to compensate. Inline SVG icons → nearest Font Awesome icon at the SVG's size (report the swap).
- **Pseudo-content in the design** (quote marks, +/−, dots, counters): build it as real text or an icon if it matters; `compare` lists it as `extra`, which is expected.
- **Lists in rich-text** (`<ul>`/`<li>`): the theme's list margins and line boxes change the item pitch (~7px): set `li { margin: 0; padding: 0; line-height: …; }` in the node's `css` (the plugin adds `!important` to line-height; add it to margin/padding). An inline `a` inside an `li` takes the module's line-height.
- **Code blocks** (`<pre>` in an `html` or rich-text module) take the theme's monospace font: set `font-family` on the `pre` in the node's `css`, as the digest's text style says. A design whose `<pre>` wraps a `<code>` often renders the browser's `monospace` (the `<code>` doesn't inherit its font): the digest then says `monospace`, and that is what to match. The digest gives the code whole (`⏎` = line break) and its token colors (`tokens=`).
- **Fonts**: a Google Font by name works; for optical-size or other axes use the design's css2 URL in the globals `fonts` (installed when the site defaults are written). Never load fonts from an `html` module.
- **A font that isn't a Google Font** (.woff files): the plugin can't install it (it touches the theme). Use the closest Google Font, tell the user, and point them to BB's guide for adding custom fonts (the `fl_builder_font_families_system` filter); once added, one patch (or one site-defaults change) switches to it. A write that names a font the site doesn't have says so in `warnings` (the page would show a fallback). When the user says it's added: `nbai env` lists it under `fonts` (registered with BB, or in the WordPress Font Library); switch to it, then `nbai fonts <template id>` tells whether the browser really loads it (`NOT LOADED`: the family name is registered but no `@font-face` file is served: ask the user to check the font files).
- **No BB equivalent** (report, don't fake): fixed nav turning solid on scroll, dropdowns/mobile menu without a WordPress menu (with one: the `menu` module does both), looping animations (unless node `@keyframes` is worth it), hover lifts beyond node CSS, "read more" expansion, noise/film-grain textures.
- **Overlapping sections** (a diagonal or a card over two bands), worked in exam runs 8–9: negative row `margin` plus `clip-path` on `.fl-row-content-wrap` (it holds the background) in the row's node CSS. Say in the report if you used it.
- **Clamped text** (`display: -webkit-box; -webkit-line-clamp: 4`) drops a block `::before` (a big quote mark): put the mark `position: absolute` on the module and give the text a `padding-top`.
