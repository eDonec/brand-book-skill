const fs = require("fs");
const { launch } = require("./pw.cjs");

const args = process.argv.slice(2);
const cssIdx = args.indexOf("--css");
const css = cssIdx >= 0 ? fs.readFileSync(args.splice(cssIdx, 2)[1], "utf8") : "";
const scaleIdx = args.indexOf("--scale");
const scale = scaleIdx >= 0 ? Number(args.splice(scaleIdx, 2)[1]) : 1;
const jobs = [];
for (let i = 0; i + 3 < args.length; i += 4) {
  jobs.push({ svg: args[i], png: args[i + 1], w: args[i + 2], h: args[i + 3] });
}
if (!jobs.length || args.length % 4) {
  console.error("usage: node svg2png.cjs [--css tokens.css] [--scale 2] <in.svg> <out.png> <width|auto> <height|auto> [more quadruples...]");
  process.exit(1);
}

(async () => {
  const browser = await launch();
  const page = await browser.newPage({ deviceScaleFactor: scale });
  for (const j of jobs) {
    const src = fs.readFileSync(j.svg, "utf8");
    const vb = (src.match(/viewBox="([^"]+)"/) || [])[1];
    const [, , vw, vh] = vb ? vb.trim().split(/[\s,]+/).map(Number) : [];
    if (j.w === "auto" && j.h === "auto") [j.w, j.h] = [vw, vh];
    else if (j.w === "auto") j.w = Math.round((Number(j.h) * vw) / vh);
    else if (j.h === "auto") j.h = Math.round((Number(j.w) * vh) / vw);
    j.w = Number(j.w);
    j.h = Number(j.h);
    if (!j.w || !j.h) {
      console.error(`no size for ${j.svg}: give width and height, or a viewBox for auto`);
      process.exit(1);
    }
    const svg = src.replace(/<svg\b/, `<svg style="display:block;width:${j.w}px;height:${j.h}px"`);
    await page.setViewportSize({ width: j.w, height: j.h });
    await page.setContent(
      `<!DOCTYPE html><html><head><style>${css}</style><style>html,body{margin:0;background:transparent}</style></head><body>${svg}</body></html>`,
      { waitUntil: "networkidle" },
    );
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: j.png, omitBackground: true, clip: { x: 0, y: 0, width: j.w, height: j.h } });
    console.log("png", j.png);
  }
  await browser.close();
})();
