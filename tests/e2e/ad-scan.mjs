// Which demo videos carry YouTube ads? Reads each video's own watch page (its data lists the ads YouTube
// would put on it), one page every few seconds: loading them quickly gets this Mac refused (HTTP 429).
//   node ad-scan.mjs                 all videos in library.js (about 6 minutes)
//   node ad-scan.mjs ID1 ID2 ...     just these (e.g. candidates for a swap)
//   --talk    also list which videos have someone talking (YouTube made captions)
//   --embed   play them in the app's own player instead, one after another as a workout does
// Each video is "AD", "clean" or "?" (couldn't tell). CONTROLS are videos that always carry ads: when none of
// them shows an ad, before or after the run, this check is blind and nothing counts as clean.
// Exit code: 0 all clean, 1 some carry ads, 2 couldn't tell for some or all.
// Why not the player inside the app: since December 2026 YouTube gives it no ad data, even for the controls
// (docs/decisions.md, Ad-free demos). Every run plays a control there too, and says so if that changes.
import { chromium } from "playwright";
import { launch } from "./quiet.mjs";
import { createRequire } from "node:module";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "../..");
const CONTROLS = ["kJQP7kiw5Fk", "9bZkp7q19f0", "dQw4w9WgXcQ"];   // music videos, not demos
const GAP_MS = 4000, EMBED_MS = 4000;
const SITE = "https://workout.ashwinraghavan.com";
const flag = (f) => process.argv.includes(f);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

let ids = process.argv.slice(2).filter((a) => !a.startsWith("--"));
const label = {};
const { EX } = createRequire(import.meta.url)(path.join(ROOT, "tools/load.cjs"));
for (const [k, e] of Object.entries(EX)) for (const v of e.videos) label[v.id] = label[v.id] ? `${label[v.id]}, ${k}` : k;
if (!ids.length) ids = Object.keys(label);
ids = [...new Set(ids)];

const browser = await launch(chromium, { channel: "chrome", args: ["--autoplay-policy=no-user-gesture-required"] });

// ---- The watch page. Only the page itself is loaded: the ad list is in it, so nothing needs to play. ----
let refused = "", lastLoad = 0;
const watchCtx = await browser.newContext();
await watchCtx.route("**/*", (r) => (r.request().resourceType() === "document" ? r.continue() : r.abort()));
const watchPage = await watchCtx.newPage();
async function look(id) {
  if (refused) return { why: refused };
  await wait(Math.max(0, lastLoad + GAP_MS - Date.now()));
  lastLoad = Date.now();
  const res = await watchPage.goto(`https://www.youtube.com/watch?v=${id}`, { waitUntil: "domcontentloaded", timeout: 20000 })
    .catch((e) => (/HTTP_RESPONSE_CODE/.test(e.message) ? { status: () => 429 } : null));   // a refusal with an empty page
  if (res?.status() === 429) return { why: (refused = "YouTube refused more pages (HTTP 429): wait 15 minutes") };
  if (res?.status() !== 200) return { why: `page didn't load (${res ? "HTTP " + res.status() : "no answer"})` };
  const d = await watchPage.evaluate(() => {
    const r = window.ytInitialPlayerResponse;
    return r && { id: r.videoDetails?.videoId, status: r.playabilityStatus?.status, embeds: r.playabilityStatus?.playableInEmbed,
      ad: !!(r.adPlacements?.length || r.adSlots?.length || r.playerAds?.length), talk: !!r.captions?.playerCaptionsTracklistRenderer?.captionTracks?.length };
  }).catch(() => null);
  if (!d) return { why: "no player data in the page" };
  if (d.status !== "OK" || d.id !== id) return { why: `not playable (${d.status})` };
  return d;
}
async function controlsShowAds() {
  for (const id of CONTROLS) if ((await look(id)).ad) return true;
  return false;
}

