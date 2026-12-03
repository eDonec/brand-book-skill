# Critique and fix

Read the whole book and its assets as a reviewer who wants to find faults, with the screenshots from `shoot.cjs` open. Write the findings down in three groups (wrong, improve, missing), with `index.html:<line>` references. Then fix everything that doesn't touch a locked item. When the user handed you the book, report first and fix on request.

## 1. The book against its own rules

Grep for each rule the book states and check every sample, asset and template against it. These are the ones that broke last time:
- **Numerals:** the rule says one thing ("numerals from 10"), and the copy says "more than ten years".
- **Logo colour versions:** a version recommended in one place fails the contrast table in another (white logo on the accent).
- **Accent text on dark:** two different colours approved for the same job.
- **Numeric ranges:** the same thing given two ranges (trace opacity "20 to 35%" and "never above 40%").
- **Text over patterns:** "keep text on the calm side", while the cover's lines run through the subtitle.
- **Patterns per screen:** "one patterned surface per screen", while the homepage mock has three in a row.
- **Accent limits:** "one accent rule per view", while every card has one.
- **Minimum text size:** stated, then broken by the book's own cards and captions.
- **Shadows:** "only on things that move", while the mocks carry static shadows.
- **Off-palette colours** in the page CSS or the SVGs: `check_book.py` lists every hex value that isn't in the tokens.
- **House style:** serial comma, "&" against "and", attribution format, phone format. Search the rendered text, not the source: in HTML, "&" is stored as `&amp;`, so a grep for ` & ` finds nothing. Use `visible text` from the shoot script, or grep both ` & ` and `&amp;`, in the page and in every SVG `<text>`.
- **Heading case:** list every h1 to h4, including the homepage mock's card titles, and check them against the book's heading-case rule. Copy pasted from the live site is where Title Case slips back in.
- **Quotes:** full sentences, no ellipsis fragments, and the same attribution everywhere.
- **Variety:** the cover's artwork isn't repeated as the mock's hero, the mock has at least one illustration, and backgrounds, tiles and illustrations don't all reuse one picture of the mark.

## 2. Facts against the sources

- Every number, partner, work mode, offer, process step and claim appears in `facts.md` with its source. Re-fetch the source to check anything that's in doubt.
- Attributions are the same everywhere.
- Technical statements are true (logo source sizes, how the files were made).
- Token names in the book equal the names in the tokens file. Scale steps are even (`colour.py scale` shows L per step), and no alias hides a hue drift.
- Type specs printed in the book equal the token values. No sample hardcodes a size.
- Print values: no computed CMYK.
- Phone numbers and addresses follow national formatting. A legal footer has what the law requires (in the UK: the registered name, number and office).

## 3. Rendering

Use `shoot.cjs` at 1440 and 390 px:
- no horizontal overflow at 390 px (the script names the overflowing elements)
- the nav works below 1100 px
- misuse tiles show the whole logo
- diagram labels are readable
- illustration text is readable at its used size
- the mock's nav has a mobile menu
- content exists with JavaScript off
- there's a print stylesheet
- no console errors, no failed requests, and all fonts loaded

## 4. Missing

Check for each of these and add what applies, with real content or clearly marked templates:
- strategy: audiences, competitors and the difference, mission and values (marked *to confirm with the founders*)
- photography rules, including team headshots
- partner and co-branding rules
- chart and data-visualisation colours, and status colours
- UI states: inputs, focus, disabled, error, the mobile nav
- more page templates: a service page, case study, blog post, careers page, contact page, 404
- the layout section
- Office templates and fallback fonts
- social avatar, post types, any cover art (podcast, video), logo animation
- accessibility beyond contrast: alt text, link styling, focus visibility
- governance: an owner, a changelog, asset requests, a download pack
- the legal footer
- proof: real case studies with real numbers are worth more than any visual change, so recommend gathering them

## 5. Split what ages

Move one-off findings (the audit of the current site, process notes such as "99.3% pixel overlap") into the appendix and *Using this book*, so the standing rules stay true after the site is fixed.

## Fixing

- Back up the folder to scratch before the first edit.
- Fix in the generators (`build_assets`, `render_book`, the template) when they exist, then re-run. For direct edits to `index.html`, use an anchor script that fails on zero or several matches and keeps the file's line endings.
- Replace a value everywhere at once (for example a new midnight hex across every SVG), then grep to confirm that none of the old value is left.
- Re-run `check_book.py` and `shoot.cjs`, and look at the screenshots again.
- Report fixes grouped as: contradictions, facts, rendering, new sections, new files. Then *Please confirm* and *Not done*.
