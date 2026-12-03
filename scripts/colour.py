import argparse
import math
from itertools import combinations


def rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def lin(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def srgb(v):
    v = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return round(min(1, max(0, v)) * 255)


def lum(h):
    r, g, b = (lin(v) for v in rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def to_oklab(h):
    r, g, b = (lin(v) for v in rgb(h))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return [
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    ]


def from_oklab(L, A, B):
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    b = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return "#%02X%02X%02X" % (srgb(r), srgb(g), srgb(b))


def hue(h):
    _, a, b = to_oklab(h)
    return (math.degrees(math.atan2(b, a)) + 360) % 360


def verdict(r):
    if r >= 7:
        return "AAA text"
    if r >= 4.5:
        return "AA text"
    if r >= 3:
        return "large text and graphics only"
    return "fails"


def cmd_contrast(a):
    pairs = [(f, b) for f in a.colours for b in a.on] if a.on else list(combinations(a.colours, 2))
    for f, b in pairs:
        r = ratio(f, b)
        print(f"{f.upper():8} on {b.upper():8} {r:6.2f}  {verdict(r)}")


def cmd_scale(a):
    steps = [int(s) for s in a.steps.split(",")]
    anchors = dict(zip([int(s) for s in a.anchors.split(",")], a.colours))
    if len(anchors) != len(a.colours):
        raise SystemExit("give one colour per anchor step")
    keys = sorted(anchors)
    print(f"{'step':>5}  hex      lum    okL    hue")
    for st in steps:
        if st in anchors:
            h = anchors[st].upper()
        else:
            lo = max([k for k in keys if k < st], default=keys[0])
            hi = min([k for k in keys if k > st], default=keys[-1])
            t = 0 if hi == lo else (st - lo) / (hi - lo)
            A, B = to_oklab(anchors[lo]), to_oklab(anchors[hi])
            h = from_oklab(*[x + (y - x) * t for x, y in zip(A, B)])
        mark = "*" if st in anchors else " "
        print(f"{st:>5}{mark} {h}  {lum(h):.3f}  {to_oklab(h)[0]:.3f}  {hue(h):5.1f}")


def cmd_info(a):
    for h in a.colours:
        L, A, B = to_oklab(h)
        print(f"{h.upper()}  lum {lum(h):.3f}  okL {L:.3f}  chroma {math.hypot(A, B):.3f}  hue {hue(h):.1f}  on white {ratio(h, '#FFFFFF'):.2f}  on black {ratio(h, '#000000'):.2f}")


def main():
    ap = argparse.ArgumentParser(description="Contrast ratios and perceptually even colour scales")
    sub = ap.add_subparsers(required=True)
    c = sub.add_parser("contrast", help="WCAG ratio for every pair, or every colour against each --on")
    c.add_argument("colours", nargs="+")
    c.add_argument("--on", nargs="*")
    c.set_defaults(fn=cmd_contrast)
    s = sub.add_parser("scale", help="OKLab interpolation between anchor colours")
    s.add_argument("colours", nargs="+", help="anchor colours, light to dark")
    s.add_argument("--anchors", required=True, help="the step of each anchor, e.g. 50,500,900")
    s.add_argument("--steps", default="50,100,200,300,400,500,600,700,800,900")
    s.set_defaults(fn=cmd_scale)
    i = sub.add_parser("info", help="luminance, OKLab lightness, chroma, hue")
    i.add_argument("colours", nargs="+")
    i.set_defaults(fn=cmd_info)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
