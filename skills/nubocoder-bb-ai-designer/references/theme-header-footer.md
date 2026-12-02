# The site's header and footer from the Beaver Builder Theme

Read this when `env` → `header_footer` has `"source": "bb-theme"` and the user wants the design's header/footer as the
**site's** (every page), not as rows inside a template. Tested with the Beaver Builder Theme only: with another theme,
build the header/footer as components (the usual way) and say so.

Leave the header/footer out of the templates you build (the theme draws them); say it changes every page that uses the
default page template, and get a yes first (like site defaults).

- `header_footer.source` is `bb-theme`: **write it over the API** (below).
- Another theme: the theme's options can't be written from here; build the header/footer as components, or skip them (ask
  the user).

## Writing it: `/theme`

`nbai api GET /theme` → `mods` (the theme options set now), `menus` (name, location, own, items), `footer_columns`
(widget ids per column), `css` (this plugin's block in Additional CSS), `options` (every option name you may set),
`choices` (the values a select option takes, e.g. `fl-header-nav-search`: visible/hidden; any other value is refused).
Write one JSON file and send it twice: `nbai api PUT /theme @site.json` with `"dry_run": true` (show the user `changes`),
then with `"confirm": true` after the yes.

```json
{ "site": {
  "mods": { "fl-header-layout": "right", "fl-header-padding": "18", "fl-logo-type": "text",
            "fl-logo-text": "field<span class=\"accent\">note</span>", "fl-nav-font-family": "Plus Jakarta Sans",
            "fl-nav-submenu-indicator": "enable", "fl-body-bg-color": "#ffffff", "fl-footer-widgets-display": "all" },
  "menus": [
    { "name": "Site header", "location": "header", "items": [
      { "title": "Services", "url": "#", "children": [ { "title": "Design", "url": "/design" } ] },
      { "title": "Start free", "url": "/signup", "classes": "nav-cta" } ] },
    { "name": "Footer product", "items": [ { "title": "Pricing", "url": "#pricing" } ] } ],
  "footer_columns": [ { "html": "<div class=\"foot-logo\">…</div><p>…</p>" }, { "title": "Product", "menu": "Footer product" } ],
  "css": ".fl-page-nav .nav-cta > a { … }"
}, "dry_run": true }
```

- Every part is optional; send only what changes. `mods`: names from `options` only (header, nav, logo, topbar, footer,
  layout, typography, buttons, social links; never the theme's code fields). Colors are hex or rgb(a).
- `menus`: custom links (url: http(s), mailto, tel, a path or `#anchor`), up to 3 levels; `location`: `header`,
  `footer` (the footer bar's menu) or `bar` (top bar). A menu you send replaces the items of the one with that name;
  the user's own menus can't be changed (use a new name). Links to sections of the page the user is on: write them as
  `#features`, not the page's full URL (the theme colors links to the current page with the hover color).
- `footer_columns`: up to 4, replacing the four footer widget areas (equal widths; other widths need CSS). The user's
  widgets there move to Inactive widgets.
- `css` replaces this plugin's block only; the user's own Additional CSS stays.
- The first write in a session saves the header/footer as it was; `nbai api POST /theme/restore` with
  `{"confirm": true}` puts it back (after a yes). Measure the live site: `nbai shot <page URL> out.png --width 1195
  --height 1400` (a URL takes `--height`; the footer is at the end of the page: give the page's height) beside a shot of
  the design, cropped to the header and the footer.

## Defaults first (the user's choice)

Use the theme's own behaviour unless the design really needs otherwise, and say where you kept the default:
- Phone: the theme's menu button with every link inside: `fl-mobile-nav-toggle: icon` is the hamburger icon (the default
  `button` is a "Menu" text button), `fl-nav-mobile-layout: dropdown`. A design that shows only the logo and one button on
  phones: keep the hamburger and tell the user (hiding the links leaves them unreachable).
  **Write no header-row CSS below 768px**: the theme puts the logo left and the toggle right itself, and its menu opens
  full width under them. Rules that keep the row flexed there (`nowrap`, `width: auto` on the columns) open the menu
  inside the toggle's half of the header. Style only the links and the button inside the open menu. A shot can't open
  the menu: say so and ask the user to check it.
- Tablet (768–991px): the Right layout stacks logo and menu. To keep the design's one row, a tested starting point
  (`fl-nav-breakpoint: mobile`):
  ```css
  @media (min-width: 768px) {
    .fl-page .fl-page-header-row { flex-wrap: nowrap; align-items: center; justify-content: space-between; margin: 0; }
    .fl-page .fl-page-header-row > .fl-page-header-logo-col, .fl-page .fl-page-header-row > .fl-page-nav-col {
      flex: 0 0 auto !important; width: auto !important; max-width: none !important; padding: 0 !important; }
    .fl-page .fl-page-header-logo { text-align: left; padding: 0 !important; }
    .fl-page .fl-page-nav-wrap { margin: 0; border: 0; }
    .fl-page .fl-page-nav ul.navbar-nav { display: flex; align-items: center; white-space: nowrap; }
  }
  ```
- A menu with children: turn on Header → Nav → "Submenu Indicator" and "Responsive Submenu Toggle".

## What to set

Header (Customize → Header): layout (Right = logo left, menu right; Left, Centered, Bottom, Vertical…), padding,
background and colors, logo (text with font/size/weight/color, or an image with max height), nav font/size/weight/case,
item spacing, link/hover colors, search icon on/off, fixed header (disabled / fade in / shrink / fixed), phone menu
style and breakpoint. The menu: a WordPress menu in the "Header" location; a button-like item = that item's CSS class
(Menus → Screen options → CSS classes) + CSS.
General → Layout: content width = the design's content width (inside its side padding). General → body and heading
fonts/colors, and the **page background** (default grey: set the design's, white too).
Footer (Customize → Footer): footer widgets (up to 4 columns, equal widths; widgets: Custom HTML for a logo and text,
Navigation Menu for a link column) and the footer bar (1 or 2 columns: text, social icons or a menu); colors.

## What needs CSS (give it to the user, short and scoped to `.fl-page-header` / `.fl-page-footer…`)

A button-styled menu item; a two-color text logo (`<span>` in the logo text + a rule); exact header height (link padding,
the logo's bottom padding); the design's side padding (the theme caps the container at 90% of the screen from 1100px);
keeping one row on tablets (the Right layout stacks logo and menu between 768 and 991px); unequal footer columns or a
different count on phones; the footer bar's line and alignment; exact paddings. The theme's own rules are specific
(`.fl-page-nav .navbar-nav > li > a.nav-link` sets link padding, `.fl-page-footer-text` centers the bar's text, the footer
widgets area has a top border and each widget a bottom margin): match their selectors or add `!important`, and reset
the footer's border and widget margins when the design has none.

Selectors (BB Theme 1.7): header `.fl-page-header-container` (padding), `.fl-page-header-logo-col` / `.fl-page-nav-col`
(columns), `.fl-logo-text`; the **fixed header** that appears on scroll is a separate copy: `.fl-page-header-fixed`
with `.fl-page-logo-wrap` and `.fl-page-fixed-nav-wrap` (style both or it jumps on scroll). Menu: `.fl-page-nav
.navbar-nav > li > a.nav-link` (padding 14px per side by default: the design's gap is that padding × 2). Footer widgets:
`.fl-page-footer-widgets-container`, `.fl-page-footer-widgets-row`, `.fl-page-footer-widget-col` (each has the grid's
side padding), titles `.fl-widget-title`. Footer bar: `.fl-page-footer` > `.fl-page-footer-container` (the bar's container, not the
widgets'), `.fl-page-footer-text`. A 4-column footer narrower than the page: `max-width` on the widgets container + a grid on its row.

## What the theme can't do (say so, suggest the way)

A header that isn't "logo + one menu" (two menus, a search field, buttons beside the menu, rich blocks): BB Themer or a
header built as a component/row in each template. A different header per page: Themer. Animations beyond fade/shrink on
scroll. Anything inside the footer beyond widgets and the bar.
