import argparse
from PIL import Image


def parse_hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def main():
    ap = argparse.ArgumentParser(description="Print ink runs per row (or per column) to measure logo geometry")
    ap.add_argument("image")
    ap.add_argument("--x0", type=int, default=0)
    ap.add_argument("--x1", type=int)
    ap.add_argument("--y0", type=int, default=0)
    ap.add_argument("--y1", type=int)
    ap.add_argument("--step", type=int, default=8)
    ap.add_argument("--columns", action="store_true")
    ap.add_argument("--color", help="only count pixels near this hex")
    ap.add_argument("--tol", type=float, default=80)
    a = ap.parse_args()
    im = Image.open(a.image).convert("RGBA")
    W, H = im.size
    px = im.load()
    x1 = a.x1 or W
    y1 = a.y1 or H
    target = parse_hex(a.color) if a.color else None

    def ink(x, y):
        p = px[x, y]
        if p[3] <= 128:
            return False
        if target is None:
            return True
        return sum((p[i] - target[i]) ** 2 for i in range(3)) ** 0.5 <= a.tol

    print("size", W, H)
    outer = range(a.x0, x1, a.step) if a.columns else range(a.y0, y1, a.step)
    inner = range(a.y0, y1) if a.columns else range(a.x0, x1)
    for o in outer:
        runs, start = [], None
        for i in inner:
            v = ink(o, i) if a.columns else ink(i, o)
            if v and start is None:
                start = i
            if not v and start is not None:
                runs.append((start, i - 1))
                start = None
        if start is not None:
            runs.append((start, inner[-1]))
        if runs:
            print(o, runs)


if __name__ == "__main__":
    main()
