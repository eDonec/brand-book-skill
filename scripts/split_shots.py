import argparse
import glob
import os

from PIL import Image


def main():
    ap = argparse.ArgumentParser(description="Cut tall section screenshots into tiles small enough to read")
    ap.add_argument("shots")
    ap.add_argument("--out", help="folder for the tiles; default <shots>/tiles")
    ap.add_argument("--height", type=int, default=1600, help="tile height in px")
    ap.add_argument("--overlap", type=int, default=80)
    a = ap.parse_args()
    out = a.out or os.path.join(a.shots, "tiles")
    os.makedirs(out, exist_ok=True)
    n = 0
    for p in sorted(glob.glob(os.path.join(a.shots, "[0-9]*-*.png"))):
        im = Image.open(p)
        base = os.path.splitext(os.path.basename(p))[0]
        if im.height <= a.height:
            im.save(os.path.join(out, f"{base}.png"))
            n += 1
            continue
        y, i = 0, 1
        while y < im.height:
            im.crop((0, y, im.width, min(im.height, y + a.height))).save(os.path.join(out, f"{base}-{i:02d}.png"))
            n += 1
            i += 1
            y += a.height - a.overlap
    print(f"{n} tiles in {out}")


if __name__ == "__main__":
    main()
