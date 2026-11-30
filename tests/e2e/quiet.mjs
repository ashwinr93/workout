// Every test browser starts here, so no test run plays sound on the owner's speakers (2026-11-30).
// Chrome and Firefox are muted at their output (a launch flag, a pref), which leaves their autoplay rules
// as they are. WebKit has no such switch, so in WebKit every frame (the YouTube demo's too) keeps its
// media elements at volume 0 and its Web Audio behind a silent gain, while reporting the volume the page
// asked for: the checks read the player's state (muted or not, playing or not), never the speakers.
// Playwright's WebKit doesn't block audible autoplay, so this changes no autoplay behaviour there.
// real-browsers.mjs fails if a script launches a browser any other way.

// Runs in every frame before the page's own scripts.
function silence() {
  const P = HTMLMediaElement.prototype;
  const vol = Object.getOwnPropertyDescriptor(P, "volume");
  const asked = new WeakMap();                                  // element → the volume the page set
  const hush = (el) => {
    if (!asked.has(el)) asked.set(el, vol.get.call(el));
    if (vol.get.call(el) !== 0) vol.set.call(el, 0);
  };
  Object.defineProperty(P, "volume", { configurable: true, enumerable: true,
    get() { return asked.has(this) ? asked.get(this) : vol.get.call(this); },
    set(v) { vol.set.call(this, v); asked.set(this, vol.get.call(this)); hush(this); } });
  const play = P.play;
  P.play = function (...a) { hush(this); return play.apply(this, a); };
  document.addEventListener("playing", (e) => { if (e.target instanceof HTMLMediaElement) hush(e.target); }, true);
  P.__realVolume = function () { return vol.get.call(this); };   // lets a check confirm the silence

  const Ctx = window.BaseAudioContext || window.AudioContext || window.webkitAudioContext;
  const dest = Ctx && Object.getOwnPropertyDescriptor(Ctx.prototype, "destination");
  if (dest) {
    const quiet = new WeakMap();
    Object.defineProperty(Ctx.prototype, "destination", { configurable: true, enumerable: true, get() {
      if (!quiet.has(this)) { const g = this.createGain(); g.gain.value = 0; g.connect(dest.get.call(this)); quiet.set(this, g); }
      return quiet.get(this);
    } });
  }
}

// Same as browserType.launch(options), but silent.
export async function launch(type, options = {}) {
  const name = type.name();
  if (name === "chromium") options = { ...options, args: [...(options.args || []), "--mute-audio"] };
  if (name === "firefox") options = { ...options, firefoxUserPrefs: { ...options.firefoxUserPrefs, "media.volume_scale": "0.0" } };
  const browser = await type.launch(options);
  if (name === "webkit") {
    const newContext = browser.newContext.bind(browser);
    browser.newContext = async (o) => { const ctx = await newContext(o); await ctx.addInitScript(silence); return ctx; };
    browser.newPage = async (o) => {
      const ctx = await browser.newContext(o), page = await ctx.newPage();
      page.on("close", () => ctx.close().catch(() => {}));
      return page;
    };
  }
  return browser;
}
