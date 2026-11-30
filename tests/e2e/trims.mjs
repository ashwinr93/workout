// Checks every demo's trim points: what the real YouTube player shows at a demo's start, a couple of
// seconds in, and just before its end. A start that lands on a logo, an intro or someone doing a
// different exercise looks like the wrong video for a moment (the owner took it for a bug), and an
// end on a "subscribe" card looks broken too. One row of frames per demo, several demos per sheet.
//   cd tests/e2e && node trims.mjs [--out <dir>] [--at 9,11,13] [ID ...]   (--at: frames at these seconds instead)
// Look at every row: the first frame should already show the exercise, the last one still show it.
// (To compare a demo's whole span with its text, use demo-text.mjs.)
import fs from "node:fs";
import path from "node:path";
import { ROOT, allDemos, openPlayer } from "./ytframes.mjs";

const argv = process.argv.slice(2), oi = argv.indexOf("--out"), ai = argv.indexOf("--at");
const AT = ai >= 0 ? argv[ai + 1].split(",").map(Number) : null;
const OUT = path.resolve(oi >= 0 ? argv[oi + 1] : path.join(ROOT, "tests/e2e/trims"));
const only = argv.filter((a, i) => !a.startsWith("--") && i !== oi + 1 && i !== ai + 1);
fs.mkdirSync(OUT, { recursive: true });

const demos = allDemos().filter((d) => !only.length || only.includes(d.id));
const player = await openPlayer();

const rows = [];
for (const d of demos) {
  const dur = await player.load(d);
  if (!dur) { rows.push({ d, error: "didn't play" }); console.log(d.key, d.id, "didn't play"); continue; }
  const s = d.start || 0, e = d.end || dur;
  const times = (AT || [s, s + 1, s + 2.5, e - 2, e - 0.6]).map((t) => Math.max(0, Math.min(t, dur - 0.3)));
  const frames = [];
  for (const t of times) {
    const file = `${d.id}-${t.toFixed(1)}.jpg`;
    await player.frame(t, path.join(OUT, file));
    frames.push({ t, file });
  }
  rows.push({ d, dur, frames });
  console.log(`${d.key}${d.vi ? ` (demo ${d.vi + 1})` : ""}  ${d.id}  start ${s}  end ${d.end ?? "(end)"}  of ${dur.toFixed(0)}s`);
}

// contact sheets: 12 demos per sheet, a row each
const label = (r) => `${r.d.key}${r.d.vi ? ` · demo ${r.d.vi + 1}` : ""} · ${r.d.name} · ${r.d.id} · start ${r.d.start ?? 0} · end ${r.d.end ?? "(end)"}${r.dur ? ` of ${r.dur.toFixed(0)}s` : ""}`;
const sheet = await player.browser.newPage({ viewport: { width: 1250, height: 800 } });
for (let n = 0; n * 12 < rows.length; n++) {
  const html = `<body style="margin:0;background:#1b1b1b;color:#ddd;font:13px sans-serif;padding:6px">` + rows.slice(n * 12, n * 12 + 12).map((r) =>
    `<div style="margin:4px 0 10px"><div style="margin-bottom:3px">${label(r)}</div>${r.error ? `<b style="color:#f66">${r.error}</b>` : `<div style="display:flex;flex-wrap:wrap;gap:4px">${r.frames.map((f) =>
      `<figure style="margin:0"><img src="${f.file}" width="240"><figcaption>${f.t.toFixed(1)}s</figcaption></figure>`).join("")}</div>`}</div>`).join("") + "</body>";
  fs.writeFileSync(path.join(OUT, `sheet-${n + 1}.html`), html);
  await sheet.goto(`file://${path.join(OUT, `sheet-${n + 1}.html`)}`);
  await sheet.screenshot({ path: path.join(OUT, `sheet-${n + 1}.png`), fullPage: true });
}
await player.close();
console.log(`\n${rows.length} demos → ${OUT}/sheet-*.png`);
