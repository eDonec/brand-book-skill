---
name: brand-book
description: Builds a complete brand book for an existing company from whatever it already has - a live website, only a logo file, or documents such as slide decks, brochures, PDFs, Word files or photos of print. The output is one HTML book plus an assets kit - the logo retraced as SVG in every lockup, a tokens CSS file, colour, type, layout, voice and phrase rules, and new on-brand backgrounds, patterns, icons, illustrations and templates (cards, social, slides). The skill then critiques its own book and fixes it before handing it over. Use it WHENEVER the user asks for a brand book, brand guidelines, style guide, identity kit, visual identity, design language for a company, "retrace the logo in SVG", "build a brand kit from this site / logo / deck", or asks to critique, audit or refine an existing brand book.
---

# Brand book

Turns what a company already has into a brand system people can use: a single HTML book that states every rule, next to an `assets/` kit that obeys those rules. Two passes, always: **build**, then **critique and fix**. The first draft of a brand book always contradicts itself somewhere; the second pass finds that before the user does.

## Outcome

```
<slug>-brand-book/
  index.html                 the book: every rule, live samples, asset index
  assets/
    <slug>-tokens.css        single source of truth for colour, type, space, radius, shadow, motion
    logo/                    horizontal, stacked, mark, wordmark x full colour, reversed, one-colour dark, white; favicon, app icon; png/
    backgrounds/             hero and section backgrounds, dividers
    patterns/                seamless tiles
    icons/  icons/on-dark/   one stroke family, currentColor
    illustrations/           diagrams built from the brand's own shapes; charts
    applications/            business card (+ print/ with bleed), social post, OG image, LinkedIn banner, title slide; png/
```

Default location: `<slug>-brand-book/` in the parent of the current project, never inside a git repo, unless the user names a folder.

## Before you start

Settle these in one short exchange, only for what the request leaves open:
- **What is locked.** Often the logo and its colours are decided and must not change. Everything else is a proposal.
- **What the sources are** (see Intake). If only a logo is given, ask for one or two lines on what the company does and for whom, or the company name to look up. Voice and phrases can't come from pixels.
- **Language and spelling** (en-GB vs en-US), from the sources when obvious.

Then work without further questions until delivery.

## Workflow

Work in a scratch folder for downloads, intermediate images and generator scripts. Write the deliverables into the output folder. Generate assets and the book from scripts (Python or Node), not by hand-editing SVG: every later fix is then one edit and one re-run.

1. **Intake.** Pull every source into scratch and write `facts.md`: each fact with where it came from (URL, file, page). Read [references/intake.md](references/intake.md) for the method per source type: website, logo only, PDF, PPTX, DOCX, images of print. `scripts/extract.py` reads colours and fonts from images, CSS, PPTX/DOCX themes and PDFs.
2. **Logo geometry.** Retrace to SVG and prove the match: overlay the trace on the original, target IoU of 0.98 or more for each part. Read [references/logo.md](references/logo.md). Scripts: `edges.py`, `fit_edge.py` (geometric marks), `trace.py` (lettering), `overlay_iou.py`.
3. **Foundations, then logo files.** Measure the true colours, compute contrast and build even scales with `scripts/colour.py`, choose type, set the layout grid, and write the tokens file **before** any asset or page. Read [references/foundations.md](references/foundations.md). Then write the logo files (lockups, colour versions, favicon, app icon) from the step 2 paths and the token colours.
4. **Voice and phrases.** Principles, tone by context, words to use and avoid, house style, taglines, headlines, CTAs, boilerplate, and before/after rewrites of the real copy. Read [references/voice.md](references/voice.md).
5. **Extended assets.** Derive a motif from the mark's own geometry (its angle, its shape) and from the company's domain, then generate backgrounds, tiles, icons, illustrations, charts and application templates. Read [references/assets.md](references/assets.md).
6. **The book.** One HTML page from a template plus a render script that injects the token values, the logo paths and the asset grids, so the page holds its content with JavaScript off. Read [references/book.md](references/book.md) for the section list and the page rules.
7. **Verify.**
   - `python -I scripts/check_book.py <out> --extra <retired hexes shown as swatches> --allow-amp "<proper names with &>"` checks that SVGs parse, every referenced file exists, no colour falls outside the tokens, no `<use>` will stretch, there are no gradients unless allowed, SVG text isn't tiny, every SVG is linked, and there's a print stylesheet.
   - `node scripts/shoot.cjs <out>/index.html <shots> 1440,390` takes a screenshot of each section at desktop and phone width. It also reports console errors, failed requests, the elements that overflow sideways, the fonts loaded, and whether content depends on JavaScript.
   - Look at every screenshot yourself and fix what looks wrong.

### Script setup

