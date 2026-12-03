# The book page

## Build

- `book.template.html` in scratch holds the page with placeholders such as `{{LOGO_PATHS}}`, `{{SWATCHES}}`, `{{SCALES}}`, `{{CONTRAST}}`, `{{ICONS}}`, `{{BACKGROUNDS}}`, `{{TILES}}` and `{{ASSET_INDEX}}`.
- `render_book.py` fills them at build time: it reads the tokens file for swatches, scales and contrast ratios (computed in Python, not in the browser), inlines the logo paths as `<symbol>`s, and lists the asset folders. The page's content then exists with JavaScript off, prints, and can't drift from the tokens.
- The page links `assets/<slug>-tokens.css` and uses only token variables in its own CSS. No loose hex values: the book's own status boxes use the status tokens.
- JavaScript is only for progressive extras: highlighting the current section in the nav, and copying a hex value on click.

## Sections

Each section opens with a claim as its H2 ("Orange moves, ink holds."), not a label ("Colour"). Tag items *From the site* or *Proposed*.

| # | id | Contents |
|---|---|---|
| | cover | the logo; the brand's claim or proposed tagline as the H1 (never the words "Brand book", which go in a small eyebrow above it); the version and date; a one-line scope; a hero background with clear space behind the text. The cover is the book's first impression, so give it the strongest artwork in the kit. On phones the art sits below the text, never behind it. |
| 01 | brand | what the company does, positioning, personality (3 or 4 traits with is / isn't), proof points with real attributions |
| 02 | logo | anatomy, lockups, colour versions, clear space and minimum size, misuse |
| 03 | colour | core, surfaces, support, status, proportion, scales, contrast pairs, print, retired colours |
| 04 | type | families and why, the scale with specs equal to the tokens, pairing rules, fallbacks |
| 05 | layout | grid, spacing scale, radius and shadow, breakpoints |
| 06 | voice | four principles, tone by context, words, house style |
| 07 | phrases | taglines, headlines, CTAs, boilerplate, rewrites |
| 08 | graphics | the motif, shape and depth, motion |
| 09 | icons | the set on light and on dark, the construction rules |
| 10 | backgrounds | backgrounds with use notes, seamless tiles |
| 11 | illustration | the illustrations, chart rules |
| 12 | photography | subjects, light, crop, team headshot spec, and what to avoid (stock keyboards). Rules only if the company has no photos |
| 13 | partners | naming partners, joint lockup, logo-use limits (if the company has partners or clients it names) |
| 14 | web | components (buttons, links, inputs with focus, disabled and error states, cards, nav with the mobile menu); a full homepage mock built only from the kit; a page structure map; an accessibility checklist |
| 15 | apps | print and profiles, the email signature snippet |
| 16 | assets | an index of every file with a download link |
| 17 | using | the owner (left blank to fill in), how to change a value (in the tokens, then re-render), how to request assets, how the logo files were made, a changelog |
| A | audit | appendix: what to fix first in the current material, dated, kept apart from the standing rules so the book doesn't age when the site is fixed |

Leave out sections that don't apply (partners) rather than padding them.

## Page rules

- **Desktop:** a sticky sidebar nav with numbered sections. **Below 1100 px:** a sticky top bar that scrolls sideways (`min-width:0` on the grid child and the list, or it overflows the page) and highlights the current section.
- Wide tables sit in an `overflow-x:auto` wrapper, so the page never scrolls sideways at 390 px.
- Cap the cover height (`min(88vh, 760px)`).
- Add a print stylesheet: hide the nav, avoid breaks inside cards and figures, show link URLs in the asset index.
- `text-wrap: balance` on headings. The body text meets the book's own minimum size, captions included.
- Every inline `<use>` has width and height.
- **Page weight:** keep `index.html` under about 200 KB. Show text-bearing SVGs through their PNG exports; inline only the logo symbols and small icons.
- **Downloads:** the render script also writes `<slug>-brand-assets.zip` (every file in `assets/`), linked at the top of the asset index.
- **Quoted source copy:** put copy quoted from the current site (a before/after table, an audit example) in `<q>`, `<del>`, or the first column of a table whose header starts with "Before" or "Current". `check_book.py` exempts these from the house-style checks.
- **Quotes:** use full sentences from the source, never fragments joined with ellipses. A quote that is too long is cut at a sentence boundary.
- **The homepage mock:**
  - It obeys every rule in the book. It is the first place the critique looks.
  - Its copy follows the house style, even where the live site doesn't. Service names written in Title Case or with "&" on the site get rewritten to sentence case and "and" in the mock and the illustrations, with the change noted in the rewrites table.
  - Its hero uses an illustration, not the cover's background.
