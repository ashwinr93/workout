// A first-time user's walk through the main flow, for a person to look at before a release: the
// week → today's day → Start → Skip warm-up → Up next / I'm ready → All sets done, exercise by
// exercise, into the cool-down's first stretch hold → Skip › (change sides) → ✕ → leave. It
// runs in a real browser with the real YouTube player, with sound OFF (the screen alone has to say
// where you are), in portrait and landscape. For each screen it saves a screenshot and a line on
// what the screen says, then a contact sheet of them all.
//   cd tests/e2e && node walkthrough.mjs [--out <dir>] [--steps 40]
// Then read <out>/walkthrough.txt and look at <out>/sheet-*.png as someone who has never seen the app:
// can you always tell what to do, which exercise you're on and how much of it, and whether you're
// getting ready, working, holding or changing sides?
import { chromium } from "playwright";
import { launch } from "./quiet.mjs";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "../..");
const arg = (name, dflt) => { const i = process.argv.indexOf(`--${name}`); return i > 0 ? process.argv[i + 1] : dflt; };
const OUT = path.resolve(arg("out", path.join(ROOT, "tests/e2e/walkthrough")));
const STEPS = +arg("steps", 40);                 // most taps (the stretch day needs ~30) before giving up on reaching a stretch
const TYPES = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".json": "application/json", ".m4a": "audio/mp4",
  ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".webmanifest": "application/manifest+json" };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, decodeURIComponent(new URL(req.url, "http://x").pathname).replace(/\/$/, "/index.html"));
  if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": TYPES[path.extname(f)] || "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const BASE = `http://localhost:${server.address().port}/index.html`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
fs.mkdirSync(OUT, { recursive: true });

// what the screen says, in words: the top line, the name, how much, the line showing, the buttons,
// and whether the demo in view is this exercise's
const says = (page) => page.evaluate(() => {
  const t = (sel) => document.querySelector(sel)?.innerText.replace(/\s+/g, " ").trim() || "";
  if (!$("player").hidden) {
    const st = Workout.step(), demo = Video.key === st?.key ? "its demo playing" : `✗ demo of ${Video.key}`;
    const buttons = `buttons: ${[...document.querySelectorAll(".controls button")].map((b) => b.innerText.trim()).join(" | ")}`;
    const line = (t(".tabs [aria-selected=true]") || "line") + `: "${t(".cues li.on")}"`;
    if (document.querySelector(".context.next")) return `UP NEXT "${t(".context .what")}" ${t(".context .starts")} · ${t(".name")} · ${t(".target")} · ${t(".need") || "no kit"} · ${line} · ${buttons} · ${demo}`;
    const amount = $("hold") ? `${t("#clock")} ${t("#hold-state")} (${t("#hold-sub")})` : t(".target");
    return `"${t(".context")}" · ${t(".name")} · ${amount} · Focus: ${t(".focus p")} · ${line} · ${buttons} · ${demo}`;
  }
  const screen = ["home", "plans", "day", "create", "plan-view", "exercises"].find((id) => !$(id).hidden);
  return `${screen} screen: ${t(`#${screen} h1`)}`;
});

const log = [];
const browser = await launch(chromium, { args: ["--autoplay-policy=no-user-gesture-required"] });
for (const [name, viewport] of [["portrait", { width: 393, height: 852 }], ["landscape", { width: 852, height: 393 }]]) {
  const page = await browser.newPage({ viewport, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await page.addInitScript(() => localStorage.setItem("plan", "null"));   // the owner's week
  await page.goto(BASE);
  await page.waitForFunction(() => typeof Video !== "undefined" && Video.ready, null, { timeout: 20000 });
  const shots = [];
  const shot = async (label) => {
    await sleep(2500);                                   // the demo loads, the screen settles
    const file = `${name}-${String(shots.length + 1).padStart(2, "0")}.png`;
    await page.screenshot({ path: path.join(OUT, file) });
    const yt = page.frames().find((f) => /youtube/.test(f.url()));
    const subs = yt ? await yt.locator(".ytp-caption-segment").count().catch(() => 0) : 0;
    const line = `${name} ${shots.length + 1} (${label}): ${await says(page)}${subs ? " · ✗ YouTube subtitles showing" : ""}`;
    shots.push({ file, label }); log.push(line); console.log(line);
  };
  await shot("the app opens");
  await page.tap(".day-card.today, .day-card");          // today's workout (or the first day)
  await shot("tap today's day");
  if (!(await page.$("#start-btn"))) {                  // a walk or a match today: walk through a workout day instead
    await page.evaluate(() => UI.openDay(Plans.current.days.find((d) => d.kind === "workout")));
    await shot("a workout day, as today isn't one");
  }
  await page.tap("#start-btn");
  await page.evaluate(() => { Sound.set("off"); });      // sound off: the screen alone must say where you are
  await shot("Start workout (sound off)");
  if (await page.$("#c-skipwarm")) { await page.tap("#c-skipwarm"); await shot("Skip warm-up"); }
  // I'm ready / All sets done, exercise by exercise, until the cool-down's first stretch is being held
  for (let i = 0; i < STEPS; i++) {
    const label = await page.$eval("#c-done", (b) => b.innerText.trim());
    await page.tap("#c-done");
    const at = await page.evaluate(() => ({ hold: Workout.timer.phase === "hold", cool: Workout.step()?.section === "cool", side: Workout.part()?.side }));
    await shot(label);
    if (at.hold && at.cool) {
      if (at.side) { await page.tap("#c-done"); await shot("Skip › (to the second side)"); }
      break;
    }
    if (i === STEPS - 1) log.push(`${name}: ✗ never reached a stretch in the cool-down`);
  }
  await page.tap("#exit-btn");
  await shot("tap ✕");
  await page.tap("#exit-leave");
  await shot("Leave workout");
  // a contact sheet of this run
  const html = `<body style="margin:0;background:#222;font:12px sans-serif;color:#ddd;display:grid;grid-template-columns:repeat(${name === "portrait" ? 6 : 3},1fr);gap:8px;padding:8px">`
    + shots.map((s) => `<figure style="margin:0"><img src="${s.file}" style="width:100%;display:block;border-radius:6px"><figcaption>${s.label}</figcaption></figure>`).join("") + "</body>";
  fs.writeFileSync(path.join(OUT, `sheet-${name}.html`), html);
  const sheet = await browser.newPage({ viewport: { width: 1800, height: 1000 } });
  await sheet.goto(`file://${path.join(OUT, `sheet-${name}.html`)}`);
  await sheet.screenshot({ path: path.join(OUT, `sheet-${name}.png`), fullPage: true });
  await sheet.close(); await page.close();
}
fs.writeFileSync(path.join(OUT, "walkthrough.txt"), log.join("\n") + "\n");
await browser.close(); server.close();
console.log(`\nwrote ${OUT}/walkthrough.txt and sheet-portrait.png / sheet-landscape.png`);