The scripts live in `~/.claude/skills/brand-book/scripts/`:
- **Python:** the standard library and Pillow. In addition, `trace.py` and `fit_edge.py` need `numpy` (`trace.py` also needs `potracer`), and `extract.py` needs `pymupdf` for PDFs. Make one scratch venv for these: `python -m venv venv && venv/Scripts/python -m pip install potracer pillow numpy pymupdf`.
- **Node:** the `.cjs` scripts need `playwright-core`. Set `PLAYWRIGHT_CORE` to an existing install (search `node_modules` folders under the projects directory), or run `npm i playwright-core` in scratch. If no Playwright Chromium is installed, they fall back to installed Chrome or Edge.
8. **Critique and fix.** Read the whole book as a hostile reviewer, using [references/critique.md](references/critique.md): the book against its own rules, facts against the sources, rendering, and what's missing. Fix everything that doesn't touch a locked item, then re-run step 7.
9. **Deliver.** See Delivery below.

### When the user hands you an existing brand book

Run steps 7 and 8 only. Report the critique (what's wrong, how to improve, what's missing), then fix on request. Copy the whole folder to scratch as a backup before the first edit. Never change a locked item. Re-verify after fixing.

## Rules that hold throughout

- **Measured, not guessed.** Colours come from pixels and stylesheets, fonts from CSS, PDF font tables or theme XML, and logo geometry from edge scans. Write the source next to each value in `facts.md`.
- **Label every claim.** Each rule or line in the book is tagged *From the site/deck* or *Proposed*. Positioning, taglines, extended palettes and rewrites are proposals.
- **Never invent facts.** No numbers, client names, certifications, work modes ("remote-first"), processes or offers the sources don't state. A chart without real data has no numbers on its axes. Placeholder copy is marked as placeholder.
- **The tokens file is the single source.** Every colour in an SVG or in the page is a token value. Names in the book match token names exactly.
- **Flat by default.** No gradients, glows, blurs or drop shadows in assets unless the source brand uses them. Depth comes from solid layers and the motif.
- **One rule, one value.** When the book states a rule (opacity range, minimum text size, numerals, comma style, one accent per view), every sample, asset and template obeys it. The critique pass checks this.
- **Real company, local files.** The book carries a real organisation's branding, so keep it as local files. Don't publish it as a link unless the user asks.
- **Scripts:** write them with the Write tool, not heredocs, because shell heredocs mangle backslashes on Windows. Preserve the file's line endings (CRLF) when editing it with a script. Edit-by-anchor scripts must fail when an anchor is missing or matches more than once.

## Delivery

Report in this order:
1. Where the book is and how to open it.
2. How the logo was rebuilt and its measured match.
3. One line per section of what the book covers.
4. Problems found in the company's current material (the audit appendix).
5. What the user must confirm: every *Proposed* item that matters, legal details taken from public registers, and owner names left blank.
6. What was not done and why: Pantone matching needs a printed proof, outlining text needs a design tool, and so on.

## Gotchas

- Website builders (Webflow, Wix, Squarespace) serve the logo as raster with a `srcset`. Fetch the largest width for tracing.
- potracer traces `True` pixels as background. Pass the inverted mask (`Bitmap(~mask)`), or the first contour is a frame around the image. `trace.py` already does this.
- An SVG `<use>` with no width and height stretches the symbol to the whole viewBox, which crops or overflows it (this cropped the logo anatomy diagram once). Always size `<use>`.
- `vh` heights in a very tall headless window blow up. Cap hero heights, for example `min(88vh, 760px)`.
- Chrome's `--screenshot` always shoots from the top of the page. Use `shoot.cjs`, which screenshots each section element.
- Escape `&` in SVG `<text>`, or the file won't parse.
- LinkedIn, Open Graph and most social tools reject SVG. Export PNG with `scripts/svg2png.cjs` after the fonts have loaded.
- SVG templates with live text depend on the fonts being installed. Say so in the book.
- An SVG shown through `<img>` or `url()` can't load web fonts and renders in Arial. In the book, show text-bearing SVGs through their PNG export rather than inlining them all, which bloats the page.
- An SVG in `<img>` keeps its aspect ratio, so width and height can't stretch it. A "don't stretch" misuse tile needs a CSS transform.
- Logo and lockup SVG files need intrinsic `width` and `height` attributes as well as a viewBox. Without them, an `<img>` with `height:auto` in a flex or grid cell collapses to nothing.
- Page CSS selectors don't reach into a `<use>` shadow tree. To recolour a `<symbol>` per use, set CSS custom properties in the `<use>` element's `style` (`style="--mark:…"`) and read them inside the symbol (`fill="var(--mark)"` works only through a `style` property, not a presentation attribute in an external file). `check_book.py` flags `fill="var(` in SVG files.
- Run the skill's scripts with `python -I`. Your own generator scripts in scratch may import each other, so run them without `-I`. On Windows, set `PYTHONIOENCODING=utf-8` before printing page text, and give Python `C:/…` paths, not `/c/…`.
- Screenshots from `shoot.cjs` are very tall. Cut them into readable tiles with `python -I scripts/split_shots.py <shots folder>` before looking at them. The screenshot review finds layout bugs no script catches, so don't skip it.
- Keep the scratch folder outside any folder you've been told not to read. If the suggested scratchpad sits inside one, make your own under the system temp directory.
- A naive RGB-to-CMYK formula prints wrong. Leave CMYK and Pantone to a printer's proof and say so, rather than ship false numbers.
