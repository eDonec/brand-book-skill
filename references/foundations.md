# Foundations: colour, type, layout, tokens

Write `assets/<slug>-tokens.css` at the end of this phase, before any asset or page. Everything later reads from it.

## Colour

1. **Core colours** come from the logo pixels (the most frequent opaque value of each cluster). Confirm them against the CSS custom properties and the document themes. Name them for the brand (for a freight company, "Signal Orange" and "Harbour Ink"), not generically.
2. **Contrast first:** `python -I scripts/colour.py contrast "#E4572E" "#FFFFFF" "#1B2A41" ...` prints every pair's WCAG ratio and verdict (AA text 4.5, large text 3, graphics 3). This settles most rules:
   - A bright accent usually fails as text on white (this orange on white is 3.68:1), so the book needs a darker accent step for links and small text on light.
   - Button text goes on the accent in whichever of white or the dark brand colour passes. Often the site's current button fails here: put that in the audit.
   - Text on dark may need a lighter accent step than the logo's accent: a light step for text, the logo colour for the mark and lines. State one rule for this and keep to it.
3. **Scales:** `python -I scripts/colour.py scale "#FDEEE9" "#E4572E" "#5A1A08" --anchors 50,500,900` interpolates in OKLab between fixed anchors, so the steps are even in perceived lightness. The output lists hex, relative luminance, OKLab L and hue.
   - Check that L falls steadily without plateaus. Two steps with the same L read as one colour.
   - Check the hue: a darkest step that drifts in hue (a navy turning violet) reads as another colour. Keep each scale within a few degrees of hue of its core colour.
4. **Roles** as tokens over the scales: text, text-muted, text-on-dark, text-muted-on-dark, link, link-on-dark, border, surface, surface-alt, surface-tint, surface-dark, surface-deepest, focus.
5. **Status colours** (error, warning, success, info, each with a 50 tint). They will be needed (form errors, the Don't boxes in the book itself), so define them rather than letting loose hex values appear.
6. **Chart colours:** after (the result, in the accent), before (the baseline, muted, dashed), two more series, and the grid. Plus on-dark variants.
7. **Proportion:** a 60/30/10-style split, shown as a bar.
8. **Retired colours:** colours the current material uses that the system drops (template leftovers, a stray orange). List each with where it appears and what replaces it.
9. **Print:** don't compute CMYK from RGB. Say that print colours need a spot match on a printed proof, and that very saturated screen colours may be out of gamut. Leave Pantone blank until it's proofed.

## Type

- Keep the typeface the company already uses when it's sound. Name what to drop (a second family loaded in 18 styles and barely used).
- Pair it with one family for a second voice only if the brand needs one, such as a mono for code, data and labels at a technical company.
- Prefer free fonts (Google Fonts) and name the system fallbacks for Office documents (Arial, Consolas), where web fonts aren't installed.
- Define the scale as tokens: display, h1 to h4, lead, body, small, caption, label. Give each its size (`clamp()` for the big ones, with the phone size stated), line height and tracking. The specs printed in the book must equal the token values, and every sample in the book uses the token, never a hardcoded size.
- Set a minimum body size and keep to it everywhere, including the book's own cards and captions.

## Layout

The book needs a section on this, not just tokens:
- the grid (columns, gutter, max container width, margins per breakpoint)
- the spacing scale (4 or 8 based), shown as bars
- the radius and shadow scales, and when each is used (for example: "a shadow means the thing moves on hover", and then no static shadows anywhere)
- breakpoints
- motion: durations and easing, and `prefers-reduced-motion`

## Tokens file shape

```css
@import url("https://fonts.googleapis.com/css2?family=...&display=swap");
:root {
  --xx-orange-50 ... --xx-orange-900;  --xx-orange: var(--xx-orange-500);
  --xx-ink-50 ... --xx-ink-900;        --xx-ink: var(--xx-ink-800);
  named aliases for the brand's own colour names, --xx-line, --xx-surface-alt ...
  status, chart, roles
  --xx-font-sans, --xx-font-mono; text sizes, leading, tracking
  --xx-space-1..10; --xx-radius-*; --xx-shadow-*; --xx-ease-*, --xx-dur-*
}
component classes: .xx-btn (primary, secondary, ghost, on-dark), .xx-link, .xx-eyebrow, .xx-container
```

Use a short prefix from the company name. Each alias points to a scale step rather than repeating a hex value, so a value lives in exactly one place.
