import argparse

import numpy as np
from PIL import Image


def parse_hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def flat(path, size, bg):
    im = Image.open(path).convert("RGBA")
    if size and im.size != size:
        im = im.resize(size, Image.LANCZOS)
    base = Image.new("RGBA", im.size, bg + (255,))
    base.alpha_composite(im)
    return np.array(base.convert("RGB")).astype(int)


def main():
    ap = argparse.ArgumentParser(description="Compare a retraced logo render with the original raster")
    ap.add_argument("original")
    ap.add_argument("render")
    ap.add_argument("diff", help="output diff image: grey both, red original only, blue trace only")
    ap.add_argument("--bg", default="#FFFFFF", help="background both images are flattened on")
    ap.add_argument("--threshold", type=float, default=90, help="RGB distance from bg that counts as ink")
    ap.add_argument("--split", type=int, nargs="*", default=[], help="x columns that separate parts, e.g. mark | wordmark")
    a = ap.parse_args()
    bg = parse_hex(a.bg)
    o = flat(a.original, None, bg)
    r = flat(a.render, (o.shape[1], o.shape[0]), bg)
    b = np.array(bg)
    io = np.sqrt(((o - b) ** 2).sum(2)) > a.threshold
    ir = np.sqrt(((r - b) ** 2).sum(2)) > a.threshold

    def iou(x, y):
        u = (x | y).sum()
        return (x & y).sum() / u if u else 1.0

    print(f"IoU {iou(io, ir):.4f}  original-only px {(io & ~ir).sum()}  trace-only px {(ir & ~io).sum()}")
    cuts = [0] + sorted(a.split) + [o.shape[1]]
    if a.split:
        for i in range(len(cuts) - 1):
            s = slice(cuts[i], cuts[i + 1])
            print(f"  part {i + 1} x {cuts[i]}..{cuts[i + 1]}  IoU {iou(io[:, s], ir[:, s]):.4f}")
    d = np.full(o.shape, 255, dtype=np.uint8)
    d[io & ir] = (200, 200, 200)
    d[io & ~ir] = (230, 0, 0)
    d[ir & ~io] = (0, 60, 230)
    Image.fromarray(d).save(a.diff)


if __name__ == "__main__":
    main()
