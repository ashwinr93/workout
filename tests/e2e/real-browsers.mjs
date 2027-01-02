// Real-browser checks with the real YouTube player and real (trusted) clicks.
//   cd tests/e2e && npm install && npx playwright install chromium firefox webkit
// All three browsers launch on this Mac. If one doesn't, the cause is an old Playwright, not the browser:
// Playwright 1.63's Firefox 155 fails on macOS 27 ("Could not find profile folder"); 1.65 works. Update
// Playwright (npm install playwright@latest, then npx playwright install); never note a browser as unsupported.
//   node real-browsers.mjs [--quick]     (--quick: fewer videos timed)
// Browsers use their normal "no sound without a user gesture" autoplay rules.
import { chromium, firefox, webkit } from "playwright";
import { launch } from "./quiet.mjs";
import http from "node:http";
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "../..");
const QUICK = process.argv.includes("--quick");
const PW_VERSION = createRequire(import.meta.url)("playwright/package.json").version;
const TYPES = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".json": "application/json", ".m4a": "audio/mp4" };

// tiny static server for the site folder
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, decodeURIComponent(new URL(req.url, "http://x").pathname).replace(/\/$/, "/index.html"));
  if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": TYPES[path.extname(f)] || "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const BASE = `http://localhost:${server.address().port}/index.html`;

const LIMIT = (QUICK ? 8 : 25) * 60000;   // for each browser

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const player = (page) => page.evaluate(() => ({
  muted: Video.yt.isMuted(), state: Video.yt.getPlayerState(), id: Video.yt.getVideoData().video_id,
  mode: Sound.mode, hint: !$("video-hint").hidden,
}));
const diag = (page) => page.evaluate(() => Diag.lines.slice());
async function waitFor(page, fn, ms) {
  const end = Date.now() + ms;
  while (Date.now() < end) { if (await page.evaluate(fn).catch(() => false)) return true; await sleep(250); }
  return false;
}

