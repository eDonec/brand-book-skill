import argparse
import sys

import numpy as np
from PIL import Image

try:
    import potrace
except ImportError:
    sys.exit("needs potracer: python -m venv venv && venv/Scripts/python -m pip install potracer pillow numpy")


def parse_hex(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)])


def main():
    ap = argparse.ArgumentParser(description="Trace one colour layer of a raster logo into an SVG path")
    ap.add_argument("image")
    ap.add_argument("out", help="output .svg (a .txt gets the bare path data)")
    ap.add_argument("--color", help="select pixels near this hex; default is every opaque pixel")
    ap.add_argument("--tol", type=float, default=90)
    ap.add_argument("--xmin", type=float, default=0)
    ap.add_argument("--xmax", type=float)
    ap.add_argument("--ymin", type=float, default=0)
    ap.add_argument("--ymax", type=float)
    ap.add_argument("--scale", type=float, default=1, help="divide coordinates by this")
    ap.add_argument("--dx", type=float, default=0)
    ap.add_argument("--dy", type=float, default=0)
    ap.add_argument("--turdsize", type=int, default=20)
    ap.add_argument("--alphamax", type=float, default=1.0)
    ap.add_argument("--opttolerance", type=float, default=0.2)
    ap.add_argument("--fill", default="#000000")
    a = ap.parse_args()

    arr = np.array(Image.open(a.image).convert("RGBA")).astype(int)
    H, W = arr.shape[:2]
    mask = arr[:, :, 3] > 128
    if a.color:
        d = np.sqrt(((arr[:, :, :3] - parse_hex(a.color)) ** 2).sum(2))
        mask &= d <= a.tol
    xmax = int(a.xmax) if a.xmax else W
    ymax = int(a.ymax) if a.ymax else H
    keep = np.zeros_like(mask)
    keep[int(a.ymin):ymax, int(a.xmin):xmax] = True
    mask &= keep
    if not mask.any():
        sys.exit("no pixels selected: check --color, --tol and the crop")

    plist = potrace.Bitmap(~mask).trace(turdsize=a.turdsize, alphamax=a.alphamax, opticurve=True, opttolerance=a.opttolerance)
    xs, ys = [], []

    def T(p):
        x = round(p.x / a.scale - a.dx, 2)
        y = round(p.y / a.scale - a.dy, 2)
        xs.append(x)
        ys.append(y)
        return f"{x:g},{y:g}"

    parts = []
    for curve in plist:
        s = ["M" + T(curve.start_point)]
        for seg in curve.segments:
            if seg.is_corner:
                s.append("L" + T(seg.c) + " L" + T(seg.end_point))
            else:
                s.append("C" + T(seg.c1) + " " + T(seg.c2) + " " + T(seg.end_point))
        parts.append(" ".join(s) + "Z")
    d = " ".join(parts)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if x0 <= -a.dx + 1 and y0 <= -a.dy + 1 and x1 >= W / a.scale - a.dx - 1:
        print("warning: the first contour spans the whole image; the mask may be inverted", file=sys.stderr)
    if a.out.endswith(".txt"):
        open(a.out, "w").write(d)
    else:
        vb = f"{x0:g} {y0:g} {x1 - x0:g} {y1 - y0:g}"
        open(a.out, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><path fill="{a.fill}" fill-rule="evenodd" d="{d}"/></svg>\n')
    print(f"contours {len(plist)}  bounds x {x0:g}..{x1:g}  y {y0:g}..{y1:g}  source {W}x{H}  path chars {len(d)}")


if __name__ == "__main__":
    main()
