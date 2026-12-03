# Logo: retrace, prove, extend

## Choose the method per part

A logo usually has two parts that need different methods.

- **Geometric mark** (straight edges, a few arcs): rebuild it by hand from measurements. The result has fewer nodes, exact angles and symmetric curves, which a tracer won't give you.
  1. `python -I scripts/edges.py logo.png --x0 0 --x1 380 --step 8` prints the ink runs for each row (left and right edges). Use `--step 1` near corners and tips, and `--columns` for vertical runs.
  2. For each edge, fit it with `fit_edge.py`. Give it a box around one edge and the side of the ink to sample.
     - Straight edges: `fit_edge.py logo.png --side left --x0 0 --x1 110 --y0 50 --y1 145 --color "#hex" --scale 5` prints the angle, the error and an `M … L …` segment.
     - Curved edges: add `--curve` to get one cubic `C` segment, fitted by least squares with fixed endpoints.
     - If it warns that the maximum error is too high (the limit scales with the edge length), the box spans a corner: split it and fit each part. For a sharp corner, fit both edges as lines and pass one as `--meet x0,y0,x1,y1` to the other to get the exact join point.
  3. Join the segments at their intersections into one `path`, with `fill-rule="evenodd"` for counters. Round the coordinates to a clean unit (the source's pixels divided by a scale).
  4. Record the characteristic angles that the line fits report. They become the motif angles for backgrounds, dividers, bands and hatches. Round them in the book only when the rounding is under half a degree.
- **Wordmark or complex shapes**: trace them with potrace.
  1. Install it in a scratch venv: `python -m venv venv && venv/Scripts/python -m pip install potracer pillow numpy`.
  2. Use the largest raster available. Run `venv/Scripts/python scripts/trace.py logo4000.png word.svg --color "#1B2A41" --tol 90 --xmin 900 --scale 4`. `--color` selects the layer by colour distance, `--xmin`/`--xmax` crop to the part, and `--scale` divides coordinates to match the mark's units. The script writes an SVG with a tight viewBox and prints the contour count and the bounds.
  3. Check that the contour count makes sense: one per letter plus one per counter (the holes in a, e, o, D).
- **Already vector?** Take the vector: an SVG from the site, paths from a PDF (`page.get_drawings()`) or an EMF in a deck. Clean it rather than retracing.

## Prove the match

Render the assembled SVG at the original's pixel size and compare:

1. Write a one-line HTML page that places the SVG at the same offset and size as in the original image, and screenshot it (Chrome headless or `svg2png.cjs`).
2. `python -I scripts/overlay_iou.py original.webp render.png diff.png --split 400`. It prints the overall IoU and the IoU for each side of the split column (mark | wordmark), and writes a diff image: grey where both have ink, red where only the original does, blue where only the trace does.
3. Pass when every part is at 0.98 or more and the diff shows only one-pixel slivers along curves. Look at the diff image yourself. Fix any red or blue area thicker than an edge.

4. Run the proof again at the end on the shipped primary file (`assets/logo/<slug>-horizontal.svg`), not only on the working trace. Assembling the lockups (spacing, rounded coordinates, the viewBox) can move the parts after the first proof. To place the file, write a wrapper SVG the size of the original raster that nests it (`<svg width=W height=H><image href="…horizontal.svg" x=… y=… width=… height=…/></svg>`) at the offset and size of the original's ink box. Render the wrapper with `svg2png.cjs` and compare it with `overlay_iou.py` as in step 2.

Report the number from step 4 in the book ("matches the original at 99.3% of pixels") and in the delivery message.

## Files to produce

Produce these after the tokens file exists (end of the Foundations step): the colour versions use token values. Name them `<slug>-<variant>.svg`, each with a `<title>` and `role="img"`:

| File | Use |
|---|---|
| logo | full colour on light |
| logo-reversed | mark in colour, words in white, for dark |
| logo-dark (one colour) | single brand dark, for light backgrounds and on the accent colour |
| logo-white | single white, on photos and dark |
| logo-stacked, logo-stacked-reversed | square-ish spaces |
| mark, mark-dark, mark-white | avatars, favicon, small spaces |
| wordmark, wordmark-white | when the mark is already present nearby |
| favicon | simplified mark that reads at 16 px |
| app-icon | mark on a brand-coloured rounded square, 512 viewBox |
| png/ | mark-80 (email signature), app-icon-180 and 400 |

Check which colour version works on the accent colour by contrast, not by habit: a white logo on a light, bright accent can fall near 2:1, which fails even for graphics (3:1 is needed). The dark one-colour version usually wins there. Add the failing combination to Misuse.

## Rules the book's logo section must state

- **Anatomy:** a numbered diagram of the parts and their meaning, with the measured angle and the stem width as the clear-space unit. Size every `<use>` in the diagram; an unsized one stretches the mark and crops it.
- **Lockups** and when to use each.
- **Colour versions** on each allowed background.
- **Clear space** in units of a measured part (the stem width, the arrowhead height). **Minimum sizes** for screen in px and for print in mm, one for the full logo and one for the mark.
- **Misuse,** about eight tiles, each rendered at full size inside its tile and never cropped by the tile edge: stretched, rotated, recoloured, white logo on the accent, drop shadow, outlined, rebuilt in a font, crowded, rearranged, on a busy photo. A cropped misuse tile reads as a rendering bug.
- **How the files were made:** source file, size, method, IoU. Put this in the *Using this book* section, not in the logo rules.
