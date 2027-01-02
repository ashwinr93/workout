// Picture and coach together, filmed: plays each demo that has `sync` marks (library.js) in the real app with the
// real YouTube player, from its Up next into its first minute, and saves what's on screen as each line is said.
//   cd tests/e2e && node follow.mjs [--out <dir>] [--base <url>] [--browser chromium|firefox] [key|id ...]
// → <dir>/<key>-<n>.png (its nth demo): a row per line, frames just after it starts, a second in and near its end, each with the video's
//   second; and in the terminal, how long each jump took. Read a row as a beginner: does the picture show the line?
// Timed exercises (holds, stretches) run on a clock, so theirs is a strip instead: a frame a second from the first
// set-up line to the end of the second hold (two sides, or two sets), each with the clock, the video's second and what
// the coach is saying. Read it as someone getting into position: getting in, then the hold as "Go." comes.
// A demo named here is filmed with or without marks.
// All the demos play at once, so it takes about as long as one (a minute and a half).
import fs from "node:fs";
import path from "node:path";
import * as playwright from "playwright";
import { launch } from "./quiet.mjs";
import { ROOT, app, allDemos } from "./ytframes.mjs";
import http from "node:http";

const argv = process.argv.slice(2), opt = (f, d) => { const i = argv.indexOf(f); return i >= 0 ? argv[i + 1] : d; };
const OUT = path.resolve(opt("--out", path.join(ROOT, "tests/e2e/follow"))), engine = opt("--browser", "chromium");
const only = argv.filter((a, i) => !a.startsWith("--") && !["--out", "--base", "--browser"].includes(argv[i - 1]));
const demos = allDemos().filter((d) => (only.length ? only.includes(d.key) || only.includes(d.id) : d.sync)).map((d) => ({ ...d, timed: !!app.EX[d.key].time }));
if (!demos.length) { console.log("No such demo", only.join(" ")); process.exit(1); }
fs.mkdirSync(OUT, { recursive: true });

