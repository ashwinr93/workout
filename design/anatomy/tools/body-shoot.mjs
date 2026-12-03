// The fit body's stills (options/fit-body.html): any list of still pages, each served from its own tree (the real
// design/anatomy, or a variant tree from options/build-cause.sh or options/build-frame.sh), screenshot in silent Chromium
// (tests/e2e/quiet.mjs). A job is { tree, page (path and query under design/anatomy/, e.g. "tools/body-still.html?yaw=-90"),
// W, H, file }, with an optional "fitFrom": the file of an earlier job whose framing (window.CAUSE.fit) this page takes.
// Writes each <out>/<file> (JPEG, 2 pixels per px) and <out>/<name of the jobs file>.out.json (each page's window.CAUSE).
//   node design/anatomy/tools/body-shoot.mjs <jobs.json> <out dir>
import { spawn } from "node:child_process";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import path from "node:path";
const here = path.dirname(fileURLToPath(import.meta.url)), e2e = path.resolve(here, "../../../tests/e2e");
const { chromium } = createRequire(e2e + "/")("playwright");
const { launch } = await import(path.join(e2e, "quiet.mjs"));
const [jobsFile, out] = process.argv.slice(2), jobs = JSON.parse(readFileSync(jobsFile, "utf8")), k = 2;
mkdirSync(out, { recursive: true });
const trees = [...new Set(jobs.map((j) => path.resolve(j.tree)))], port = (t) => 8791 + trees.indexOf(path.resolve(t));
const servers = trees.map((t) => spawn("python3", ["-m", "http.server", String(port(t)), "--bind", "127.0.0.1"], { cwd: t, stdio: "ignore" }));
const results = {};
let browser;
try {
  await new Promise((r) => setTimeout(r, 800));
  browser = await launch(chromium, { args: ["--use-angle=metal"] });
  for (const j of jobs) {
    // a second try when a page fails: the local server now and then resets a connection under the page's many requests
    let page, errors;
    for (let attempt = 0; attempt < 2; attempt++) {
      page = await browser.newPage({ viewport: { width: j.W, height: j.H }, deviceScaleFactor: k });
      errors = []; page.on("pageerror", (e) => errors.push(String(e)));
      const f = j.fitFrom && results[j.fitFrom]?.fit, fit = f ? `&fit=${f.scale},${f.ox},${f.oy}` : "";
      const sep = j.page.includes("?") ? "&" : "?";
      await page.goto(`http://127.0.0.1:${port(j.tree)}/design/anatomy/${j.page}${sep}W=${j.W}&H=${j.H}&k=${k}${fit}`);
      await page.waitForFunction(() => document.body.dataset.done === "1", null, { timeout: 90000 }).catch((e) => errors.push(String(e)));
      if (!errors.length) break;
      console.log(j.file + ": failed, " + (attempt ? "giving up" : "trying again")); await page.close();
    }
    if (errors.length) throw new Error(j.file + ": " + errors.join("\n"));
    await page.locator("canvas").screenshot({ path: path.join(out, j.file), ...(j.file.endsWith(".png") ? { type: "png" } : { type: "jpeg", quality: 88 }), scale: "device" });
    results[j.file] = await page.evaluate(() => window.CAUSE || null);
    const r = results[j.file];
    console.log(j.file, r ? JSON.stringify({ shoulders: r.shoulders, waist: r.waist, waistNavel: r.waistNavel, hips: r.hips, thigh: r.thigh, height: r.height }) : "");
    await page.close();
  }
  writeFileSync(path.join(out, path.basename(jobsFile).replace(/\.json$/, "") + ".out.json"), JSON.stringify(results, null, 1));
} finally {
  if (browser) await browser.close();
  for (const s of servers) s.kill();
}
