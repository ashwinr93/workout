// A demo's frames beside what we say about it, so a session can check that the text matches the
// picture (palms up or down, where the other foot is, what one rep is), and a stamp once it has.
//   cd tests/e2e && node demo-text.mjs                       which demos are compared, changed or not yet compared
//   node demo-text.mjs [--out <dir>] [--n 12] <key|id> ...   writes <dir>/<key>-<n>.png per demo: frames across
//                                                            its trimmed span beside its name, kit and description
//   node demo-text.mjs --stamp [--note "…"] <key|id> ...     records that you compared them (tests/demo-stamps.json)
// A stamp is a hash of the demo's text and trim (demoStamp() in library.js). The self-test fails when a
// stamped demo's text or trim changes without a new stamp, so a text edit means looking again. --stamp
// refuses a demo whose sheet in <dir> wasn't made from its current text: look at the sheet first.
import fs from "node:fs";
import path from "node:path";
import { ROOT, app, allDemos, openPlayer } from "./ytframes.mjs";

const argv = process.argv.slice(2), opt = (f) => { const i = argv.indexOf(f); return i >= 0 ? argv[i + 1] : null; };
const OUT = path.resolve(opt("--out") || path.join(ROOT, "tests/e2e/demo-text"));
const N = +(opt("--n") || 12), NOTE = opt("--note"), STAMP = argv.includes("--stamp");
const only = argv.filter((a, i) => !a.startsWith("--") && !["--out", "--n", "--note"].includes(argv[i - 1]));
const FILE = path.join(ROOT, "tests/demo-stamps.json");
const stamps = fs.existsSync(FILE) ? JSON.parse(fs.readFileSync(FILE, "utf8")) : {};
const at = (d) => `${d.key}/${d.id}`;
const label = (d) => `${d.key}${app.EX[d.key].videos.length > 1 ? ` demo ${d.vi + 1}` : ""} (${d.id})`;
const demos = allDemos().map((d) => ({ ...d, stamp: app.demoStamp(d.key, d.vi) }));
const chosen = demos.filter((d) => only.includes(d.key) || only.includes(d.id));
for (const a of only) if (!demos.some((d) => d.key === a || d.id === a)) { console.log(`No exercise or demo "${a}"`); process.exit(1); }

if (!only.length) {                                   // status
  const state = (d) => (!stamps[at(d)] ? "not compared" : stamps[at(d)].stamp === d.stamp ? "compared" : "CHANGED since compared");
  for (const d of demos) if (stamps[at(d)]) console.log(`${state(d).padEnd(22)} ${label(d)}`);
  const n = demos.filter((d) => state(d) === "compared").length;
  console.log(`\n${n} of ${demos.length} demos compared with their text; ${demos.filter((d) => !stamps[at(d)]).length} not yet.`);
  process.exit(0);
}

if (STAMP) {
  let refused = 0;
  for (const d of chosen) {
    const made = path.join(OUT, `${d.key}-${d.vi + 1}.stamp`);
    if (!fs.existsSync(made) || fs.readFileSync(made, "utf8").trim() !== d.stamp) {
      console.log(`Not stamped: ${label(d)}: no sheet in ${OUT} from its current text and trim. Make one and look at it first.`);
      refused++; continue;
    }
    stamps[at(d)] = { stamp: d.stamp, compared: new Date().toISOString().slice(0, 10), ...(NOTE ? { note: NOTE } : {}) };
    console.log(`Stamped ${label(d)}`);
  }
  const sorted = Object.fromEntries(Object.entries(stamps).sort(([a], [b]) => a.localeCompare(b)));
  fs.writeFileSync(FILE, JSON.stringify(sorted, null, 1) + "\n");
  process.exit(refused ? 1 : 0);
}

// sheets: the demo's frames (evenly across its trimmed span) beside its text
fs.mkdirSync(OUT, { recursive: true });
const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
const line = (l, mistake) => { const [a, b] = app.lineParts(l); return `<li>${mistake ? "<i>Mistake:</i> " : ""}${esc(a)}${b ? ` <span style="color:#9a9">— ${esc(b)}</span>` : ""}</li>`; };
const part = (title, lines, mistake) => (lines.length ? `<h4>${title}</h4><ul>${lines.map((l) => line(l, mistake)).join("")}</ul>` : "");
const player = await openPlayer();
const sheet = await player.browser.newPage({ viewport: { width: 1440, height: 800 } });
for (const d of chosen) {
  const dur = await player.load(d);
  if (!dur) { console.log(`${label(d)}: didn't play`); continue; }
  const s = d.start || 0, e = Math.min(d.end || dur, dur - 0.3);
  const frames = [];
  for (let i = 0; i < N; i++) {
    const t = s + ((e - 0.3 - s) * i) / (N - 1), file = `${d.key}-${d.vi + 1}-${i}.jpg`;
    await player.frame(t, path.join(OUT, file));
    frames.push({ t, file });
  }
  const ex = app.EX[d.key], vr = app.variant(d.key, d.vi), desc = app.describe(d.key, d.vi), was = stamps[at(d)];
  const text = `<h2>${esc(vr.name)}</h2>
    <p>${esc(label(d))} · plays ${s}–${d.end ?? "end"} of ${dur.toFixed(0)} s · ${ex.time ? `hold ${ex.time} s` : `${ex.reps} ${ex.unit}`}</p>
    <p><b>You need:</b> ${esc(app.kitText(d.key, d.vi))}${vr.kitNote ? `, ${esc(vr.kitNote)}` : ""}</p>
    <p><b>Focus:</b> ${esc(desc.focus)}</p>
    ${part("Set up", desc.setup)}${part("Movement", desc.move)}${desc.rep ? `<h4>Rep</h4><ul>${line(desc.rep)}</ul>` : ""}
    ${part("Feel", desc.feel)}${part("Watch for", desc.watch, true)}
    <p style="color:#e9b86b"><b>Safety:</b> ${esc(desc.stop)}</p>
    <p style="color:#888">${desc.written ? "Written to the new standard" : "Old cues (first is the set-up)"} · stamp ${d.stamp}${was ? (was.stamp === d.stamp ? ` · compared ${was.compared}` : ` · CHANGED since compared ${was.compared}`) : " · not compared yet"}</p>`;
  const html = `<body style="margin:0;background:#1b1b1b;color:#ddd;font:15px/1.35 sans-serif;padding:10px;display:flex;gap:14px">
    <div style="width:470px;flex:none">${text}</div>
    <div style="display:grid;grid-template-columns:repeat(3,300px);gap:6px;align-content:start">${frames.map((f) =>
      `<figure style="margin:0"><img src="${f.file}" width="300"><figcaption>${f.t.toFixed(1)} s</figcaption></figure>`).join("")}</div>
    <style>h2{margin:0 0 4px} h4{margin:10px 0 2px;color:#fff} ul{margin:0;padding-left:18px} p{margin:6px 0}</style></body>`;
  const name = `${d.key}-${d.vi + 1}`;
  fs.writeFileSync(path.join(OUT, `${name}.html`), html);
  await sheet.goto(`file://${path.join(OUT, `${name}.html`)}`);
  await sheet.screenshot({ path: path.join(OUT, `${name}.png`), fullPage: true });
  fs.writeFileSync(path.join(OUT, `${name}.stamp`), d.stamp);
  console.log(`${label(d)} → ${path.join(OUT, `${name}.png`)}`);
}
await player.close();
