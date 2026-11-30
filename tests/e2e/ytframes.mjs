// What trims.mjs and demo-text.mjs share: every demo in the library, and a page with the real YouTube
// player on it that takes a frame at any second of a demo.
import { chromium } from "playwright";
import { launch } from "./quiet.mjs";
import http from "node:http";
import path from "node:path";
import { createRequire } from "node:module";

export const ROOT = path.resolve(import.meta.dirname, "../..");
export const app = createRequire(import.meta.url)(path.join(ROOT, "tools/load.cjs"));

// every demo: which exercise, its place among the exercise's demos, its name, where it starts and ends
export const allDemos = () => Object.entries(app.EX).flatMap(([key, ex]) =>
  ex.videos.map((v, vi) => ({ ...v, key, vi, name: app.variant(key, vi).name })));

// a page with just the YouTube player on it (the embed needs a real http origin)
const PAGE = `<!doctype html><body style="margin:0;background:#000"><div id="p"></div>
<script src="https://www.youtube.com/iframe_api"></script><script>
window.onYouTubeIframeAPIReady = () => { window.P = new YT.Player("p", { width: 480, height: 270,
  playerVars: { mute: 1, playsinline: 1, controls: 0, rel: 0, modestbranding: 1, iv_load_policy: 3, disablekb: 1 },
  events: { onReady: () => { window.ready = true; } } }); };
</script></body>`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Opens the player. load(d) → its length in seconds (or null if it didn't play); frame(t, file) saves the
// frame at t seconds as a jpeg, with the player's own overlay (title, play button, "More videos") hidden
// so it doesn't cover the picture; the demo's captions stay (they're what it says). Every wait has a bound.
export async function openPlayer() {
  const server = http.createServer((req, res) => { res.writeHead(200, { "Content-Type": "text/html" }); res.end(PAGE); });
  await new Promise((r) => server.listen(0, r));
  const browser = await launch(chromium, { args: ["--autoplay-policy=no-user-gesture-required"] });
  const page = await browser.newPage({ viewport: { width: 480, height: 270 } });
  await page.goto(`http://localhost:${server.address().port}/`);
  await page.waitForFunction(() => window.ready, null, { timeout: 30000 });
  return {
    browser,
    async load(d) {
      await page.evaluate(({ id, start }) => { P.loadVideoById({ videoId: id, startSeconds: start || 0 }); }, d);
      const ok = await page.waitForFunction(() => P.getPlayerState() === 1 && P.getDuration() > 0, null, { timeout: 20000 }).then(() => true, () => false);
      if (!ok) return null;
      const dur = await page.evaluate(() => P.getDuration());
      await page.evaluate(() => P.pauseVideo());
      return dur;
    },
    async frame(t, file) {
      await page.evaluate((t) => P.seekTo(t, true), t);
      await sleep(1400);                                   // let the seeked frame paint
      const embed = page.frames().find((f) => f.url().includes("youtube.com/embed"));
      await embed?.addStyleTag({ content: ".ytPlayerControlsContainerHost,.ytp-chrome-top,.ytp-gradient-top,.ytp-pause-overlay,.ytp-large-play-button,.ytp-watermark,.ytp-chrome-bottom,.ytp-gradient-bottom,.ytp-paid-content-overlay,.ytp-bezel{display:none!important}" }).catch(() => {});
      await page.screenshot({ path: file, type: "jpeg", quality: 60 });
    },
    async close() { await browser.close(); server.close(); },
  };
}