const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".m4a": "audio/mp4", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webmanifest": "application/manifest+json" };
let base = opt("--base"), server;
if (!base) {
  server = http.createServer((req, res) => {
    const f = path.join(ROOT, decodeURIComponent(new URL(req.url, "http://x").pathname).replace(/\/$/, "/index.html"));
    if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { "Content-Type": TYPES[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res);
  });
  await new Promise((r) => server.listen(0, r)); base = `http://localhost:${server.address().port}/`;
}
const browser = await launch(playwright[engine], engine === "chromium" ? { channel: "chrome", args: ["--autoplay-policy=no-user-gesture-required"] }
  : engine === "firefox" ? { firefoxUserPrefs: { "media.autoplay.default": 0, "media.autoplay.blocking_policy": 0 } } : {});
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function film(d) {
  const page = await (await browser.newContext({ viewport: { width: 852, height: 393 } })).newPage();
  await page.goto(base);
  for (let i = 0; i < 100 && !(await page.evaluate(() => (Video.load(), Video.ready) && Object.keys(Voice.manifest).length > 0)); i++) await sleep(200);
  const amount = !d.timed ? "3x10" : app.EX[d.key].perSide ? "1x30s" : "2x30s";
  await page.evaluate(({ key, vi, amount }) => {
    store.set("demos", { [key]: vi });
    window.JUMPS = []; const seek = Video.yt.seekTo.bind(Video.yt); let from = 0;
    Video.yt.seekTo = (t, a) => { from = performance.now(); JUMPS.push({ t, ms: null }); seek(t, a); };
    const landed = Video.landed; Video.landed = function () { const j = JUMPS.at(-1); if (j && j.ms == null) j.ms = Math.round(performance.now() - from); landed.call(this); };
    UI.openDay(parsePlan(`v1/t:T/mon:A:${key}.${amount}`).plan.days[0]);
    const go = document.createElement("button"); go.id = "film-go"; go.style.cssText = "position:fixed;inset:0;z-index:9999;opacity:0";
    go.onclick = () => { go.remove(); Workout.start({ warm: false, cool: false, label: "film" }); }; document.body.append(go);
  }, { ...d, amount });
  await page.click("#film-go"); await page.mouse.move(840, 385);      // off the video: hovering shows its controls
  if (d.timed) return strip(d, page);
  const desc = app.describe(d.key, d.vi), last = app.SAY.line(d.key, desc.rep ? "rep" : "move", desc.rep ? 0 : desc.move.length - 1, d.vi);
  const rows = [], t0 = Date.now(); let seen = null;
  const now = () => page.evaluate(() => ({ text: Voice.playing ? Voice.line.texts[Voice.line.at - 1] : null, part: Voice.playing ? Voice.line.show?.[0] : null, i: Voice.line?.show?.[1], t: Video.yt.getCurrentTime?.() || 0, phase: Workout.step()?.type }));
  const shoot = async (row) => { const s = await now(); row.shots.push({ t: s.t, img: (await page.screenshot({ type: "jpeg", quality: 60 })).toString("base64") }); };
  while (Date.now() - t0 < 110000) {
    const s = await now();
    if (s.part && s.text !== seen) {
      seen = s.text; const row = { ...s, mark: [d.sync.at[s.part]?.[s.i] ?? []].flat().join(" / "), shots: [] }; rows.push(row);
      await sleep(150); await shoot(row); await sleep(800); await shoot(row); await sleep(1300); await shoot(row);
      if (s.text === last) { await sleep(6000); const quiet = { text: "(six seconds later)", part: "after", shots: [] }; rows.push(quiet); await shoot(quiet); await sleep(900); await shoot(quiet); await sleep(900); await shoot(quiet); break; }
    }
    await sleep(80);
  }
  const jumps = await jumpsOf(page);
  const sheet = await browser.newPage({ viewport: { width: 1500, height: 800 } });
  await sheet.setContent(`<body style="margin:0;background:#1b1b1b;color:#ddd;font:15px/1.35 sans-serif;padding:10px"><h2 style="margin:0 0 8px">${d.name}</h2>${rows.map((r) =>
    `<div style="display:grid;grid-template-columns:250px repeat(3,400px);gap:8px;margin-bottom:8px"><div><b>${r.part}${r.mark ? ` · shown at ${r.mark} s` : ""}</b><br>${r.text}</div>${r.shots.map((s) =>
      `<div><img width="400" src="data:image/jpeg;base64,${s.img}"><br>${s.t.toFixed(1)} s</div>`).join("")}</div>`).join("")}</body>`);
  await sheet.screenshot({ path: path.join(OUT, `${d.key}-${d.vi + 1}.png`), fullPage: true });
  console.log(`${d.key} ${d.vi + 1}: ${rows.length - 1} lines → ${path.join(OUT, `${d.key}-${d.vi + 1}.png`)}\n${jumps}`);
}
// The jumps the picture made and any trouble it had; the page is done with
async function jumpsOf(page) {
  const jumps = await page.evaluate(() => JUMPS), errors = await page.evaluate(() => Diag.lines.filter((l) => /stuck|stalled|reloaded|error/.test(l)));
  await page.context().close();
  return `  jumps (to second: ms): ${jumps.map((j) => `${j.t}: ${j.ms ?? "never landed"}`).join(", ")}${errors.length ? `\n  ${errors.join("\n  ")}` : ""}`;
}
// Timed: a frame a second, from the first set-up line to the end of the second hold
async function strip(d, page) {
  const cells = [], t0 = Date.now(); let next = 0;
  while (Date.now() - t0 < 200000) {
    const s = await page.evaluate(() => ({ step: Workout.step()?.type, phase: Workout.timer.phase, left: Workout.timer.left || 0, t: Video.yt.getCurrentTime?.() || 0,
      setup: Voice.playing && Voice.line.show?.[0] === "setup", say: Voice.playing ? Voice.line.texts[Voice.line.at - 1] : "", over: $("stage").hidden }));
    if (s.over) break;
    if ((cells.length || s.setup) && Date.now() >= next) {
      next = Date.now() + 950;
      const clip = await page.evaluate(() => { const b = $("yt").getBoundingClientRect(); return { x: b.x, y: b.y, width: b.width, height: b.height }; });
      if (!clip.width) break;                              // the workout has just ended
      cells.push({ ...s, img: (await page.screenshot({ type: "jpeg", quality: 55, clip })).toString("base64") });
    }
    await sleep(60);
  }
  const jumps = await jumpsOf(page), names = { next: "up next", swap: "changing sides", rest: "resting", hold: "HOLD" };
  const sheet = await browser.newPage({ viewport: { width: 1600, height: 800 } }), file = path.join(OUT, `${d.key}-${d.vi + 1}.png`);
  await sheet.setContent(`<body style="margin:0;background:#1b1b1b;color:#ddd;font:12px/1.25 sans-serif;padding:8px"><h2 style="margin:0 0 6px">${d.name}</h2><div style="display:grid;grid-template-columns:repeat(8,1fr);gap:5px">${cells.map((c) =>
    `<div style="border-top:3px solid ${c.phase === "hold" ? "#3ddc97" : "#e9b86b"}"><img style="width:100%;display:block" src="data:image/jpeg;base64,${c.img}"><b>${names[c.phase] || ""} ${Math.ceil(c.left)}</b> · ${c.t.toFixed(1)} s<div style="height:30px;overflow:hidden;color:#9cf">${c.say}</div></div>`).join("")}</div></body>`);
  await sheet.screenshot({ path: file, fullPage: true });
  console.log(`${d.key} ${d.vi + 1}: ${cells.length} frames → ${file}\n${jumps}`);
}
await Promise.all(demos.map((d) => film(d).catch((e) => { console.log(`${d.key} ${d.vi + 1}: ${e.message}`); process.exitCode = 1; })));
await browser.close(); server?.close();
