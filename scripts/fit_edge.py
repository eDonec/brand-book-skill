import argparse
import math
import sys

import numpy as np
from PIL import Image


def parse_hex(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)])


def edge_points(a):
    arr = np.array(Image.open(a.image).convert("RGBA")).astype(int)
    mask = arr[:, :, 3] > 128
    if a.color:
        mask &= np.sqrt(((arr[:, :, :3] - parse_hex(a.color)) ** 2).sum(2)) <= a.tol
    pts = []
    if a.side in ("left", "right"):
        for y in range(a.y0, a.y1):
            xs = np.flatnonzero(mask[y, a.x0:a.x1])
            if xs.size:
                x = xs[0] if a.side == "left" else xs[-1] + 1
                pts.append((a.x0 + x, y + 0.5))
    else:
        for x in range(a.x0, a.x1):
            ys = np.flatnonzero(mask[a.y0:a.y1, x])
            if ys.size:
                y = ys[0] if a.side == "top" else ys[-1] + 1
                pts.append((x + 0.5, a.y0 + y))
    return np.array(pts, float)


def fit_line(p):
    c = p.mean(0)
    _, _, vt = np.linalg.svd(p - c)
    d = vt[0]
    resid = np.abs((p - c) @ np.array([-d[1], d[0]]))
    ang = math.degrees(math.atan2(-d[1], d[0])) % 180
    return c, d, ang, math.sqrt((resid ** 2).mean()), resid.max()


def fit_cubic(p):
    seg = np.sqrt(((p[1:] - p[:-1]) ** 2).sum(1))
    t = np.concatenate([[0], np.cumsum(seg)])
    t /= t[-1]
    p0, p3 = p[0], p[-1]
    b0, b1, b2, b3 = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
    rhs = p - np.outer(b0, p0) - np.outer(b3, p3)
    A = np.stack([b1, b2], 1)
    for _ in range(6):
        sol, *_ = np.linalg.lstsq(A, rhs, rcond=None)
        p1, p2 = sol
        curve = lambda tt: np.outer((1 - tt) ** 3, p0) + np.outer(3 * (1 - tt) ** 2 * tt, p1) + np.outer(3 * (1 - tt) * tt ** 2, p2) + np.outer(tt ** 3, p3)
        d1 = np.outer(3 * (1 - t) ** 2, p1 - p0) + np.outer(6 * (1 - t) * t, p2 - p1) + np.outer(3 * t ** 2, p3 - p2)
        err = curve(t) - p
        t = np.clip(t - (err * d1).sum(1) / np.maximum((d1 * d1).sum(1), 1e-9), 0, 1)
        b0, b1, b2, b3 = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        rhs = p - np.outer(b0, p0) - np.outer(b3, p3)
        A = np.stack([b1, b2], 1)
    resid = np.sqrt(((curve(t) - p) ** 2).sum(1))
    return p0, p1, p2, p3, math.sqrt((resid ** 2).mean()), resid.max()


def main():
    ap = argparse.ArgumentParser(description="Fit a straight line or a cubic Bezier to one edge of a logo shape")
    ap.add_argument("image")
    ap.add_argument("--side", choices=["left", "right", "top", "bottom"], required=True, help="which edge of the ink to sample inside the box")
    ap.add_argument("--x0", type=int, required=True)
    ap.add_argument("--x1", type=int, required=True)
    ap.add_argument("--y0", type=int, required=True)
    ap.add_argument("--y1", type=int, required=True)
    ap.add_argument("--color")
    ap.add_argument("--tol", type=float, default=90)
    ap.add_argument("--scale", type=float, default=1, help="divide output coordinates by this")
    ap.add_argument("--curve", action="store_true", help="fit a cubic instead of a line")
    ap.add_argument("--max-err", type=float, help="error that means split the box; default the larger of 1.5 px and 0.4%% of the edge length")
    ap.add_argument("--meet", help="another line as x0,y0,x1,y1 in output units; prints where the fitted line crosses it, for a sharp join")
    a = ap.parse_args()
    p = edge_points(a)
    if len(p) < 4:
        sys.exit("fewer than 4 edge points in the box: check the box and --side")
    s = a.scale
    if not a.curve:
        c, d, ang, rms, mx = fit_line(p)
        proj = (p - c) @ d
        e0, e1 = c + d * proj.min(), c + d * proj.max()
        print(f"line  {len(p)} pts  angle {ang:.2f} deg from horizontal  rms {rms:.2f}px  max {mx:.2f}px")
        print(f"M{e0[0] / s:.2f},{e0[1] / s:.2f} L{e1[0] / s:.2f},{e1[1] / s:.2f}")
        lim = a.max_err or max(1.5, 0.004 * float(proj.max() - proj.min()))
        if mx > lim:
            print(f"max error above {lim:.1f} px: the edge is curved or the box spans a corner; split it or use --curve")
        if a.meet:
            q = [float(v) * s for v in a.meet.split(",")]
            q0, qd = np.array(q[:2]), np.array(q[2:]) - np.array(q[:2])
            den = d[0] * qd[1] - d[1] * qd[0]
            if abs(den) < 1e-9:
                print("the lines are parallel")
            else:
                k = ((q0[0] - c[0]) * qd[1] - (q0[1] - c[1]) * qd[0]) / den
                x = c + d * k
                print(f"meets at {x[0] / s:.2f},{x[1] / s:.2f}")
    else:
        p0, p1, p2, p3, rms, mx = fit_cubic(p)
        f = lambda q: f"{q[0] / s:.2f},{q[1] / s:.2f}"
        print(f"cubic {len(p)} pts  rms {rms:.2f}px  max {mx:.2f}px")
        print(f"M{f(p0)} C{f(p1)} {f(p2)} {f(p3)}")
        lim = a.max_err or max(1.5, 0.004 * float(np.linalg.norm(p3 - p0)))
        if mx > lim:
            print(f"max error above {lim:.1f} px: split the edge at the point of greatest error and fit two cubics")


if __name__ == "__main__":
    main()
