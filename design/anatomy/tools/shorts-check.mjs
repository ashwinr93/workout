// Route B, stage 3a: the shorts cover the skin through every moment of all six exercises, as the player draws them
// (tools/shorts-check.html, in silent Chromium through tests/e2e/quiet.mjs), at the player's two sizes.
//   node design/anatomy/tools/shorts-check.mjs [<root served, default the repo>] [<tree under it, default design/anatomy>]
// e.g. the scan man in a staging checkout: node design/anatomy/tools/shorts-check.mjs <staging checkout> design/scan-body
// (the page itself is <root>/design/anatomy/tools/shorts-check.html; the tree's modules are loaded from <tree>).
// A fourth argument adds the picked man's preview switches to the page's URL (skin.mjs PREVIEW), e.g. "&hem=up&band=low".
// A moment fails where, inside the shorts as the solid body shows them, the player's picture shows more than LIMIT px of
// the inside of the skin or of bare skin (at 1 px per px), or any px of the inside of the skin anywhere (INSIDE: since
// stage 3a it shows only through an open window, and no window opens on it). Exits 1 if any moment fails.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import path from "node:path";
const here = path.dirname(fileURLToPath(import.meta.url)), repo = path.resolve(here, "../../.."), e2e = path.join(repo, "tests/e2e");
const { chromium } = createRequire(e2e + "/")("playwright");
const { launch } = await import(path.join(e2e, "quiet.mjs"));
const root = path.resolve(process.argv[2] || repo), tree = process.argv[3] || "design/anatomy", previews = process.argv[4] || "";
const EXS = ["sarow", "gobletsquat", "boxsquat", "rdl", "couch", "floorpress"], SIZES = [[565, 520], [450, 280]], LIMIT = 6, INSIDE = 0, port = 8871;
const server = spawn("python3", ["-m", "http.server", String(port), "--bind", "127.0.0.1"], { cwd: root, stdio: "ignore" });
const baseQ = tree === "design/anatomy" ? "" : "&base=" + encodeURIComponent(path.relative("design/anatomy/tools", tree) + "/");   // relative to the page, in tools/
let browser, failed = 0;
try {
  await new Promise((r) => setTimeout(r, 800));
  browser = await launch(chromium, { args: ["--use-angle=metal"] });
  console.log(`The shorts cover the skin (${tree}${previews}; fails over ${LIMIT} px of the inside of the skin or bare skin inside the shorts, or over ${INSIDE} px of the inside of the skin anywhere)`);
  for (const ex of EXS) for (const [W, H] of SIZES) {
    let r = null;
    for (let attempt = 0; attempt < 2 && !r; attempt++) {         // a second try when the local server resets a connection
      const page = await browser.newPage({ viewport: { width: W, height: H } }), errs = [];
      page.on("pageerror", (e) => errs.push(String(e)));
      await page.goto(`http://127.0.0.1:${port}/design/anatomy/tools/shorts-check.html?ex=${ex}&W=${W}&H=${H}${baseQ}${previews}`);
      await page.waitForFunction(() => document.body.dataset.done === "1", null, { timeout: 180000 }).catch((e) => errs.push(String(e)));
      if (!errs.length) r = await page.evaluate(() => window.SHORTS); else if (attempt) throw new Error(ex + ": " + errs.join("\n"));
      await page.close();
    }
    const bad = r.moments.filter((m) => m.tear > LIMIT || m.skin > LIMIT || m.inside > INSIDE), worst = r.moments.reduce((a, m) => (m.tear + m.skin > a.tear + a.skin ? m : a), { tear: 0, skin: 0 });
    const most = r.moments.reduce((a, m) => (m.inside > a.inside ? m : a), { inside: 0 });
    if (bad.length) failed++;
    console.log(`  ${bad.length ? "FAIL" : "ok  "}  ${ex} ${W}x${H}: ${r.moments.length} moments; worst ${worst.tear} px inside of the skin, ${worst.skin} px bare skin` +
      (worst.t !== undefined ? ` (${worst.part} at ${worst.t} s, u ${worst.u}, of ${worst.shorts} px of shorts)` : "") + (bad.length ? `; ${bad.length} moments over, from ${bad[0].t} to ${bad[bad.length - 1].t} s` : "") +
      `; inside of the skin anywhere: worst ${most.inside} px` + (most.t !== undefined ? ` (${most.part} at ${most.t} s)` : ""));
  }
} finally {
  if (browser) await browser.close();
  server.kill();
}
console.log(failed ? `${failed} failed` : "all passed");
process.exit(failed ? 1 : 0);
