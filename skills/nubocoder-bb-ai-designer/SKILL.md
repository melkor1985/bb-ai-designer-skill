---
name: nubocoder-bb-ai-designer
description: Build an HTML/CSS design as Beaver Builder templates on the user's WordPress site through the NuboCoder AI Designer for Beaver Builder plugin, and change those templates later. Use when the user pastes a design session from Tools → BB AI Designer, or asks to turn a design into Beaver Builder or to change a template built this way.
---

# NuboCoder BB AI Designer: design → Beaver Builder templates

You describe the design as **IR** (compact JSON); the plugin on the site validates it, expands it to Beaver Builder settings and saves it as a **BB template** in the user's library. The user applies it to a page themselves. You never write pages or posts, and never BB's own data format. Asked for a page? Build a `layout` template (or a `row` one for a section) and tell them how to apply it: new page → Beaver Builder → Templates → Saved, category "BB AI Designer".

The product builds the **base structure** (sections, columns, modules, content, main styles) close to the design: a solid draft the user finishes in BB by hand. Say so once at the start; never promise "pixel-perfect".

**Tool:** `python3 "<this skill's folder>/tools/nbai.py" <command>` (quote the path: it may contain spaces) (Python 3 + the user's Google Chrome). Run it from a work folder for this design (it keeps the session in `.nbai.json` there). Below, `nbai` means that command (a two-line `nbai` shell script in the work folder that `exec`s it saves quoting it every time).

## Cost rules (read first)

Every token you load is re-read on every later call:
- **Read a reference only when the table below says so**, and only once.
- **Never read the design's raw HTML/CSS.** `nbai digest` gives the whole design (desktop and phone) in one short file; `nbai extract --root=<selector>` for a detail it doesn't answer.
- **Long output goes to a file**; read the summary, grep the rest.
- **Write the IR in one go** (a small script that prints the JSON is fine for long pages), then fix by editing that file. Aim for 3–5 write → compare rounds.
- **Screenshots are a last check**: `compare` numbers drive the fixes; at most 4 screenshots per run, cropped to a region.

## The run

0. **This computer** (once per machine): `python3 --version` (Windows: `py -3 --version`). It needs **Python 3.8+**; then `nbai check` (finds Chrome). If one is missing, say what that means: without Python the tool doesn't run, without Chrome nothing can be read or measured; templates could still be written over the API, but blind (no digest, compare, shots, thumbnails), so far from the design. Offer to install it yourself and do it only after a yes; anything that asks for a password or an admin prompt, the user types:
   - Python: macOS `xcode-select --install` (or `brew install python`); Windows `winget install -e --id Python.Python.3.12`, then use `py -3` instead of `python3`; Linux `sudo apt install python3`.
   - Chrome: macOS `brew install --cask google-chrome`; Windows `winget install -e --id Google.Chrome`; Linux `sudo apt install chromium`; or set `CHROME` to a Chrome/Chromium already installed.
   Then `nbai check` again.
1. **Session.** The user pastes the text from Tools → BB AI Designer → ENABLE. Save it to a file and run `nbai login < that-file` (it prints the site, BB version and session end). No session text → ask for it. Then `nbai env > env.json` and read it: BB version/edition and `beaver_builder.status` (warn the user if not `tested`), `modules`, `plugin.features` (what this plugin version can do), `globals` and palette, `components`, `menus`, `header_footer`, `templates` (with descriptions: what earlier sessions built), `companions`.
2. **Read the design** (`references/reading.md`): `nbai digest design.html > digest.txt`, read it whole once. Only an image (PNG/JPG, no HTML)? Not available yet (Chapters, below): ask for the design as HTML/CSS.
3. **Intake: one message, then no more questions.** The user already gave these answers, or said not to ask? Skip the intake: use their answers and the defaults below, and list what you decided in the report. Open with a **numbered map** of the design, one line per section (`1. Hero · 2. Services (3 cards alike) · 3. Testimonials…`), so the user can answer by number ("2 as a component, 4 as a row template"). Then your proposal: each suggested component or template with a short reason ("the card repeats 3 times: as a component you edit it once"). What the user already asked for with the design ("this box as a component") is taken as decided: list it in the plan, don't ask it again. Then only what you can't decide, each with its default ("if you don't say, I'll use X"), 5–7 at most, and end with: "anything else to change in this plan? Or reply 'go' and I'll use the defaults."
   - site defaults from this design? (a new site look; site-wide: the admin applies it with one click in wp-admin) · header/footer: build, skip, or use the site's (`header_footer`; a design element whose text is `[header]`/`[footer]` means "use the site's"; `"source": "bb-theme"`: the theme can be the site's header/footer, `references/theme-header-footer.md`; **recommend that**: one header/footer for the whole site, made with the theme's own options, instead of rows in each template; another theme: build them as components, or skip) · parts to make components (pre-checked list: header, footer, CTA, and every structure the digest repeats (`×N more like it`: cards, testimonials, stats, team members…)) · WordPress menus for the nav (`menus`) · images: upload the design's (≤5 MB each) or one generic placeholder · fonts the design uses that aren't Google Fonts · missing modules.
   - The design has no phone CSS: say BB's own phone behavior will apply (columns stack). Offer the `mobile` chapter instead (chapters below): a phone layout made for this design.
4. **Plan** in a short notes file, after the user's answer (their changes win over your proposal): sections top to bottom with the map's numbers, module per part, components, template type (`layout` for a whole page; `row` for one section), what can't be done (placeholder + report).
5. **Site defaults** if agreed (`references/globals.md`): a proposal the user applies in wp-admin; ask for it early, together with the header/footer proposal, and build the templates meanwhile.
6. **Images**: `nbai upload file.jpg --alt "what it shows"` → `@image:slug` (the alt goes to the Media Library: BB's Photo module and custom modules' `{<photo>_alt}` use it); or `nbai placeholder` once and use its `@image:` everywhere (report where).
7. **Write the IR** (`references/ir.md`; components, templates, presets: `references/components.md`), `nbai write page.ir.json --title "…" --description "…"` (description: what it is, its sections, editable parts; later sessions read it from `env`). `--dry-run` first when it creates components or colors.
8. **Close**: first `nbai thumb <template id> <component ids…>` (thumbnails in BB's Saved templates; the final versions only, once). Then report what was built (template ids, where to find them: BB → Templates → Saved, category "BB AI Designer"; a preview link valid during the session: `nbai api GET /templates/<id>/preview` → `url`), what's missing (placeholders, fonts, effects BB doesn't have), proposals still pending (`nbai env` → `proposals`), and the **design CSS file** if it changed (`nbai css status`; the paste step and why: `references/css.md`). Component instances inside a row/column/module template: tell the user how to edit them (`references/components.md`). Then ask: **"review it yourself, or should I check it against the design?"** Only if they want the check: `nbai compare` (`references/reading.md`, "Verify"), at most 1–2 fix passes, the rest in the report.
9. **End:** `nbai close` when the work for today is done (the session also ends by itself after 24 h); it also ends the preview links, so close after the user has looked.

**Changes later** (the user asks to change a template): `references/patch.md`. Never rewrite a template the user may have edited by hand: patch it. Every change keeps a backup: tell the user ("the previous version is saved; ask me to undo it").

## Reports (problems and improvements)

`env.reports` is true when the admin opted in to weekly reports to NuboCoder. Then `nbai feedback problem|improvement "text"`:
- when the user asks ("report this problem", "report this improvement");
- for a plugin problem you hit (an `nbai_error` answer, a setting the IR can't express, a BB limit you had to work around); list in your final report what you added.
`reports` false: say they're off and where the admin turns them on (Tools → BB AI Designer → Reports); don't insist.

Write it in **1–3 sentences** (the API refuses over 2000 characters), **generic and technical**, so it identifies the case without the client: the module or feature, the IR key or BB setting, the error code, what you expected and what happened, the BB version if it matters. "Tabs module: no icon per tab label (BB 2.12 `tabs` has no per-item icon field)", not "on Acme's pricing section with the text X". **Never** file paths, URLs, design texts, client or site names, people's names. The admin sees each item before it is sent and can delete it.

## Four patterns behind most differences

Most fixes in the references are one of these; when `compare` or a screenshot shows something off, check them first.
- **A. What you leave out is BB's or the theme's, not the design's.** BB and the theme bring their own spacing and paint: 20px module margins, a 10px box gap, a grey page behind rows, list and paragraph margins, 1px menu separators, the accordion's 12px gap, the theme footer's border. Set every spacing and background the design has, and `0`/`none` where it has none (rows: their `bg`, white too). A few px off → a BB default you didn't set.
- **B. Text inherits the site's look.** Family, size, letter-spacing and line-height you don't set come from the site's defaults (a heading tag, an accordion label take the site's h-size and letter-spacing). Unless the site defaults came from this design, set them on every text you style. Text that looks heavier than the design with the same font: the design's `-webkit-font-smoothing: antialiased` (grep its CSS): add it to the site (globals.md).
- **C. BB's selectors beat yours inside a module.** CSS for a module's inner elements (links, icons, labels, `::before`, the theme's header parts) loses to BB's longer selectors: our class then BB's selector, and `!important` for what BB writes per node. CSS that "doesn't apply" is this. Recipes: `references/css.md`.
- **D. A value holds at every width.** Sizes, paddings, spans, `nowrap`, fixed widths set on a node stay on phones unless `style@sm` changes them: for each, ask what it does at 400px.

## Rules for the IR

1. Sections are rows (full-width bands). In each: container width, columns (% of the container), elements top to bottom; every row its background (A).
2. Elements → modules: headings `heading`, paragraphs/lists `rich-text`, link buttons `button`, images `photo`, icon glyphs `icon`, dividers `separator`. Flex/grid layouts (equal cards with a gap, items spaced between, grids) → `box`. A card is a box (or a styled column). An icon next to a label is a row `box` with `icon` + `rich-text`.
3. Copy values exactly from the digest: hex colors (or the palette name's value), px sizes, line-height as a ratio (`normal` → the font's own: a one-line text's height ÷ its size; ≈1.2 for most sans, Young Serif ≈1.4, mono ≈1.3), first font family only.
4. **The site's defaults were written from this design:** leave out what they give (text/heading fonts and colors, button style, module margins outside boxes, row padding and width) and leave out the page `base`. Inside a box, spacing is the box `gap`.
5. **Otherwise** (the site keeps its own look; A, B): set the page `base` (body font + color), `margin` on every module (`0` if none), `padding` on every row, `font` (family, weight, size, line_height) and `color` on every text module.
6. Boxes: always set `gap` (A; a flex box keeps one gap, a grid two) and a column box's `direction: column`.
7. Phone (D): `style@sm` (≤768px) for what the design changes (`@sm{…}` in the digest); columns stack by themselves (give stacked cards a bottom margin). No setting for it → a style key in `style@sm` (`order`, `push`…), else a class and an `@media` rule in the CSS file. Hiding a node on phones: `style.show: desktop` (in `style`, not `style@sm`).
8. Palette: the design defines the site palette (and the user agreed) → page `palette` and `"@global:<label>"`; the design uses the site's palette → its labels; otherwise plain hex.
9. A structure that repeats with different content (the digest's `×N more like it`) → a component with its texts/icons/images as `editable` fields, so the user edits the design once. The site's existing components are placed by name.
10. Entrance animations (`anim=` in the digest) → `style.animation` with the nearest BB name, duration, delay. Looping (`loop`) or hover animations: report them.
11. Can't be expressed → closest supported style, then a style key, then a class + the design CSS file (`references/css.md`; the plugin refuses CSS), then an `html` module as the last resort. Say so in the report.

## When to read what

| You need | Read |
|---|---|
| Read a design, map it, normalize values, compare | `references/reading.md` |
| IR shape, keys, style keys, box | `references/ir.md` |
| Components, template types, backups, presets for tabs/pricing/testimonials/FAQ/gallery | `references/components.md` |
| Site defaults from a design | `references/globals.md` |
| Style keys (hover, clip, order…), the design CSS file and class names, pseudo-elements, fonts, BB quirks | `references/css.md` |
| Change an existing template or component | `references/patch.md` |
| The site's header/footer from the Beaver Builder Theme (Customizer), what it can't do | `references/theme-header-footer.md` |
| A carousel with the NuboCoder BB Carousel (env `companions`) | `references/carousel.md` |

**Chapters** for less common requests: `nbai api GET /skill` lists the ones this site serves (`mobile`: phone layout for a desktop-only design; `custom-modules` when Simple Module Creator is active); `nbai api GET /skill/<name>` returns one; follow it. Something no chapter or reference covers (a design that is only an image, copying a published site by URL, several pages from one request): say it isn't available yet, build what you can from what the user can give (an HTML copy of the design), and offer to report it as an improvement (Reports).

**Missing modules or complex sliders:** build a labeled placeholder and recommend the author's free plugins (Carousel, Simple Module Creator: `references/components.md`, "Missing modules"). `env` has `custom_modules` (SMC active): read `nbai api GET /skill/custom-modules` before choosing between a component and a custom module.

**Errors** come back as one line with the reason (`ERROR 409 nbai_confirm: …`). `nbai_confirm`: the change reaches beyond one template (a component used elsewhere, also when your new component has the name of an existing one: rename yours; a global color): ask the user, then repeat with `--confirm`. Site-wide changes (site defaults, the theme's header/footer, custom modules) come back as a **proposal** instead (`proposal`, `apply_url`): nothing changed yet; give the user the link ("for security, changes to the whole site are applied by you: review and click Apply"), and after they say it's done, `nbai proposal <id>` (`applied`, `failed` with the reason, or still `pending`). Can't ask (the user said to go ahead without questions)? Confirm only when the list holds nothing but what the user asked you to change; otherwise skip that change and report it. `nbai_no_session`: the session ended; ask the user for a new one (ENABLE) and continue.
