// The app's player with the model, stills at set loop times, the model's box at exactly W x H (CSS px), 2 px per px
// (route B stage 3a; silent Chromium through tests/e2e/quiet.mjs).
//   node design/anatomy/tools/pshoot.mjs <jobs.json> <out dir>    jobs: [{ base, key, q, W, H, shots: [[t, file], ...] }]
// base: the served root (a checkout with app.js), q: more of the query (e.g. "&body=scan"); a file ending .png is lossless
// (for pixel proofs), else JPEG.
// The page's clock is Playwright's: it runs freely while the model loads and poses, then is paused; each still is the
// loop restarted and run forward t seconds, so every body is drawn at the same moment.
import { createRequire } from "node:module";
import { readFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
const e2e = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../tests/e2e");
const { chromium } = createRequire(e2e + "/")("playwright");
const { launch } = await import(e2e + "/quiet.mjs");
const [jobsFile, out] = process.argv.slice(2), jobs = JSON.parse(readFileSync(jobsFile, "utf8"));
mkdirSync(out, { recursive: true });
const browser = await launch(chromium, { args: ["--use-angle=metal"] });
try {
  for (const j of jobs) {
    let page, errs, got;
    for (let attempt = 0; ; attempt++) {
      page = await browser.newPage({ viewport: { width: Math.max(900, j.W + 20), height: Math.max(600, j.H + 20) }, deviceScaleFactor: 2 });
      errs = []; got = new Set(); page.on("pageerror", (e) => errs.push(String(e))); page.on("request", (r) => { const u = new URL(r.url()).pathname; if (/person\/skin|person-(body|head)-fittedLean/.test(u)) got.add(u); }); page.on("console", (m) => m.type() === "error" && errs.push(m.text()));
      await page.clock.install({ time: 1e12 });
      await page.addInitScript(([W, H]) => {
        new MutationObserver(() => { const b = document.getElementById("model"); if (b && !b.dataset.sized) { b.dataset.sized = 1; b.style.cssText = `position:fixed;left:0;top:0;width:${W}px;height:${H}px;z-index:99999;display:flex;overflow:hidden`; } }).observe(document, { childList: true, subtree: true });
      }, [j.W, j.H]);
      await page.goto(`${j.base}/index.html?review=model:${j.key}${j.q || ""}`, { waitUntil: "load" });
      const okay = await page.waitForFunction(() => typeof Model !== "undefined" && Model.ctl && Model.ctl.stats().posed !== null, null, { timeout: 90000 }).then(() => true, () => false);
      if (okay) break;
      console.log(j.key, j.q, "attempt", attempt, "failed:", errs.slice(0, 3).join(" | "), JSON.stringify(await page.evaluate(() => [typeof Model, typeof Model !== "undefined" && !!Model.ctl, typeof Model !== "undefined" && Model.want, document.getElementById("model")?.innerText, document.documentElement.dataset.review, location.href]).catch((e) => String(e))));
      await page.close(); if (attempt) throw new Error("gave up");
    }
    const st = await page.evaluate(() => Model.ctl.stats());
    if (st.size[0] !== j.W || st.size[1] !== j.H) throw new Error(`box ${st.size} not ${j.W}x${j.H}`);
    await page.clock.pauseAt(1e12 + 3.6e6);
    for (const [t, file] of j.shots) {
      await page.evaluate(() => Model.ctl.restart());
      await page.clock.runFor(Math.round(t * 1000));
      await page.waitForTimeout(150);
      await page.locator("#model").screenshot({ path: `${out}/${file}`, scale: "device", ...(file.endsWith(".png") ? { type: "png" } : { type: "jpeg", quality: 90 }) });
    }
    const files = [...got].sort();
    console.log(j.key, j.q || "(default)", j.W + "x" + j.H, "posed", Math.round(st.posed), "ms;", [...new Set(files)].join(" "), errs.length ? "ERRORS " + errs.join(" | ") : "");
    await page.close();
  }
} finally { await browser.close(); }
