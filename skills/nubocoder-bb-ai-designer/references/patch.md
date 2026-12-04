# Changing a template (or a component) later

A patch changes only the nodes it names; everything else keeps its node id and settings, including the user's own edits in BB. Never rewrite a whole template that may have been edited by hand: patch it. Every patch backs the template up first (`components.md`, "Backups"); tell the user.

Which template: `env` → `templates` (titles and descriptions) or ask. Templates the plugin didn't create can only be changed after the admin allows them (Tools → BB AI Designer); reading any template is fine.

```
nbai outline <id> --depth 1               # map: one line per node
nbai outline <id> --at r3                 # one section in full
nbai outline <id> --grep whatsapp         # only nodes with that text (cheapest way to find one)
nbai export <id> --at r3 > r3.json        # that section as IR, to edit and put back with "replace"
nbai patch <id> fix.json                  # apply (--dry-run first: it runs every op on a copy, so a target not found or ambiguous fails there; not when the file also writes components)
echo '{"ops":[{"text":"Old","to":"New"}]}' | nbai patch <id> -
```

A text change needs no reading at all (`text` finds it); a style change needs the node's outline line; a section change its export.

## Outline

```
r1 row "Why travel with us" [cr0oyzx8vb2a]
  r1.g0.c0 col 100% [wz9y1the8roj]
    r1.g0.c0.i0 heading "Why travel with us" [todqpg0jclik]
    r1.g0.c0.i1 box [8ow02vetxlhd]
      r1.g0.c0.i1.i0 component:feature-card "Expert guides" [faqzwvr4ce87]
```
Path, type, label (first text, image file, icon), node id. `--depth n` cuts the tree and counts what's hidden `(+38)`.

## Targets

- **Path**: `r3` (top-level row or box), `r3.g0.c1` (column), `r3.g0.c1.i0` (item in a column), `r3.g0.c1.i0.i2` (item in a box). Paths shift after insert/move/delete; ops run in order against the result of the previous ones.
- **Paths count from 0** (`r0` is the template's first row; this sample's `r1` is its second).
- **Node id**: `cr0oyzx8vb2a` (never moves).
- **`~text`**: the one node whose own text contains it (case-insensitive); several matches is an error listing them.
- **`page`**: the top level, only for `into`.

## File

```json
{ "components": { … },  "palette": { … },  "base": { … },  "ops": [ … ] }
```
All optional but `ops`. Everything is validated before anything is written; if one operation fails, nothing changes.

| Operation | Does |
|---|---|
| `{ "text": "old", "to": "new", "in"?: target }` | Replaces every occurrence (settings and instance fields; literal, case-sensitive). |
| `{ "set": target, "to": { IR keys } }` | Changes settings with the IR's keys (`style`, `style@sm`, `heading`, `tag`, `link`, `class`, `w`…). Compound values merge (`"style": { "font": { "size": "40px" } }` keeps family and weight); lists are replaced whole; a style key (`hover`, `clip`…) replaces only its own CSS. No `css`: CSS goes in the design CSS file (`references/css.md`). A module's list of children (`items` of an accordion, tabs, list…) is not a setting: `nbai export <id> --at <addr>`, edit the list, then `replace` the node with it (a new node id). |
| `{ "set": instance, "to": { "fields": {…} } }` | Changes a component instance's fields. |
| `{ "insert": item, "before"\|"after": target }` | Adds an IR item next to the target. |
| `{ "insert": item, "into": target\|"page", "at"?: n }` | Adds it inside a column, a box or the top level (default: last). |
| `{ "replace": target, "with": item }` | The item takes the target's place (`export --at` gives the current one to edit). |
| `{ "move": target, "before"\|"after"\|"into": target, "at"?: n }` | Moves a node with everything in it. |
| `{ "delete": target }` | Removes a node with everything in it. |

One more card like its neighbours: `nbai export <id> --at <a sibling>` and insert the same shape with new fields, e.g. `{ "insert": { "type": "box", "style": { "grid_col": "span 3" }, "style@sm": { "grid_col": "1 / -1" }, "items": [ { "component": "service-card", "fields": { "title": "…" } } ] }, "after": "<last card's node id>" }` (the dry run expands the item and places it on a copy). Where things go: rows, boxes and row components at the top level (a module goes into a row: `{ "cols": [ { "items": [ … ] } ] }`); modules, instances and one level of nested groups in a column; modules and instances in a box. Columns: `insert` takes its `w` (others share the rest), `delete` evens out the rest; any column op takes `"widths": [25, 50, 25]` for the resulting group.

## Changing a component

`nbai api GET /components/<name> > c.json` gives `{ "components": { name: { title, node } } }` with its `editable` marks. Edit it, then `nbai api POST /components @c.json`: every page and template using it changes. If it is used anywhere, the plugin answers `nbai_confirm` with the list: tell the user where it changes, then send it again with `"confirm": true` in the JSON. Components made in BB's editor are refused (their instances would lose their values): the user changes those in BB. A text that is part of the component but not one of its fields (a footer's copyright line) is changed here, not with a patch: `outline --grep` finds it and marks the instance "(in the component's own text, not a field: change the component)"; the `text` op doesn't reach it.

