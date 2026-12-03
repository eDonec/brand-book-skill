import argparse
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}
OFFICE_EXT = {".pptx", ".docx", ".xlsx", ".potx", ".dotx"}
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def hexof(rgb):
    return "#%02X%02X%02X" % tuple(rgb[:3])


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def image(path, top, k, merge):
    from PIL import Image

    im = Image.open(path).convert("RGBA")
    b = im.tobytes()
    px = [tuple(b[i:i + 3]) for i in range(0, len(b), 4) if b[i + 3] >= 250]
    total = len(px)
    print(f"{path}: {im.size[0]}x{im.size[1]}, {total} opaque px")
    if not total:
        return
    if k:
        q = Image.new("RGB", (total, 1))
        q.putdata(px)
        q = q.quantize(colors=k, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()
        counts = Counter(q.getdata())
        for idx, n in counts.most_common(k):
            rgb = pal[idx * 3: idx * 3 + 3]
            print(f"  {hexof(rgb)}  {n:>9}  {100 * n / total:5.1f}%")
        return
    clusters = []
    for rgb, n in Counter(px).most_common(4000):
        for c in clusters:
            if dist(c["rgb"], rgb) <= merge:
                c["n"] += n
                break
        else:
            clusters.append({"rgb": rgb, "n": n})
    clusters.sort(key=lambda c: -c["n"])
    for c in clusters[:top]:
        print(f"  {hexof(c['rgb'])}  {c['n']:>9}  {100 * c['n'] / total:5.1f}%")


def css(path, top):
    t = open(path, encoding="utf-8", errors="replace").read()
    hexes = Counter()
    for h in re.findall(r"#[0-9a-fA-F]{3,8}\b", t):
        h = h.lower()
        if len(h) in (4, 5):
            h = "#" + "".join(ch * 2 for ch in h[1:])
        hexes[h] += 1
    rgbas = Counter(re.sub(r"\s+", "", m) for m in re.findall(r"rgba?\([^)]*\)", t))
    props = sorted(set(re.findall(r"(?<![\w-])(--[\w-]+)\s*:\s*([^;{}]+)(?=[;}])", t)))
    fonts = Counter(m.strip() for m in re.findall(r"font-family\s*:\s*([^;}]+)", t))
    print(f"{path}")
    print("  colours:")
    for h, n in hexes.most_common(top):
        print(f"    {h}  {n}")
    for h, n in rgbas.most_common(10):
        print(f"    {h}  {n}")
    print("  custom properties:")
    for k, v in props:
        print(f"    {k}: {v.strip()}")
    print("  font-family:")
    for f, n in fonts.most_common(15):
        print(f"    {n:>4}  {f}")
    imports = re.findall(r"fonts\.googleapis\.com/css2?\?[^\"')\s]+", t)
    for i in imports:
        print(f"  google fonts: {i}")


def office(path, top):
    z = zipfile.ZipFile(path)
    names = z.namelist()
    themes = [n for n in names if re.search(r"theme/theme\d*\.xml$", n)]
    print(f"{path}")
    for th in themes[:2]:
        root = ET.fromstring(z.read(th))
        print(f"  theme {th}")
        cs = root.find(f".//{A}clrScheme")
        if cs is not None:
            for el in cs:
                tag = el.tag.replace(A, "")
                val = None
                for c in el:
                    val = c.get("val") if c.tag == f"{A}srgbClr" else c.get("lastClr")
                print(f"    {tag:9} #{(val or '?').upper()}")
        for kind in ("majorFont", "minorFont"):
            f = root.find(f".//{A}{kind}/{A}latin")
            if f is not None:
                print(f"    {kind}: {f.get('typeface')}")
    body = [n for n in names if n.endswith(".xml") and re.search(r"(slides/slide|word/document|word/header|word/footer|slideMasters|slideLayouts|sheet)", n)]
    colours, faces = Counter(), Counter()
    for n in body:
        x = z.read(n).decode("utf-8", "replace")
        colours.update(v.upper() for v in re.findall(r'<a:srgbClr val="([0-9A-Fa-f]{6})"', x))
        colours.update(v.upper() for v in re.findall(r'w:color w:val="([0-9A-Fa-f]{6})"', x))
        faces.update(re.findall(r'<a:latin typeface="([^"]+)"', x))
        faces.update(re.findall(r'w:ascii="([^"]+)"', x))
    print("  colours used:")
    for c, n in colours.most_common(top):
        print(f"    #{c}  {n}")
    print("  typefaces used:")
    for f, n in faces.most_common(12):
        print(f"    {n:>4}  {f}")
    media = [n for n in names if "/media/" in n]
    print(f"  media ({len(media)}): " + ", ".join(os.path.basename(m) for m in media[:40]))
    if "styles.xml" in " ".join(names):
        s = z.read("word/styles.xml").decode("utf-8", "replace") if "word/styles.xml" in names else ""
        for sid, nm in re.findall(r'<w:style [^>]*w:styleId="([^"]+)"[^>]*>\s*<w:name w:val="([^"]+)"', s)[:20]:
            print(f"  style {sid}: {nm}")


def pdf(path, top, out):
    try:
        import pymupdf as fitz
    except ImportError:
        sys.exit("PDF needs PyMuPDF: python -m venv venv && venv/Scripts/python -m pip install pymupdf, then run this script with venv/Scripts/python")
    doc = fitz.open(path)
    fonts, fills = Counter(), Counter()
    os.makedirs(os.path.join(out, "pdf_images"), exist_ok=True)
    text = []
    saved = 0
    for i, page in enumerate(doc):
        for f in page.get_fonts(full=True):
            fonts[re.sub(r"^[A-Z]{6}\+", "", f[3])] += 1
        for d in page.get_drawings():
            if d.get("fill"):
                fills[hexof([round(v * 255) for v in d["fill"]])] += 1
        text.append(f"\n--- page {i + 1} ---\n" + page.get_text())
        for img in page.get_images(full=True):
            try:
                pix = fitz.Pixmap(doc, img[0])
                if pix.n - pix.alpha >= 4:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                pix.save(os.path.join(out, "pdf_images", f"p{i + 1}_{img[0]}.png"))
                saved += 1
            except Exception:
                pass
    open(os.path.join(out, "pdf_text.txt"), "w", encoding="utf-8").write("".join(text))
    print(f"{path}: {len(doc)} pages, {saved} images to pdf_images/, text to pdf_text.txt")
    print("  fonts:")
    for f, n in fonts.most_common(20):
        print(f"    {n:>4}  {f}")
    print("  vector fill colours:")
    for c, n in fills.most_common(top):
        print(f"    {c}  {n}")


def main():
    ap = argparse.ArgumentParser(description="Read brand colours and fonts from images, CSS/HTML, PPTX/DOCX themes and PDFs")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--k", type=int, default=0, help="quantise to k colours (photos, scans)")
    ap.add_argument("--merge", type=float, default=28, help="merge near-duplicate pixel colours within this RGB distance")
    ap.add_argument("--out", default=".", help="folder for PDF text and images")
    a = ap.parse_args()
    for f in a.files:
        ext = os.path.splitext(f)[1].lower()
        if ext in IMAGE_EXT:
            image(f, a.top, a.k, a.merge)
        elif ext in (".css", ".html", ".htm", ".svg"):
            css(f, a.top)
        elif ext in OFFICE_EXT:
            office(f, a.top)
        elif ext == ".pdf":
            pdf(f, a.top, a.out)
        else:
            print(f"{f}: unsupported type {ext}")


if __name__ == "__main__":
    main()
