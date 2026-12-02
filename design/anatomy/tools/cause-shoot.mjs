// The cause test's stills (options/cause.html): each body (a, b, c, and the references d, e) standing, from the front and three-quarter, at
// 565x520 (2 pixels per px), drawn by tools/cause-still.html in a tree built by options/build-cause.sh, in silent
// Chromium (tests/e2e/quiet.mjs). Writes <out>/cause-<body>-<front|threeq>.jpg and <out>/cause.json (the widths).
//   node design/anatomy/tools/cause-shoot.mjs <tree from build-cause.sh> <out dir> [port]
import { spawn } from "node:child_process";
import { writeFileSync, mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import path from "node:path";
const here = path.dirname(fileURLToPath(import.meta.url)), e2e = path.resolve(here, "../../../tests/e2e");
const { chromium } = createRequire(e2e + "/")("playwright");
const { launch } = await import(path.join(e2e, "quiet.mjs"));
const [tree, out, port = "8791"] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const server = spawn("python3", ["-m", "http.server", port, "--bind", "127.0.0.1"], { cwd: tree, stdio: "ignore" });
const VIEWS = { front: -90, threeq: -45 }, W = 565, H = 520, k = 2, all = [];
let browser;
try {
  await new Promise((r) => setTimeout(r, 800));
  browser = await launch(chromium, { args: ["--use-angle=metal"] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: k });
  const errors = []; page.on("pageerror", (e) => errors.push(String(e)));
  for (const body of "abcde") for (const [view, yaw] of Object.entries(VIEWS)) {
    await page.goto(`http://127.0.0.1:${port}/design/anatomy/tools/cause-still.html?body=${body}&yaw=${yaw}&W=${W}&H=${H}&k=${k}`);
    await page.waitForFunction(() => document.body.dataset.done === "1" || window.__err, null, { timeout: 120000 });
    if (errors.length) throw new Error(errors.join("\n"));
    await page.locator("canvas").screenshot({ path: path.join(out, `cause-${body}-${view}.jpg`), type: "jpeg", quality: 88, scale: "device" });
    const m = await page.evaluate(() => window.CAUSE); all.push({ ...m, view }); console.log(body, view, JSON.stringify({ ...m, report: undefined }));
  }
  writeFileSync(path.join(out, "cause.json"), JSON.stringify(all, null, 1));
} finally {
  if (browser) await browser.close();
  server.kill();
}
