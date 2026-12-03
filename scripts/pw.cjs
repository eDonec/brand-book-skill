const path = require("path");

function load() {
  const tries = [process.env.PLAYWRIGHT_CORE, "playwright-core", "playwright"].filter(Boolean);
  for (const t of tries) {
    try {
      return require(t).chromium;
    } catch {}
  }
  console.error(
    "playwright-core not found. In a scratch folder run: npm i playwright-core, then set PLAYWRIGHT_CORE=<that folder>/node_modules/playwright-core",
  );
  process.exit(2);
}

async function launch() {
  const chromium = load();
  try {
    return await chromium.launch();
  } catch {
    for (const channel of ["chrome", "msedge"]) {
      try {
        return await chromium.launch({ channel });
      } catch {}
    }
  }
  console.error("no browser: run npx playwright-core install chromium, or install Chrome");
  process.exit(2);
}

function fileUrl(p) {
  return "file:///" + path.resolve(p).replace(/\\/g, "/");
}

module.exports = { launch, fileUrl };
