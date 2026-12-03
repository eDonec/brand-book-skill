# brand-book

A Claude Code skill that builds a complete brand book for an existing company from whatever it already has: a live website, only a logo file, or documents such as slide decks, brochures, PDFs and Word files.

The output is one HTML book and an assets kit:

- the logo retraced as SVG in every lockup and colour version, with a measured pixel match against the original
- a tokens CSS file that holds every colour, type, spacing, radius, shadow and motion value
- colour, type, layout, voice and phrase rules, each tagged as taken from the sources or proposed
- new backgrounds, seamless tiles, icons, illustrations and templates (business cards, social posts, share images, slides, an email signature), all drawn from the tokens
- an audit appendix of problems found in the company's current material

The skill then critiques its own book against its own rules and fixes what it finds before handing it over. It can also critique and refine a brand book you already have.

## Install

Clone the repository into your Claude Code skills folder:

```
git clone https://github.com/eDonec/brand-book-skill.git ~/.claude/skills/brand-book
```

Claude Code picks the skill up on the next session. Ask for a brand book, brand guidelines, a style guide or an identity kit, or ask it to retrace a logo in SVG.

## Requirements

- **Python 3** with Pillow. Logo tracing and edge fitting also need `numpy` and `potracer`, and reading PDFs needs `pymupdf`:

  ```
  python -m venv venv
  venv/Scripts/python -m pip install potracer pillow numpy pymupdf
  ```

  On macOS and Linux the interpreter is `venv/bin/python`.

- **Node.js** with `playwright-core`, for screenshots and PNG exports. Set `PLAYWRIGHT_CORE` to an existing install, or run `npm i playwright-core` in the working folder. Without a Playwright Chromium, the scripts fall back to an installed Chrome or Edge.

## Layout

| Path | What |
|---|---|
| `SKILL.md` | the workflow, the rules that hold throughout, delivery and gotchas |
| `references/intake.md` | reading a website, a logo, PDFs, PPTX, DOCX and photos of print |
| `references/logo.md` | retracing the logo, proving the match, the logo files |
| `references/foundations.md` | colour, contrast, scales, type, layout and the tokens file |
| `references/voice.md` | principles, tone, words, house style, phrases |
| `references/assets.md` | the motif, backgrounds, tiles, icons, illustrations, templates |
| `references/book.md` | the book's sections and page rules |
| `references/critique.md` | the critique pass |
| `scripts/extract.py` | colours and fonts from images, CSS, Office themes and PDFs |
| `scripts/edges.py`, `scripts/fit_edge.py` | edge scans and line or curve fits for geometric marks |
| `scripts/trace.py` | traces lettering to SVG paths with potrace |
| `scripts/overlay_iou.py` | pixel overlap of a trace against the original, with a diff image |
| `scripts/colour.py` | contrast ratios and OKLab colour scales |
| `scripts/check_book.py` | checks the finished book: SVGs, links, off-token colours, sizing, print styles |
| `scripts/shoot.cjs` | section screenshots at several widths, overflow, fonts, errors, JavaScript-off parity |
| `scripts/split_shots.py` | cuts tall screenshots into readable tiles |
| `scripts/svg2png.cjs` | PNG exports with the web fonts loaded |
| `scripts/pw.cjs` | shared Playwright launcher |

## Notes

- A brand book carries a real organisation's branding. Keep the output as local files unless the company has agreed to publish it.
- Proposals (taglines, extended palettes, rewrites) are labelled as such in the book, and the delivery report lists what the company must confirm.

## License

MIT. See [LICENSE](LICENSE).
