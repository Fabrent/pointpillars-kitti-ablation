// Record the README media from the shipped viewer (index.html). Optional tool.
//
// Needs Node >= 18 and playwright-core with a Chromium build:
//   PLAYWRIGHT_CORE="$(npm root -g)/playwright-core/index.mjs" \
//   CHROMIUM_PATH=/path/to/chromium \
//   node tools/capture_media.mjs .media
//   python tools/make_gif.py .media docs/tour.gif
//
// The page is opened through file:// in an offline context. Any request that is not a
// file:// URL is aborted and makes the script fail, as does any console error or page error.
// Output: <out>/frame_NN.png, <out>/frames.json (file names and durations) and docs/detail.png.

import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const spec = process.env.PLAYWRIGHT_CORE || "playwright-core";
const { chromium } = await import(spec.startsWith("/") ? pathToFileURL(spec).href : spec);

const repo = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const out = resolve(process.argv[2] || join(repo, ".media"));
mkdirSync(out, { recursive: true });

const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
  headless: true,
  args: ["--no-sandbox"],
});
const context = await browser.newContext({
  viewport: { width: 1040, height: 900 },
  deviceScaleFactor: 1,
  reducedMotion: "reduce",
});
await context.setOffline(true);
const problems = [];
await context.route("**/*", (route) => {
  const url = route.request().url();
  if (url.startsWith("file:")) return route.continue();
  problems.push("blocked request: " + url);
  return route.abort();
});
const page = await context.newPage();
page.on("console", (m) => {
  if (m.type() === "error" || m.type() === "warning") problems.push(m.type() + ": " + m.text());
});
page.on("pageerror", (e) => problems.push("pageerror: " + e.message));
await page.goto(pathToFileURL(join(repo, "index.html")).href);
await page.waitForTimeout(300);

const box = async (selector) => page.locator(selector).evaluate((el) => {
  const r = el.getBoundingClientRect();
  return { top: r.top + window.scrollY, bottom: r.bottom + window.scrollY };
});
const width = 1040;
const hero = await box(".hero");
const method = await box("#method");
const lab = await box("#lab");
// One frame size for every frame: tall enough for the hero plus the stage panel, or for the
// results panel with its discrepancy note visible.
await page.selectOption("#cat", "Cyclist");
await page.selectOption("#source", "table");
const labTall = await box("#lab");
await page.selectOption("#cat", "Overall");
await page.selectOption("#source", "log");
const height = Math.ceil(Math.max(method.bottom - hero.top + 16, labTall.bottom - labTall.top + 32));

const frames = [];
let index = 0;
async function shot(top, duration) {
  const name = "frame_" + String(index++).padStart(2, "0") + ".png";
  await page.screenshot({
    path: join(out, name),
    fullPage: true,
    clip: { x: 0, y: Math.max(0, Math.floor(top)), width, height },
  });
  frames.push({ file: name, duration_ms: duration });
}

const heroTop = hero.top - 8;
const stages = page.locator("#stages button");
for (let i = 0; i < 4; i++) {
  await stages.nth(i).click();
  await shot(heroTop, 1000);
}
await stages.nth(4).click();
await shot(heroTop, 600);
await page.locator("#scene").focus();
for (let k = 0; k < 4; k++) {
  await page.keyboard.press("ArrowRight");
  await page.keyboard.press("ArrowRight");
  await shot(heroTop, 150);
}
await page.locator("#home").click();

const labTop = lab.top - 16;
await shot(labTop, 1300);
await page.selectOption("#cat", "Cyclist");
await shot(labTop, 1100);
await page.selectOption("#source", "table");
await shot(labTop, 1800);

// Static screenshot of the results explorer and the ledger in the default state.
await page.selectOption("#cat", "Overall");
await page.selectOption("#source", "log");
const ledger = await box("#evidence");
await page.screenshot({
  path: join(repo, "docs", "detail.png"),
  fullPage: true,
  clip: { x: 0, y: Math.floor(lab.top - 16), width, height: Math.ceil(ledger.bottom - lab.top + 32) },
});

writeFileSync(join(out, "frames.json"), JSON.stringify({ width, height, frames }, null, 2) + "\n");
await browser.close();
if (problems.length) {
  console.error(problems.join("\n"));
  process.exit(1);
}
console.log(`captured ${frames.length} frames of ${width} x ${height} px into ${out}; wrote docs/detail.png`);