async function runBrowser(name, launcher, opts) {
  const lines = [], fail = (m) => lines.push("  ✗ " + m), pass = (m) => lines.push("  ✓ " + m);
  let browser;
  try { browser = await launch(launcher, opts); }
  catch (e) {
    const why = e.message.split("\n").find((l) => /error|could not|cannot|failed/i.test(l) && !l.includes("browserType.launch")) || "";
    return `✗ ${name}\n  ✗ browser didn't launch: ${e.message.split("\n")[0]}\n${why ? "    " + why.trim() + "\n" : ""}` +
      `    Playwright ${PW_VERSION} may be too old for this macOS: npm install playwright@latest && npx playwright install (see the note at the top)`;
  }
  // a page that stops answering would hold the run for ever: after LIMIT the browser is closed, which ends the wait
  const limit = setTimeout(() => { fail(`gave up after ${LIMIT / 60000} minutes`); browser.close().catch(() => {}); }, LIMIT);
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  const errors = [], asked = [];                                           // asked: what it fetched from YouTube and Google
  page.on("request", (r) => { const host = new URL(r.url()).hostname; if (/youtube|ytimg|google|doubleclick/.test(host)) asked.push(host); });
  page.on("pageerror", (e) => { if (!/doubleclick|googleads|pagead|youtube/i.test(e.message)) errors.push(e.message); });
  try {
    await page.goto(BASE);
    // a returning user on the owner's week (a newcomer would land on Plans)
    await page.evaluate(() => { localStorage.clear(); localStorage.setItem("audioMode", '"coach"'); localStorage.setItem("plan", "null"); });
    await page.goto(BASE);
    // 0. Opening the app fetches nothing from YouTube: its player comes with the first demo that needs it
    await sleep(2000);
    asked.length ? fail(`opening the app fetched from ${[...new Set(asked)].join(", ")}`) : pass("opening the app fetches nothing from YouTube");

    // 0b. The phone's Back in a workout asks first; Back again keeps going. Two quick clicks on the main button do one
    // thing, not two (Up next comes up under the second)
    await page.evaluate(() => UI.openDay(parsePlan("v1/t:T/mon:A:gobletsquat.3x10,inclinepress.3x10").plan.days[0]));
    await page.click("#wu-toggle"); await page.click("#start-btn");
    await page.goBack().catch(() => {}); await sleep(400);
    const asks = await page.evaluate(() => UI.screen === "player" && !$("exit-sheet").hidden);
    await page.goBack().catch(() => {}); await sleep(400);
    const back = await page.evaluate(() => UI.screen === "player" && $("exit-sheet").hidden);
    asks && back ? pass("Back in a workout asks before leaving, and Back again keeps going") : fail(`Back in a workout: ${asks ? "left its question up, or left" : "didn't ask before leaving"}`);
    await sleep(300); await page.click("#c-done"); await sleep(900);
    const from = await page.evaluate(() => Workout.cur);
    await page.dblclick("#c-done", { delay: 40 }); await sleep(200);
    const moved = (await page.evaluate(() => Workout.cur)) - from;
    moved === 1 ? pass("a double tap on All sets done moves on once") : fail(`a double tap on All sets done moved on ${moved} times`);
    await page.evaluate(() => { Workout.exit(); Video.load(); });
    if (!(await waitFor(page, () => Video.ready, 20000))) throw new Error("YouTube player never loaded");
    let aac = true; // set after the first voice clip is tried

    // 1. How long each demo takes to start playing (muted autoplay)
    const keys = await page.evaluate(() => Object.keys(EX));
    const sample = QUICK || name !== "Chrome" ? keys.filter((_, i) => i % 6 === 0) : keys;
    const slow = [], dead = [];
    for (const key of sample) {
      const t = Date.now();
      await page.evaluate((k) => { Workout.exit(); Workout.startPreview(k); }, key);
      // an exercise with our own film plays that, not YouTube
      const ok = await waitFor(page, () => Film.on() ? !Film.now.paused && Film.now.currentTime > 0 && Film.now.videoWidth > 0 : Video.yt.getPlayerState() === 1, 15000);
      const ms = Date.now() - t;
      if (!ok) dead.push(key); else if (ms > 6000) slow.push(`${key} ${(ms / 1000).toFixed(1)}s`);
    }
    await page.evaluate(() => Workout.exit());
    if (dead.length) fail(`demos never started: ${dead.join(", ")}`);
    if (slow.length) fail(`slow demos (>6 s): ${slow.join(", ")}`);
    if (!dead.length && !slow.length) pass(`${sample.length} demos start within 6 s`);

    // 1b. No YouTube subtitles: they follow the demo's speaker, not the coach (face pulls: a talking demo with captions)
    await page.evaluate(() => { Workout.exit(); Workout.startPreview("facepull"); });
    await waitFor(page, () => Video.yt.getPlayerState() === 1, 15000);
    await sleep(5000);
    const yt = page.frames().find((f) => /youtube/.test(f.url()));
    const captions = async () => yt ? yt.locator(".ytp-caption-segment").count() : -1;
    const shown = await captions();
    await page.evaluate(() => { Sound.set("video"); Sound.set("coach"); });   // muted again (Coach mode): YouTube turns them on when muted
    await sleep(5000);
    const afterMute = await captions();
    await page.evaluate(() => { Video._hide = Video.hideCaptions; Video.hideCaptions = () => {}; Video.yt.loadModule("captions"); });  // control: the check sees them when on
    await sleep(4000);
    const control = await captions();
    shown || afterMute ? fail(`YouTube subtitles shown on the demo (${shown} lines at the start, ${afterMute} after a mute)`) :
      control > 0 ? pass("demo plays without YouTube subtitles, also after a mute") :
      lines.push("  – no YouTube subtitles shown (couldn't confirm the check sees them when on)");
    await page.evaluate(() => { Video.hideCaptions = Video._hide; Video.hideCaptions(); });
    await page.evaluate(() => Workout.exit());

    // 2. A real workout with real clicks: a talking demo, one of our own films, a silent demo, a talking demo again,
    // whichever exercises those are by now (the demos' own films set aside, if they have one)
    await page.evaluate(() => { Sound.mode = "video"; });                 // left in Video last time…
    await page.evaluate(() => {
      const of = (want) => Object.keys(EX).filter((k) => !EX[k].time && !WARMUP.includes(k) && want(EX[k])), talks = of((e) => e.videos[0].voice), silent = of((e) => !e.videos[0].voice);
      const film = silent.find((k) => EX[k].film), day = [talks[0], film, silent.find((k) => k !== film), talks[1]];
      for (const k of day) if (k !== film) delete EX[k].film;
      UI.openDay(parsePlan(`v1/t:T/mon:A:${day.map((k) => `${k}.3x10`).join(",")}`).plan.days[0]);
    });
    await page.click("#wu-toggle");                                         // skip the warm-up
    await page.click("#start-btn");
    await waitFor(page, () => Video.yt.getPlayerState() === 1, 15000);
    await sleep(4000);
    let p = await player(page), d = await diag(page);
    // A Playwright WebKit build with no AAC decoder (real Safari has one) refuses the clips: skip voice checks there.
    // Only a refused clip counts: Firefox refuses the silent sound that unlocks the voice, and plays the clips.
    aac = !d.some((l) => l.includes("clip blocked: NotSupportedError"));
    if (!aac) lines.push("  – this build can't play AAC voice files (real Safari can); voice checks skipped");
    !aac ? (p.muted ? pass("Coach mode: video muted") : fail("Coach mode: video not muted")) :
    p.mode !== "coach" ? fail(`didn't start in Coach mode (${p.mode})`) :
    p.muted && d.some((l) => l.includes("said:")) ? pass("starts in Coach mode: coach talks, video muted") : fail(`Coach mode: muted=${p.muted}, coach spoke=${d.some((l) => l.includes("said:"))}`);

    // the hiss that keeps a TV's sound link open plays beside the coach, a beep plays over both, and the clips weren't held up
    const link = await page.evaluate(async () => {
      const t = Link.el.currentTime, beep = await Promise.race([Beep.play(660).then(() => "ok", (e) => e.name), new Promise((r) => setTimeout(() => r("never started"), 5000))]);
      await new Promise((r) => setTimeout(r, 700));
      return { open: !Link.el.paused && Link.el.currentTime !== t, beep, held: Diag.lines.filter((l) => l.includes("hesitated")) };
    });
    link.open && link.beep === "ok" ? pass("sound link open, beeps play") : fail(`sound link open=${link.open}, beep=${link.beep}`);
    if (link.held.length) fail(`voice hesitated: ${link.held.slice(0, 2).join(" | ")}`);

    await page.click("#sound-btn");
    await sleep(3500);
    p = await player(page);
    !p.muted && p.state === 1 ? pass("tap Video: video plays with sound") : fail(`tap Video: muted=${p.muted} state=${p.state} hint=${p.hint}`);
    // quiet.mjs keeps WebKit's demo at volume 0 while the player reports sound on (Chrome and Firefox are muted at their output)
    const ytFrame = page.frames().find((f) => f.url().includes("youtube"));
    const real = ytFrame && await ytFrame.evaluate(() => [...document.querySelectorAll("video")].map((v) => v.__realVolume ? v.__realVolume() : null)).catch(() => null);
    if (real && real.length && real[0] !== null) real.every((v) => v === 0) ? pass("demo silent on this Mac while it plays with sound") : fail(`demo audible on this Mac (volume ${real.join(", ")})`);
    const saidBefore = (await diag(page)).filter((l) => l.includes("said:")).length;

    // advance with I'm ready / All sets done until another exercise whose demo has a voice
    const firstKey = await page.evaluate(() => Workout.step().key);
    let passedSilent = false, passedFilm = false;
    for (let i = 0; i < 30; i++) {
      const k = await page.evaluate(() => Workout.step().type === "work" && Workout.step().key);
      const [film, talks] = await page.evaluate(() => { const key = Workout.step().key || Workout.nextWork().key, film = !!EX[key].film; return [film, !film && !!EX[key].videos[0].voice]; });
      if (k && k !== firstKey && film && !passedFilm) {    // our own film: YouTube, whose sound was on, is quiet behind it
        passedFilm = true;
        await sleep(3000);
        const yt = await page.evaluate(() => ({ shown: Film.on(), playing: Video.yt.getPlayerState() === 1 }));
        yt.shown && !yt.playing ? pass("our own film in Video mode: YouTube's demo is quiet behind it") : fail(`our own film in Video mode: film shown=${yt.shown}, YouTube playing=${yt.playing}`);
      }
      if (k && k !== firstKey && !film && !talks && !passedSilent) {
        passedSilent = true;
        await sleep(3000);
        p = await player(page);
        const spoke = (await diag(page)).filter((l) => l.includes("said:")).length > saidBefore;
        !aac ? (p.muted ? pass("silent demo in Video mode: video stays muted") : fail("silent demo got unmuted")) :
        p.muted && spoke ? pass("silent demo in Video mode: coach fills in") : fail(`silent demo in Video mode: muted=${p.muted} mode=${p.mode}`);
      }
      if (k && k !== firstKey && talks) break;
      await page.click("#c-done");
      await sleep(400);
    }
    if (!passedFilm || !passedSilent) fail(`not tried in Video mode:${passedFilm ? "" : " our own film"}${passedSilent ? "" : " a silent demo"}`);
    await waitFor(page, () => Video.yt.getPlayerState() === 1, 15000);
    await sleep(3500);
    p = await player(page);
    !p.muted && p.mode === "video" ? pass("video sound carries over to the next exercise") : fail(`carry-over: muted=${p.muted} mode=${p.mode} hint=${p.hint}`);
    const saidAfter = (await diag(page)).filter((l) => l.includes("said:")).length;
    await sleep(5000);
    const saidLater = (await diag(page)).filter((l) => l.includes("said:")).length;
    saidLater === saidAfter ? pass("coach silent on a talking demo in Video mode") : fail(`coach spoke ${saidLater - saidAfter} lines over a talking demo`);

    // on a demo with sync marks the coach waits for the rep that shows its line: up to 5 s after a jump or a loop, never two in a row
    await page.click("#voice-btn");
    await sleep(2000);
    if (aac) for (let i = 0; i < 12 && (await diag(page)).filter((l) => l.includes("said:")).length <= saidAfter; i++) await sleep(500);
    p = await player(page); d = await diag(page);
    !aac ? (p.muted ? pass("tap Coach: video mutes") : fail("tap Coach: video not muted")) :
    p.muted && d.filter((l) => l.includes("said:")).length > saidAfter ? pass("tap Coach: video mutes, coach restarts this exercise") : fail(`tap Coach: muted=${p.muted} coach spoke=${d.filter((l) => l.includes("said:")).length > saidAfter}`);

    // YouTube's own speaker button inside the video
    const frame = page.frameLocator("#yt");
    await page.hover("#yt").catch(() => {});
    const clicked = await frame.locator(".ytp-mute-button").click({ timeout: 5000 }).then(() => true).catch(() => false);
    if (clicked) {
      await sleep(1500);
      p = await player(page);
      !p.muted && p.mode === "video" ? pass("video's own speaker switches the app to Video") : fail(`video's own speaker: muted=${p.muted} mode=${p.mode}`);
    } else lines.push("  – couldn't reach YouTube's speaker button (controls hidden)");

    d = await diag(page);
    const bad = aac ? d.filter((l) => /clip blocked|clip error|no clip|JS error/.test(l)) : [];
    bad.length ? fail("voice problems: " + bad.slice(0, 3).join(" | ")) : pass("no voice clip errors");
    errors.length ? fail("page errors: " + errors.slice(0, 3).join(" | ")) : pass("no page errors");
  } catch (e) { fail("crashed: " + e.message.split("\n")[0]); }
  clearTimeout(limit);
  await browser.close().catch(() => {});
  return `${lines.some((l) => l.includes("✗")) ? "✗" : "✓"} ${name}\n${lines.join("\n")}`;
}

// Every script starts its browsers through quiet.mjs, so no test run plays on the owner's speakers.
const loud = fs.readdirSync(import.meta.dirname).filter((n) => n.endsWith(".mjs") && !n.startsWith(".") && n !== "quiet.mjs")
  .filter((n) => /\.(launch|launchPersistentContext|launchServer|connectOverCDP)\(/.test(fs.readFileSync(path.join(import.meta.dirname, n), "utf8")));
const out = [loud.length ? `✗ test browsers start silent: ${loud.join(", ")} launch a browser without quiet.mjs` : "✓ test browsers start silent (every script launches through quiet.mjs)"];
// Muted by quiet.mjs: the checks read the player's state (muted or not, playing or not), never the speakers.
out.push(await runBrowser("Chrome", chromium, { args: ["--autoplay-policy=document-user-activation-required"] }));
out.push(await runBrowser("Firefox", firefox, { firefoxUserPrefs: { "media.autoplay.default": 1 } }));
out.push(await runBrowser("WebKit (Safari engine)", webkit, {}));
console.log(out.join("\n"));
server.close();
