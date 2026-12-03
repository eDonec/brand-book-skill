const fs = require("fs");
const path = require("path");
const { launch, fileUrl } = require("./pw.cjs");

const [, , html, outDir = ".", widthsArg = "1440,390"] = process.argv;
if (!html) {
  console.error("usage: node shoot.cjs <index.html> [outDir] [widths, e.g. 1440,390]");
  process.exit(1);
}
fs.mkdirSync(outDir, { recursive: true });

(async () => {
  const browser = await launch();
  const url = fileUrl(html);
  for (const w of widthsArg.split(",").map(Number)) {
    const page = await browser.newPage({ viewport: { width: w, height: 900 } });
    const errors = [];
    page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
    page.on("pageerror", (e) => errors.push(String(e)));
    page.on("requestfailed", (r) => errors.push("FAILED " + r.url()));
    await page.goto(url, { waitUntil: "networkidle" });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(400);
    const info = await page.evaluate(() => ({
      height: document.documentElement.scrollHeight,
      overflow: document.documentElement.scrollWidth - innerWidth,
      fonts: [...new Set([...document.fonts].filter((f) => f.status === "loaded").map((f) => `${f.family} ${f.weight}`))],
      culprits: (() => {
        const clipped = (e) => {
          for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) {
            const o = getComputedStyle(p).overflowX;
            if (o !== "visible") return true;
          }
          return false;
        };
        const name = (e) =>
          `${e.tagName.toLowerCase()}${e.id ? "#" + e.id : ""}${typeof e.className === "string" && e.className.trim() ? "." + e.className.trim().split(/\s+/).join(".") : ""}`;
        const where = (e) => (e.closest("section[id],header[id],aside,nav") || {}).id || "?";
        const out = [];
        for (const e of document.querySelectorAll("body *")) {
          if (e.closest("svg") || clipped(e)) continue;
          const r = e.getBoundingClientRect();
          if (r.right > innerWidth + 1) out.push(`${name(e)} right=${Math.round(r.right)} in #${where(e)}`);
          else if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX === "visible" && [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()))
            out.push(`${name(e)} text overflows its box by ${e.scrollWidth - e.clientWidth}px in #${where(e)}: "${e.textContent.trim().slice(0, 40)}"`);
        }
        return out.slice(0, 25);
      })(),
      sections: [...document.querySelectorAll("section[id]")].map((s) => s.id),
    }));
    console.log(`\n== ${w}px  height ${info.height}  horizontal overflow ${info.overflow}px`);
    console.log(`fonts loaded: ${info.fonts.join(", ") || "none"}`);
    console.log(`errors: ${errors.length ? errors.join(" | ") : "none"}`);
    if (info.culprits.length) console.log("overflowing:\n  " + info.culprits.join("\n  "));
    await page.screenshot({ path: path.join(outDir, `${w}-top.png`) });
    for (const id of info.sections) {
      const el = await page.$(`section[id="${id}"]`);
      if (!el) continue;
      const box = await el.boundingBox();
      if (!box || box.height < 2) continue;
      await el.screenshot({ path: path.join(outDir, `${w}-${id}.png`) });
    }
    console.log(`screenshots: ${info.sections.length + 1} in ${outDir}`);
    await page.close();
  }
  const ctx = await browser.newContext({ javaScriptEnabled: false });
  const p = await ctx.newPage();
  await p.goto(url, { waitUntil: "load" });
  const nojs = await p.evaluate(() => document.body.innerText.length);
  await ctx.close();
  const p2 = await browser.newPage();
  await p2.goto(url, { waitUntil: "networkidle" });
  const js = await p2.evaluate(() => document.body.innerText.length);
  console.log(`\ntext with JS on ${js} chars, off ${nojs} chars${js - nojs > 200 ? "  <- content depends on JavaScript" : ""}`);
  await browser.close();
})();
