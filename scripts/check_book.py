import argparse
import glob
import html as htmllib
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

HEX = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def norm(h):
    h = h.lower().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h


def main():
    ap = argparse.ArgumentParser(description="Check a brand book folder: SVGs parse, links resolve, colours come from the tokens")
    ap.add_argument("book")
    ap.add_argument("--allow-gradients", action="store_true")
    ap.add_argument("--min-font", type=float, default=12, help="flag SVG text below this font-size (illustrations, backgrounds)")
    ap.add_argument("--extra", nargs="*", default=[], help="colours allowed beside the tokens and white and black, such as retired colours shown as swatches")
    ap.add_argument("--allow-amp", nargs="*", default=[], help="phrases that may keep '&', such as proper names")
    a = ap.parse_args()
    root = a.book
    problems = 0

    def report(kind, msg):
        nonlocal problems
        problems += 1
        print(f"[{kind}] {msg}")

    tokens = glob.glob(os.path.join(root, "assets", "*tokens*.css"))
    allowed = {norm(x) for x in ["#ffffff", "#000000", *a.extra]}
    if tokens:
        allowed |= {norm(h) for h in HEX.findall(open(tokens[0], encoding="utf-8").read())}
    else:
        report("tokens", "no assets/*tokens*.css found")

    svgs = glob.glob(os.path.join(root, "assets", "**", "*.svg"), recursive=True)
    stray = defaultdict(set)
    for p in svgs:
        rel = os.path.relpath(p, root)
        t = open(p, encoding="utf-8").read()
        try:
            ET.fromstring(t)
        except ET.ParseError as e:
            report("parse", f"{rel}: {e}")
        for h in HEX.findall(t):
            if norm(h) not in allowed:
                stray[norm(h)].add(rel)
        if not a.allow_gradients and re.search(r"<(linear|radial)Gradient", t):
            report("gradient", rel)
        if "/applications/" not in p.replace("\\", "/"):
            for fs in re.findall(r'<text[^>]*font-size="([\d.]+)"', t):
                if float(fs) < a.min_font:
                    report("small-text", f"{rel}: font-size {fs}")
                    break
        if re.search(r'\s(?:fill|stroke|stop-color)="var\(', t):
            report("var-attr", f"{rel}: var() in a presentation attribute renders black outside the book; use a token hex or a style property")
        if not re.search(r"<title\b", t):
            report("a11y", f"{rel}: no <title>")

    index = os.path.join(root, "index.html")
    if os.path.exists(index):
        html = open(index, encoding="utf-8").read()
        page_css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)) + "\n".join(re.findall(r'style="([^"]*)"', html))
        for h in HEX.findall(page_css):
            if norm(h) not in allowed:
                stray[norm(h)].add("index.html")
        if not a.allow_gradients:
            for g in re.findall(r"(?:linear|radial|conic)-gradient\([^;\"]{0,70}", page_css):
                print(f"[note] index.html gradient, fine only if hard-stopped: {g}")
        live = htmllib.unescape(re.sub(r"<(pre|code)\b.*?</\1>", "", html, flags=re.S))
        quoted = re.sub(r"<(script|style|pre|code|q|blockquote|del|s)\b.*?</\1>", " ", html, flags=re.S)

        def drop_before(m):
            t = m.group(0)
            th = re.search(r"<th[^>]*>(.*?)</th>", t, re.S)
            if th and re.match(r"\s*(before|current|today|the site|site copy|now)\b", re.sub(r"<[^>]+>", "", th.group(1)), re.I):
                t = re.sub(r"(<tr[^>]*>\s*)<td[^>]*>.*?</td>", r"\1", t, flags=re.S)
            return t

        quoted = re.sub(r"<table\b.*?</table>", drop_before, quoted, flags=re.S)
        text = htmllib.unescape(re.sub(r"<[^>]+>", " ", quoted))
        svg_text = " ".join(htmllib.unescape(" ".join(re.findall(r"<text[^>]*>([^<]*)", open(p, encoding="utf-8").read()))) for p in svgs)
        amp_text = text + " " + svg_text
        for phrase in a.allow_amp:
            amp_text = amp_text.replace(phrase, " ")
        for m in re.findall(r"\S+(?:\s\S+)?\s&\s\S+(?:\s\S+)?", amp_text)[:15]:
            print(f"[note] '&' in visible text (fine only if the house style or a proper name allows it): {m}")
        refs = set(re.findall(r'(?:src|href)="(?!https?:|#|mailto:|tel:|data:)([^"#?]+)', live))
        refs |= set(re.findall(r"url\((?!['\"]?(?:https?:|data:|#))['\"]?([^)'\"]+)", live))
        for r in sorted(refs):
            if not os.path.exists(os.path.join(root, r)):
                report("missing", f"index.html -> {r}")
        symbols = {}
        for tag in re.findall(r"<symbol\b[^>]*>", html):
            sid = re.search(r'id="([^"]+)"', tag)
            vb = re.search(r'viewBox="([^"]+)"', tag)
            if sid:
                symbols[sid.group(1)] = vb.group(1).split() if vb else None
        for m in re.finditer(r"<use\b[^>]*>", html):
            tag = m.group(0)
            ref = re.search(r'href="#([^"]+)"', tag)
            if not ref or ref.group(1) not in symbols:
                continue
            if re.search(r"\swidth=", tag) and re.search(r"\sheight=", tag):
                continue
            outer = list(re.finditer(r"<svg\b[^>]*>", html[: m.start()]))
            ovb = re.search(r'viewBox="([^"]+)"', outer[-1].group(0)) if outer else None
            if ovb and symbols[ref.group(1)] and ovb.group(1).split() == symbols[ref.group(1)]:
                continue
            line = html.count("\n", 0, m.start()) + 1
            report("unsized-use", f"index.html:{line} {tag[:90]} (outer viewBox differs from the symbol's: it will stretch)")
        for m in re.finditer(r"<img\b(?![^>]*\balt=)[^>]*>", html):
            report("a11y", f"index.html:{html.count(chr(10), 0, m.start()) + 1} img without alt")
        if "@media print" not in html:
            report("print", "index.html has no @media print")
        listed = set(re.findall(r'(assets/[^"\')\s]+\.svg)', html))
        for p in svgs:
            rel = os.path.relpath(p, root).replace("\\", "/")
            if rel not in listed:
                report("unlisted", f"{rel} is not linked from the book")
    else:
        report("missing", "index.html")

    for h, where in sorted(stray.items()):
        report("off-token", f"{h} in {', '.join(sorted(where))}")
    print(f"{len(svgs)} svg files checked, {problems} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
