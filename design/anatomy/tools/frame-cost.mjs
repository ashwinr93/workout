// Route B, stage 3a: the player's frame cost (tools/frame-cost.html, in silent Chromium through tests/e2e/quiet.mjs).
//   node design/anatomy/tools/frame-cost.mjs [<root served>] [<tree under it>] [<ex,ex>] [<W>x<H>] [<runs>]
// e.g. node design/anatomy/tools/frame-cost.mjs <staging checkout> design/scan-body sarow,rdl 565x520 3
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import path from "node:path";
const here = path.dirname(fileURLToPath(import.meta.url)), repo = path.resolve(here, "../../.."), e2e = path.join(repo, "tests/e2e");
const { chromium } = createRequire(e2e + "/")("playwright");
const { launch } = await import(path.join(e2e, "quiet.mjs"));
const root = path.resolve(process.argv[2] || repo), tree = process.argv[3] || "design/anatomy", exs = (process.argv[4] || "sarow,rdl").split(",");
const [W, H] = (process.argv[5] || "565x520").split("x").map(Number), runs = +(process.argv[6] || 3), port = 8872;
const server = spawn("python3", ["-m", "http.server", String(port), "--bind", "127.0.0.1"], { cwd: root, stdio: "ignore" });
const baseQ = tree === "design/anatomy" ? "" : "&base=" + encodeURIComponent(path.relative("design/anatomy/tools", tree) + "/");   // relative to the page, in tools/
let browser;
try {
  await new Promise((r) => setTimeout(r, 800));
  browser = await launch(chromium, { args: ["--use-angle=metal"] });
  for (const ex of exs) for (let run = 0; run < runs; run++) {
    let r = null;
    for (let attempt = 0; attempt < 2 && !r; attempt++) {         // a second try when the local server resets a connection
      const page = await browser.newPage({ viewport: { width: W, height: H } }), errs = [];
      page.on("pageerror", (e) => errs.push(String(e)));
      await page.goto(`http://127.0.0.1:${port}/design/anatomy/tools/frame-cost.html?ex=${ex}&W=${W}&H=${H}${baseQ}`);
      await page.waitForFunction(() => document.body.dataset.done === "1" || window.FAILED, null, { timeout: 180000 }).catch((e) => errs.push(String(e)));
      if (await page.evaluate(() => !!window.FAILED)) errs.push("page failed");
      if (!errs.length) r = await page.evaluate(() => window.COST); else if (attempt) throw new Error(ex + ": " + errs.join("\n"));
      await page.close();
    }
    console.log(JSON.stringify({ tree, ...r, run }));
  }
} finally {
  if (browser) await browser.close();
  server.kill();
}
