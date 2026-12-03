# Intake: getting facts out of each kind of source

Goal of this phase: a scratch folder holding every original file, plus `facts.md` listing what the company is, does and says, its logo files, colours, fonts and copy, each with its source. Later phases read `facts.md`, not memory.

Mixed inputs are normal: a logo plus a deck, a website plus a brochure. Run every route that applies, then reconcile them. When sources disagree (the deck's orange differs from the site's), the logo file wins for colour, the most recent official document wins for wording, and the book's audit appendix records the conflict.

## Website

1. Fetch the homepage with a browser user agent: `curl -sL -A "Mozilla/5.0" <url> -o dl/index.html`. List its `<link>` and `<script>` assets, `og:image`, the favicons and the `srcset` of the logo `<img>`.
2. Fetch the main stylesheet, the logo at its **largest** `srcset` width, any white or reversed logo variant, the favicons, the OG image and the service icons (often SVG already).
3. Fetch the main pages (services, about, contact, careers, any page in the nav) and extract the copy with a tag strip: headings, paragraphs, quotes and buttons. Save it all as `copy.md`, page by page.
   A tag strip misses what the browser hides or adds. Also open each main page in Playwright (through `scripts/pw.cjs`) and record the visible text, the elements with real content that are hidden (`offsetParent === null`), and the fonts actually used (`document.fonts` with `status === "loaded"`). That's how hidden sections and loaded-but-unused fonts show up.
4. Run `python -I scripts/extract.py dl/site.css`. It returns hex and rgba counts, CSS custom properties and `font-family` counts. Custom properties often name the brand colours (`--blue`, `--primary`). Colours with few uses are usually template leftovers and go on the *Retired* list.
5. Audit what the site hides or breaks, page by page. These go into the audit appendix, not into the rules:
   - **CSS:** rules with `display:none` on real content.
   - **Contrast:** buttons and text that fail it.
   - **Links:** links that go to the wrong page, and `mailto:` or `tel:` targets that differ from the address or number shown.
   - **Template leftovers:** placeholder people, filler numbers, demo pages left in the nav.
   - **Copy:** typos, mixed spelling variants, forced Title Case.
   - **Legal:** the legal entity named in the terms or privacy pages against the one in the footer, and a missing legal footer.
   - **Share metadata:** an off-message description or an undersized share image.
   - **Type:** fonts loaded but barely used.
6. For a limited company, look up the public register (Companies House in the UK) for the registered name, number and office that a legal footer needs. Mark the result *to confirm*: a name match is not proof that it's the same company.

## Logo only

The logo is the whole brief, so it gives more than colour:
- **Colours:** run `extract.py logo.png`. It returns the dominant opaque colours with pixel counts. Anti-aliasing produces near-duplicates; take the most frequent value of each cluster.
- **Geometry:** run `edges.py` (see logo.md). Measure the angles, stroke widths, corner radii and proportions. The mark's angle and shape become the motif for every background and illustration later.
- **Type cues:** is the wordmark custom, geometric, humanist or monospaced? That sets the type pairing.
- **Meaning:** what does the mark depict? An arrow, a letter, a shape from the domain? That gives the personality and often a tagline.
- **Ask** for one or two sentences on what the company does, for whom and where, or look the company up by name. If nothing comes back, write the voice and phrase sections as clearly labelled templates with placeholders. Don't invent a business.
- A low-resolution logo (under about 400 px wide) traces poorly. Ask for a larger file or a vector, or rebuild the mark geometrically from measurements (logo.md).

## PDF (brochure, report, old guidelines, a deck exported to PDF)

- Run `python -I scripts/extract.py file.pdf`. It needs PyMuPDF (`pip install pymupdf` in a scratch venv). It lists the embedded font names per page (these are the real typefaces, often with weights), the most-used fill colours of vector drawings, and the page text, and it extracts embedded images to `pdf_images/`.
- Render each page to PNG to look at the layout (PyMuPDF `page.get_pixmap(dpi=110)`). Read the pages: grid, margins, how photos are used, recurring shapes.
- Old brand guidelines inside a PDF are the strongest source of all. Take their rules as *From the guidelines* and only fill gaps.
- Vector logos inside a PDF can be pulled directly: `page.get_drawings()` returns paths. Often cleaner than tracing a raster.

## PPTX (slide decks)

- Run `python -I scripts/extract.py deck.pptx`. It uses only the standard library. It reads the theme's colour scheme (`dk1`, `lt1`, `dk2`, `lt2`, `accent1` to `accent6`, `hlink`) and its major and minor fonts, counts the colours and fonts actually used on slides, and lists the media files.
- The theme is what the designer set up; the per-slide counts show what people actually use. Big differences go into the audit.
- Copy the logo from `ppt/media/` (often an EMF or a PNG; EMF needs conversion, so ask for a vector if it's the only copy). Collect the slide text as copy.

## DOCX (letterheads, proposals, company profiles)

Same script and same theme XML (`word/theme/theme1.xml`), plus the named styles in `word/styles.xml` (Heading 1, body). The letterhead header often holds the logo and the legal footer text.

## Images of print (photos or scans of brochures, cards, signage)

- `extract.py photo.jpg --k 8` clusters the colours. Photos shift colour with light and camera, so treat the result as approximate: prefer the logo file or a digital document for exact values, and say which colours were taken from photos.
- Identify typefaces visually by naming the closest family and its style (geometric sans, slab serif). Say it's an identification, and propose a licence-free equivalent.

## Writing facts.md

Example, for a fictional freight company:

```
## Company
- What it does: "Same-day freight across the North West" (about page)
- Audience: ...
- Proof: quote, named person, role, organisation (home page)
## Logo
- Files: logo.png 4000 px (srcset max), white variant, favicon 192 px
## Colour
- #E4572E orange: 61% of logo ink, --brand-orange in CSS, 14 uses
## Type
- Work Sans: 31 font-family uses in CSS; Lato: 2 uses, 12 styles loaded
## Copy
- Hero: "..."
## Issues found
- Client logos hidden by .clients{display:none}
## To confirm
- Registered company number 01234567 (public register, name match only)
```
