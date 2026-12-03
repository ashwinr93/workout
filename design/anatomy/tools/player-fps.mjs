// Route B, stage 3a: the app's player, live, its own count of frames on time (player.mjs stats().frames: the last 5 s),
// in silent Chromium through tests/e2e/quiet.mjs, the model's box at W x H, 2 px per px, the page's real clock.
//   node design/anatomy/tools/player-fps.mjs <base url of a served checkout> <ex,ex> <W>x<H> [<query, e.g. &body=scan>] [<at s,s>]
// Each exercise: wait until every moment is posed, restart the loop, read the count at the given seconds (default 6 and
// 12: the set-up and the turn, then the reps with the close view in).
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import path from "node:path";
const e2e = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../tests/e2e");
const { chromium } = createRequire(e2e + "/")("playwright");
const { launch } = await import(e2e + "/quiet.mjs");
const [base, exs, size, q = "", at = "6,12"] = process.argv.slice(2), [W, H] = size.split("x").map(Number);
const browser = await launch(chromium, { args: ["--use-angle=metal"] });
try {
  for (const key of exs.split(",")) {
    const page = await browser.newPage({ viewport: { width: Math.max(900, W + 20), height: Math.max(600, H + 20) }, deviceScaleFactor: 2 });
    await page.addInitScript(([W, H]) => {
      new MutationObserver(() => { const b = document.getElementById("model"); if (b && !b.dataset.sized) { b.dataset.sized = 1; b.style.cssText = `position:fixed;left:0;top:0;width:${W}px;height:${H}px;z-index:99999;display:flex;overflow:hidden`; } }).observe(document, { childList: true, subtree: true });
    }, [W, H]);
    await page.goto(`${base}/index.html?review=model:${key}${q}`, { waitUntil: "load" });
    await page.waitForFunction(() => typeof Model !== "undefined" && Model.ctl && Model.ctl.stats().posed !== null, null, { timeout: 90000 });
    await page.evaluate(() => Model.ctl.restart());
    let last = 0; const out = [];
    for (const s of at.split(",").map(Number)) { await page.waitForTimeout((s - last) * 1000); last = s; const f = await page.evaluate(() => Model.ctl.stats().frames); out.push(`${s} s: ${f.onTime}/${f.room} on time (${Math.round(f.onTime / f.room * 1000) / 10}%), every ${f.every} ms, worst ${f.worst} ms`); }
    console.log(key, q || "(default)", size, "|", out.join(" | "));
    await page.close();
  }
} finally { await browser.close(); }