// ---- The app's own player, on the app's address (the page is made here; the live site isn't loaded). ----
async function embedAds(list) {
  const ctx = await browser.newContext(), page = await ctx.newPage(), out = {};
  await page.route(`${SITE}/**`, (r) => r.fulfill({ contentType: "text/html", body: `<!doctype html><div id="yt"></div>
    <script src="https://www.youtube.com/iframe_api"></script><script>
    function onYouTubeIframeAPIReady() { new YT.Player("yt", { width: 640, height: 360,
      playerVars: { autoplay: 1, mute: 1, playsinline: 1, controls: 1, rel: 0, modestbranding: 1, iv_load_policy: 3, disablekb: 1, fs: 0, hl: "en" },
      events: { onReady: (e) => { window.player = e.target; } } }); }</script>` }));
  await page.goto(`${SITE}/ad-scan`);
  await page.waitForFunction(() => window.player, null, { timeout: 20000 }).catch(() => {});
  for (const id of list) {
    await page.evaluate((v) => window.player?.loadVideoById(v), id);
    out[id] = { why: "didn't play" };
    const start = Date.now();
    for (let t = 0; t < EMBED_MS || (t < 15000 && out[id].why); t = Date.now() - start, await wait(300)) {
      const frame = page.frames().find((f) => /youtube\.com\/embed/.test(f.url()));
      const s = await frame?.evaluate(() => {
        const p = document.querySelector(".html5-video-player"), r = p?.getPlayerResponse?.(), v = document.querySelector("video");
        return { id: r?.videoDetails?.videoId, t: v?.currentTime || 0,
          ad: /ad-(showing|interrupting)/.test(p?.className) || !!(r?.adPlacements?.length || r?.adSlots?.length || r?.playerAds?.length) };
      }).catch(() => null);
      if (s?.id !== id) continue;
      if (s.ad) out[id] = { ad: true };
      else if (!out[id].ad && s.t > 0.2) out[id] = { ad: false };
    }
    process.stderr.write(".");
  }
  await ctx.close();
  return out;
}

const found = {};
let blind = false;
if (flag("--embed")) {
  const got = await embedAds([...CONTROLS, ...ids]);
  blind = !CONTROLS.some((id) => got[id].ad);
  for (const id of ids) found[id] = got[id];
} else {
  const inApp = embedAds(CONTROLS.slice(0, 1));
  blind = !(await controlsShowAds());
  if (!blind) {
    for (const id of ids) { found[id] = await look(id); process.stderr.write("."); }
    if (ids.some((id) => found[id].ad === false)) blind = !(await controlsShowAds());
  }
  const c = Object.values(await inApp)[0];
  console.log(`\nThe app's own player: ${c.ad ? "YouTube SHOWS ADS there again (a control video had one). Run --embed too" :
    c.why ? `couldn't tell (the control video ${c.why})` : "no ad data even for a video that always has ads, so it can't clear a demo"}.`);
}
await browser.close();

if (blind) for (const id of ids) if (!found[id]?.ad) found[id] = { why: found[id]?.why || refused || (flag("--embed") ? "played with no ad, but so did the control videos" : "the control videos showed no ad either") };
const pick = (f) => ids.filter((id) => f(found[id]));
const ads = pick((r) => r.ad), unsure = pick((r) => r.ad === undefined), clean = pick((r) => r.ad === false);
if (blind) console.log(`\nCHECK IS BLIND: ${refused || "no ad found on videos that always have them"}. This run clears nothing.`);
console.log(`\n${ads.length} carry ads, ${clean.length} clean, ${unsure.length} couldn't tell (of ${ids.length})`);
for (const id of ads) console.log(`  AD    ${id}  ${label[id] || ""}`);
for (const id of unsure) console.log(`  ?     ${id}  ${label[id] || ""}  ${found[id].why}`);
for (const id of clean) console.log(`  clean ${id}  ${label[id] || ""}${found[id].embeds === false ? "  BUT can't be played on other sites" : ""}`);
if (flag("--talk") && !flag("--embed")) {
  console.log("talking: " + pick((r) => r.talk).join(" "));
  console.log("silent/music: " + pick((r) => r.talk === false).join(" "));
}
process.exitCode = unsure.length ? 2 : ads.length ? 1 : 0;
