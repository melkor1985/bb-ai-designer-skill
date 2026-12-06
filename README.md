# NuboCoder BB AI Designer — Skill for Claude Code

Your own Claude builds your HTML/CSS designs as **Beaver Builder templates** on your WordPress site, close to the design, and changes them later on request. A solid base you finish by hand in Beaver Builder; not a "pixel-perfect" converter.

Needs, on the site: Beaver Builder (Lite or Pro) and the **NuboCoder AI Designer for Beaver Builder** plugin (free on WordPress.org; its screen is Tools → BB AI Designer). On your computer: Claude Code, Python 3.8+ and Google Chrome (the Skill checks both first and can install them with your OK).

## Install

```
/plugin marketplace add melkor1985/bb-ai-designer-skill
/plugin install nubocoder-bb-ai-designer@bb-ai-designer-skill
```
Update later with `/plugin marketplace update bb-ai-designer-skill`.

## Use

1. In WordPress: **Tools → BB AI Designer → ENABLE** (a 24-hour design session). Copy the text it shows.
2. In Claude Code, in a folder with your design (`index.html` and its files): paste that text and say what to build.
3. Claude reads your site and the design, asks everything it needs in one message, builds the templates (BB → Templates → Saved, category "BB AI Designer") and tells you what to finish by hand. It closes the session when done.

It only creates Beaver Builder templates and changes only its own (or the ones you allow); it never writes your pages or posts. Every change keeps a backup.

Made by [César Siancas](https://cesarsiancas.com). License: GPL-2.0-or-later.
