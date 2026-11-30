/* Workout player — app
 *
 * Parts (each owns its own state):
 *   Diag       rolling diagnostics log (Home → Diagnostics)
 *   Beep       countdown beeps
 *   Voice      the coach: pre-recorded clips (audio/*.m4a), played in order on a schedule
 *   Video      the YouTube demo player
 *   Sound      which one talks — the coach, the demo video, or neither
 *   Narration  what the coach says on each step, and when
 *   Workout    the session: steps, timer, moving between steps
 *   Figure     the muscle map: badges and front/back figures, male or female
 *   Plans      which plan is your week: from a link, the last one used on this device, or none yet
 *   UI         rendering the screens (tabs: My week, Plans, Exercises; a plan's preview)
 * Data lives in library.js (exercises), plan.js (plan links), speech.js (what the coach says)
 * and prompt.js (the message that has an AI chat write a plan).
 */
"use strict";

/* ============================================================ utilities */
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const fmt = (sec) => { sec = Math.max(0, Math.round(sec)); return `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}`; };
const QUERY = new URLSearchParams(location.search);
const TEST_MODE = QUERY.has("selftest");
const REVIEW_MODE = QUERY.has("review");         // screenshots for review (tests/review.js): nothing is saved
// Staging (…/workout/staging/) shares the live site's origin, so its saved data gets its own keys
// This release (the deploy's commit; "dev" locally): data files are fetched with it, so they match the page
const BUILD = document.querySelector('meta[name="build"]')?.content || "dev";
const STORE_PREFIX = /\/staging\//.test(location.pathname) ? "staging:" : "";
const store = {
  get(k, fallback) { try { const v = localStorage.getItem(STORE_PREFIX + k); return v === null ? fallback : JSON.parse(v); } catch { return fallback; } },
  set(k, v) { try { localStorage.setItem(STORE_PREFIX + k, JSON.stringify(v)); } catch {} },
};
// Copy text from inside a tap; falls back to a hidden text box where the clipboard API is missing
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); return true; } catch {}
  const t = Object.assign(document.createElement("textarea"), { value: text });
  t.style.cssText = "position:fixed;opacity:0"; document.body.appendChild(t); t.select();
  let ok = false; try { ok = document.execCommand("copy"); } catch {}
  t.remove(); return ok;
}

/* ============================================================ Analytics: anonymous counts
   Umami (umami.is), cookieless: how many people visit, where from, and how far they get
   (a plan viewed, started, a workout finished). Only on the live site, so staging, tests, this Mac
   and anyone's fork don't count. Never sent: the plan (the address keeps only its path), a plan's
   title (the page title is replaced), anything typed, or where exactly someone came from (the
   referring site only). Events carry a ready-made plan's id or "own", never an AI plan's content. */
const Analytics = {
  WEBSITE: "798c8feb-9a52-4620-bc98-d9516d4055c2",
  on: location.hostname === "workout.ashwinraghavan.com" && !STORE_PREFIX && !TEST_MODE && !REVIEW_MODE,
  load() {
    if (!this.on) return;
    window.umamiBeforeSend = (type, payload) => this.scrub(payload);
    // our own copy of Umami's tracker (vendor/umami.js), so no outside script runs in the app
    const s = Object.assign(document.createElement("script"), { src: `vendor/umami.js?v=${BUILD}`, defer: true });
    Object.entries({ websiteId: this.WEBSITE, excludeSearch: "true", excludeHash: "true", doNotTrack: "true", beforeSend: "umamiBeforeSend" })
      .forEach(([k, v]) => { s.dataset[k] = v; });
    document.head.appendChild(s);
  },
  // what leaves the page: no plan title, and only which site someone came from
  scrub(payload) {
    let ref = "";
    try { ref = payload.referrer ? new URL(payload.referrer, location.href).origin : ""; } catch {}
    return { ...payload, title: "Workout Coach", referrer: ref === location.origin ? "" : ref };
  },
  // name and a few plain values; the tracker may still be loading (or blocked), so this never throws
  event(name, data) {
    if (!this.on) return;
    const send = () => { try { window.umami?.track(name, data); } catch {} };
    window.umami ? send() : setTimeout(send, 3000);
  },
  // which plan, without its content: a ready-made plan's id, or "own" for one made with AI
  plan: (plan) => (plan && PROGRAMS.find((p) => p.link === plan.link)?.id) || "own",
};
Analytics.load();

/* ============================================================ Diag */
const Diag = {
  lines: store.get("diag", []),
  saveTimer: null,
  log(...parts) {
    const text = parts.map((p) => (typeof p === "string" ? p : JSON.stringify(p))).join(" ");
    this.lines.push(`${new Date().toTimeString().slice(0, 8)} ${text}`);
    if (this.lines.length > 500) this.lines.splice(0, this.lines.length - 500);
    if (TEST_MODE || REVIEW_MODE) return;       // test and review runs never touch the saved log
    clearTimeout(this.saveTimer);               // write at most about once a second
    this.saveTimer = setTimeout(() => store.set("diag", this.lines), 1000);
  },
  clear() { this.lines.length = 0; store.set("diag", []); },
};
const log = (...parts) => Diag.log(...parts);
window.addEventListener("error", (e) => log("JS error:", e.message, `${(e.filename || "").split("/").pop()}:${e.lineno}`));

/* ============================================================ Beep */
const Beep = {
  ctx: null,
  wake() {
    // Let sound play even with the iPhone's silent switch on (Safari 16.4+)
    try { if (navigator.audioSession) navigator.audioSession.type = "playback"; } catch {}
    try { this.ctx ||= new (window.AudioContext || window.webkitAudioContext)(); this.ctx.resume(); } catch {}
  },
  play(freq = 880, dur = 0.14, vol = 0.18) {
    try {
      this.ctx ||= new (window.AudioContext || window.webkitAudioContext)();
      const o = this.ctx.createOscillator(), g = this.ctx.createGain(), t = this.ctx.currentTime;
      o.frequency.value = freq;
      g.gain.setValueAtTime(0.0001, t);                 // soft attack and release: no clicks
      g.gain.linearRampToValueAtTime(vol, t + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g).connect(this.ctx.destination); o.start(t); o.stop(t + dur);
    } catch {}
  },
  tick: () => Beep.play(660), go: () => Beep.play(1320, 0.25), done: () => Beep.play(1320, 0.1),
};

/* ============================================================ Voice (the coach)
   Every phrase is pre-recorded (audio/<clipId>.m4a, see tools/make_audio.py) and played
   through one <audio> element; iPhones allow that once it has been started by a tap.
   A plan is a list of lines, each { texts, cue?, at? (s after step start) | when? (fn),
   gap? (s after the previous line), late? (s it may run late before being dropped) }.
   A sentence is never cut by the workout moving on: a new step drops what's queued, but the line
   being spoken carries on to the end of its sentence ("Remember," runs on into the Focus it
   introduces) and the new step's first line waits for it. Leaving, switching the coach off and
   switching demo variant stop it at once (reset). */
const SILENCE = "data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=";
const Voice = {
  el: new Audio(),
  manifest: {},                                   // clipId → seconds
  unlocked: false,
  fetched: new Set(),
  gen: 0, queue: [], playing: false, finishing: false, lastEnd: 0, stepT0: 0, safety: null,

  load() {
    this.el.preload = "auto";
    return fetch(`audio/manifest.json?v=${BUILD}`).then((r) => r.json())
      .then((m) => { this.manifest = m; log("voice clips loaded:", Object.keys(m).length); })
      .catch((e) => log("voice clips NOT loaded:", e.message));
  },
  url: (text) => `audio/${clipId(text)}.m4a`,

  // Must run inside a tap; afterwards clips can play on their own
  unlock() {
    Beep.wake();
    if (!this.playing) this.el.src = SILENCE;       // mid-sentence: just resume the current clip
    const p = this.el.play();
    if (p && p.then) p.then(() => { this.unlocked = true; }, (e) => {
      this.unlocked = e.name === "AbortError";      // a real clip replaced the silence: playback is allowed
      if (!this.unlocked) log("voice unlock failed:", e.name);
    });
  },
  // Warm the cache with this step's clips so each line starts instantly
  prefetch(lines) {
    if (TEST_MODE) return;
    for (const line of lines) for (const text of line.texts) {
      const url = this.url(text);
      if (!this.fetched.has(url) && this.manifest[clipId(text)]) { this.fetched.add(url); fetch(url).catch(() => {}); }
    }
  },

  // Silence now: leaving the workout, the coach switched off, a different demo variant
  reset() {
    this.gen++; this.queue = []; this.playing = this.finishing = false; clearTimeout(this.safety);
    try { this.el.pause(); } catch {}
    try { speechSynthesis.cancel(); } catch {}
  },
  // A new step's lines. Whatever was queued is dropped; a line being spoken finishes its sentence.
  plan(lines) {
    this.stepT0 = Date.now();
    if (this.playing) this.finishing = true; else this.lastEnd = this.stepT0;
    this.queue = lines.filter((l) => l && l.texts.length);
    this.prefetch(this.queue);
  },
  // Seconds until the sentence being spoken ends (0 when quiet): a new step's timing makes room for it
  busyFor() {
    if (!this.playing) return 0;
    const line = this.line, left = (t) => this.manifest[clipId(t)] || 2;
    let sec = Math.max(0, (this.el.duration || left(line.texts[line.at - 1])) - (this.el.currentTime || 0));
    for (let i = line.at; i < line.texts.length && !/[.!?]$/.test(line.texts[i - 1].trim()); i++) sec += 0.25 + left(line.texts[i]);
    return sec;
  },
  sayNow(texts) { this.plan([{ texts, gap: 0 }]); this.tick(); },
  idle() { return !this.playing && !this.queue.length; },

  // Called every tick: start the next line when it's due
  tick() {
    if (!Sound.coachSpeaks() || !this.queue.length) return;
    const line = this.queue[0], now = Date.now();
    const due = line.when ? line.when() : (now - this.stepT0) / 1000 >= (line.at || 0);
    if (due && !line.dueAt) line.dueAt = now;
    if (!due || this.playing || now - this.lastEnd < (line.gap ?? 0.6) * 1000) return;
    this.queue.shift();
    // Time-critical lines ("Go", "Ten seconds left") are dropped rather than said late
    if (line.late != null && (now - line.dueAt) / 1000 > line.late) return;
    this.speak(line);
  },
  speak(line) {
    const gen = this.gen;
    this.playing = true; this.line = line; line.at = 0;
    if (line.cue != null) UI.showCue(line.cue, true);
    const next = () => {
      if (gen !== this.gen) return;
      const i = line.at, sentenceEnded = i > 0 && /[.!?]$/.test(line.texts[i - 1].trim());
      if (i >= line.texts.length || (this.finishing && sentenceEnded)) {
        this.playing = this.finishing = false; this.lastEnd = Date.now();
        // the next line starts on time even when nothing else is ticking (the finish screen)
        if (this.queue.length) setTimeout(() => this.tick(), ((this.queue[0].gap ?? 0.6) * 1000) + 10);
        return;
      }
      line.at++;
      this.playClip(line.texts[i], () => setTimeout(next, line.at < line.texts.length ? 250 : 0), gen);
    };
    next();
  },
  playClip(text, done, gen) {
    let finished = false;
    const finish = () => { if (finished || gen !== this.gen) return; finished = true; clearTimeout(this.safety); done(); };
    const dur = this.manifest[clipId(text)];
    if (!dur) { log("no recording, device voice:", text); return this.deviceSpeak(text, finish); }
    this.el.onended = finish;
    this.el.src = this.url(text);
    const p = this.el.play();
    if (p && p.then) p.then(() => { this.unlocked = true; log("said:", text.slice(0, 50)); }, (e) => {
      log("clip blocked:", e.name, text.slice(0, 30));
      if (e.name === "NotAllowedError") { this.unlocked = false; finish(); }
      else if (e.name === "AbortError") finish();
      else this.deviceSpeak(text, finish);        // this file can't play here: use the device voice
    });
    this.safety = setTimeout(finish, (dur + 4) * 1000);   // one clip must never stall the coach
  },
  deviceSpeak(text, done) {
    try {
      const u = new SpeechSynthesisUtterance(text);
      u.onend = u.onerror = done;
      speechSynthesis.speak(u);
      this.safety = setTimeout(done, 12000);
    } catch { done(); }
  },
};
// If the phone ever revokes playback (e.g. after leaving the app), the next tap re-enables it
document.addEventListener("click", () => { if (!Voice.unlocked) Voice.unlock(); }, true);

/* ============================================================ Video (YouTube demos)
   Browsers (iPhones especially) may refuse sound until the video itself is tapped. When that
   happens the demo keeps playing muted and we ask for a tap; the app never mutes on a guess. */
const Video = {
  yt: null, ready: false, active: false,
  key: null, list: [], idx: 0, tried: new Set(), pending: null,
  blocked: false, lastMuteCall: 0, stallTimer: null, soundTimer: null,

  load() {
    if (TEST_MODE) return;                        // the self-test supplies its own player
    window.onYouTubeIframeAPIReady = () => this.create();
    const s = document.createElement("script");
    s.src = "https://www.youtube.com/iframe_api";
    document.head.appendChild(s);
  },
  create() {
    this.yt = new YT.Player("yt", {
      playerVars: { autoplay: 1, mute: 1, playsinline: 1, controls: 1, rel: 0, modestbranding: 1, iv_load_policy: 3,
        disablekb: 1, fs: 0, cc_load_policy: 0, hl: "en" },
      events: {
        onReady: () => { this.ready = true; this.applySound(); if (this.pending && this.active) this.play(this.pending); this.pending = null; },
        onStateChange: (e) => this.onState(e.data),
        onApiChange: () => this.hideCaptions(),
        onError: (e) => { log("video error", e.data, this.current()?.id); this.onError(); },
      },
    });
  },
  onState(state) {
    const S = YT.PlayerState;
    log("video", this.current()?.id, ["unstarted", "ended", "playing", "paused", "buffering", "", "cued"][state + 1] ?? state, "muted:", this.yt.isMuted());
    if (!this.active) { if (state === S.PLAYING || state === S.BUFFERING) this.yt.pauseVideo(); return; }
    if (state === S.ENDED) this.restart();                       // demos loop
    if (state === S.CUED) this.yt.playVideo();
    if (state === S.PLAYING) { clearTimeout(this.stallTimer); if (!this.blocked) this.hint(null); this.watchSound(); this.hideCaptions(); }
  },
  // The demo's own subtitles follow its speaker, not the coach, and cover the movement. YouTube
  // turns them on by itself (on a muted video, by the viewer's YouTube setting) despite
  // cc_load_policy 0, and says so with onApiChange: whenever they load, they're unloaded.
  hideCaptions() {
    try { if (this.yt.getOptions?.().includes("captions")) this.yt.unloadModule("captions"); } catch {}
  },

  current() { return this.list[this.idx]; },
  talks() { return !!this.current()?.voice; },

  // The demo you last chose for this exercise (remembered across sessions)
  preferred(key) { const i = store.get("demos", {})[key] || 0; return i < EX[key].videos.length ? i : 0; },
  // The exercise's demo, kept running across its sets
  showExercise(key) {
    if (this.key === key) return;
    this.key = key; this.list = EX[key].videos; this.tried = new Set();
    this.show(this.preferred(key));
  },
  // ‹ › : another demo; if it's a different variant, the screen and coach switch to it
  choose(i) {
    if (this.list.length < 2) return;
    const before = this.idx;
    this.show(i);
    store.set("demos", { ...store.get("demos", {}), [this.key]: this.idx });
    if (isVariant(this.list[before]) || isVariant(this.current())) Workout.variantChanged();
  },
  show(i) {
    this.idx = (i + this.list.length) % this.list.length;
    this.tried.add(this.idx);
    UI.demoNav(); UI.soundButtons();
    this.play(this.current());
    // Switched to a silent demo in Video mode with nothing left to say: the coach picks up
    if (Sound.mode === "video" && !this.talks() && Voice.idle()) Narration.resume();
  },
  play(v) {
    if (!this.active) return;
    if (!this.ready) { this.pending = v; return; }
    $("video-fallback").hidden = true;
    this.cue(v);
    this.applySound();
    if (!this.blocked) this.hint(null);
    this.watchStall();
  },
  cue(v) { this.clip = v; this.yt.loadVideoById({ videoId: v.id, startSeconds: v.start || 0, endSeconds: v.end || undefined }); },
  restart() { const v = this.current(); if (this.ready && v) { this.yt.seekTo(v.start || 0, true); this.yt.playVideo(); } },
  onError() {
    const untried = this.list.findIndex((_, i) => !this.tried.has(i));
    if (untried >= 0) return this.show(untried);
    $("video-fallback").innerHTML = `<div>This demo can't play here.</div><a href="https://www.youtube.com/watch?v=${this.current().id}" target="_blank" rel="noopener">Open it on YouTube ↗</a>`;
    $("video-fallback").hidden = false;
  },

  applySound() {
    if (!this.ready) return;
    this.lastMuteCall = Date.now();
    if (Sound.videoSounds() && !this.resting) { this.yt.unMute(); this.yt.setVolume(100); } else this.yt.mute();
  },
  // A rest: the next demo loads and plays (so the set can start at once, sound and all) but muted
  // and hidden behind a still of it, so the screen doesn't show an exercise while it says Rest
  rest(key, label, name) {
    this.resting = true;
    if (key) this.showExercise(key);
    this.applySound();
    const v = key && this.current();
    $("rest-cover-img").src = v ? `https://i.ytimg.com/vi/${v.id}/hqdefault.jpg` : "";
    $("rest-cover-label").textContent = label; $("rest-cover-name").textContent = name || "";
    $("rest-cover").hidden = !key;
  },
  // The set begins: lift the cover and start the demo from the top, with its sound as chosen
  endRest() {
    if (!this.resting) return;
    this.resting = false;
    $("rest-cover").hidden = true;
    this.restart(); this.applySound();
  },
  // After a clip starts, check whether the browser actually let it make sound
  watchSound() {
    clearTimeout(this.soundTimer);
    if (!Sound.videoSounds()) return;
    this.soundTimer = setTimeout(() => {
      if (this.active && Sound.videoSounds() && this.yt.getPlayerState() === YT.PlayerState.PLAYING && this.yt.isMuted()) {
        this.blocked = true; this.hint("Tap the video's 🔇 icon to hear it"); log("video sound blocked by browser");
      }
    }, 2500);
  },
  // A clip that hasn't started: nudge it, then ask for a tap. Stuck loading, it's loaded again: a
  // stream that stalls (seen in WebKit, a different demo each time) plays at once when reloaded,
  // while play() on it does nothing. Not started (autoplay held back): play() it.
  watchStall() {
    clearTimeout(this.stallTimer);
    this.stallTimer = setTimeout(() => {
      if (!this.active || this.yt.getPlayerState() === YT.PlayerState.PLAYING) return;
      if (this.yt.getPlayerState() === YT.PlayerState.BUFFERING && this.clip) { this.cue(this.clip); log("video reloaded"); }
      else this.yt.playVideo();
      this.stallTimer = setTimeout(() => {
        if (this.active && this.yt.getPlayerState() !== YT.PlayerState.PLAYING) { this.hint("Tap the video to play it"); log("video stalled"); }
      }, 5000);
    }, 4000);
  },
  // Every tick: notice the user unmuting with YouTube's own speaker button
  poll() {
    if (!this.ready || !this.active) return;
    const muted = this.yt.isMuted(), playing = this.yt.getPlayerState() === YT.PlayerState.PLAYING;
    if (!muted && playing && Sound.mode !== "video" && this.talks() && Date.now() - this.lastMuteCall > 1500) Sound.set("video", true);
    if (!muted && this.blocked) { this.blocked = false; this.hint(null); }
  },
  hint(msg) { $("video-hint").textContent = msg || ""; $("video-hint").hidden = !msg; },
  start() { this.active = true; this.key = null; },
  stop() {
    clearTimeout(this.stallTimer); clearTimeout(this.soundTimer); this.hint(null);
    this.active = false; this.pending = null; this.key = null; this.resting = false;
    $("rest-cover").hidden = true;
    try { if (this.ready) { this.yt.pauseVideo(); this.yt.stopVideo(); this.yt.mute(); } } catch {}
  },
  resume() { if (this.active && this.ready) { this.yt.playVideo(); this.watchStall(); } },
};

/* ============================================================ Sound: one thing talks
   coach  — the coach speaks, demos are muted
   video  — the demo's own voice (on demos with no voice, the coach speaks instead)
   off    — silence (beeps only)
   Every workout and preview starts with the coach; Video lasts for that session. */
const Sound = {
  mode: (() => { const m = store.get("audioMode", "coach"); return ["coach", "video", "off"].includes(m) ? m : "coach"; })(),

  coachSpeaks() { return this.mode === "coach" || (this.mode === "video" && !Video.talks()); },
  videoSounds() { return this.mode === "video" && Video.talks(); },

  // fromVideo: changed with YouTube's own speaker button, so don't touch the player
  set(mode, fromVideo) {
    if (mode === this.mode) return;
    log("sound:", this.mode, "→", mode, fromVideo ? "(video controls)" : "");
    this.mode = mode; store.set("audioMode", mode);
    Video.blocked = false; Video.hint(null);
    if (!fromVideo) Video.applySound();          // inside the tap, which browsers need for sound
    UI.soundButtons();
    if (this.coachSpeaks()) Narration.resume(); else Voice.reset();
    if (this.videoSounds() && !fromVideo && Video.active) { Video.yt.playVideo(); Video.watchSound(); }
  },
  sessionDefault() { if (this.mode === "video") { this.mode = "coach"; store.set("audioMode", "coach"); } },
};

/* ============================================================ Narration: what the coach says, and when
   Order on the first set: name and target, the form cues through the set, then the Focus
   ("Remember, …") to close. Later sets get one reminder: the Focus on set 2, then other cues. */
const Narration = {
  // Exercise step. Holds also get how long "get in position" lasts (getIn).
  work(st) {
    const vi = Workout.variantOf(st.key), v = variant(st.key, vi), n = v.cues.length;
    const cue = (c, extra) => ({ texts: [SAY.cue(st.key, c, vi)], cue: c, ...extra });
    const focus = (extra) => ({ texts: [SAY.remember(), SAY.key(st.key, vi)], ...extra });
    const name = SAY.name(st.key, vi), cues = [...Array(n).keys()];
    if (st.preview) return { lines: [{ texts: [name] }, ...cues.map((c) => cue(c, { gap: 1.2 })), focus({ gap: 1.2 })] };

    const first = st.set === 1 && st.side !== "Right side";
    const secondVisit = (st.set === 2 && st.side !== "Right side") || (st.set === 1 && st.side === "Right side");
    const reminderCue = n > 1 ? 1 + (st.set - 3 + (st.side === "Right side" ? 1 : 0) + 2 * (n - 1)) % (n - 1) : 0;
    const reminder = (extra) => (secondVisit ? focus(extra) : cue(reminderCue, extra));
    const setIntro = st.section === "warm" || st.sets < 2 ? [] : [SAY.setOf(st.set, st.sets), ...(st.set === st.sets ? [SAY.lastSet()] : [])];

    if (st.dose.time) {
      const hold = st.dose.time, side = st.side ? [SAY.side(st.side)] : [];
      const intro = st.side === "Right side" ? [SAY.switchSides(), SAY.side("Right side")]
        : first ? [name, ...setIntro, SAY.target(st.dose), ...side]
        : [...setIntro, ...side];
      // "Get in position" lasts the exercise's own time to get into it (to change sides: swap), and
      // always outlasts the intro, after any sentence the coach is still finishing
      const getIn = st.side === "Right side" ? v.swap : v.getIn;
      const introSec = intro.reduce((t, x) => t + (Voice.manifest[clipId(x)] || 2) + 0.25, 0.6);
      const ready = Math.ceil(Math.max(getIn, Voice.busyFor() + introSec + 1.5));
      const at = (sec) => Object.assign(() => Workout.timer.phase === "work" && Workout.timer.total - Workout.timer.left >= sec, { sec });
      const lines = [{ texts: intro, intro: true }, { texts: [SAY.go()], when: () => Workout.timer.phase === "work", late: 1.5, gap: 0, intro: true }];
      if (first) {
        // cues then the Focus, spread over the hold and finished before the last 10 s
        const every = Math.max(7, Math.min(25, (hold - 13) / (n + 1)));
        cues.forEach((c) => { const t = 3 + c * every; if (t < hold - 8) lines.push(cue(c, { when: at(t), gap: 1.5 })); });
        const t = 3 + n * every;
        if (t < hold - 8) lines.push(focus({ when: at(t), gap: 1.5 }));
      } else if (hold >= 30) lines.push(reminder({ when: at(10), gap: 1.5 }));
      if (hold >= 30) lines.push({ texts: [SAY.tenLeft()], when: at(hold - 10), late: 3, gap: 0.5 });
      return { lines, ready, getIn };
    }
    if (st.section === "warm")   // warm-ups move quickly: name and target, setup cue, one every ~7 s, then the Focus
      return { lines: [{ texts: [name, SAY.target(st.dose)] }, cue(0, { gap: 0.8 }),
        ...cues.slice(1).map((c, k) => cue(c, { at: 8 + k * 7, gap: 2 })), focus({ at: 8 + (n - 1) * 7, gap: 2 })] };
    if (first)                   // setup while you pick up the weights, a cue every ~9 s while you lift, then the Focus
      return { lines: [{ texts: [name, ...setIntro, SAY.target(st.dose)] }, cue(0, { gap: 0.8 }),
        ...cues.slice(1).map((c, k) => cue(c, { at: 12 + k * 9, gap: 2 })), focus({ at: 12 + (n - 1) * 9, gap: 2 })] };
    return { lines: [{ texts: [...setIntro, SAY.target(st.dose)] }, reminder({ at: 8, gap: 2 })] };
  },

  rest(st, next) {
    const nextSet = next && next.section !== "warm" && next.sets > 1 ? [SAY.setOf(next.set, next.sets)] : [];
    // before a main exercise's first set, and only when the rest has room: what it works
    const works = next && next.section === "main" && next.set === 1 && next.side !== "Right side" && st.dur >= 30;
    return [
      { texts: [SAY.rest(st.dur), ...(next ? [SAY.nextUp(), SAY.name(next.key, Workout.variantOf(next.key)), ...nextSet] : [])], intro: true },
      works ? { texts: [SAY.works(next.key, Workout.variantOf(next.key))], gap: 0.8, intro: true } : null,
      st.dur >= 20 ? { texts: [SAY.tenToGo()], when: () => Workout.timer.phase === "rest" && Workout.timer.left <= 10.5, late: 2 } : null,
    ];
  },

  // Coach switched on mid-step: pick up from where the step is now
  resume() {
    const st = Workout.step();
    if (!st || !Video.active) return;
    const t = Workout.timer;
    let lines = st.type === "rest" ? this.rest(st, Workout.nextWork()) : this.work(st).lines;
    lines = lines.filter((l) => l && !(
      (st.type === "rest" && l.intro && t.left < 12) ||                          // rest nearly over
      (t.phase === "work" && l.intro) ||                                         // past "get in position"
      (t.phase === "work" && l.when?.sec != null && l.when.sec < t.total - t.left))); // cue time already passed
    Voice.plan(lines);
  },
};

/* ============================================================ History: finished sessions, on this phone only
   { day: what the finished screen showed, at, mins, plan: planId, i: the plan day's index,
   part?: "warm-up" / "cool-down" of an activity day }. Entries from before plans had a schedule
   carry only day, at and mins. Test and review runs keep theirs in memory. */
const History = {
  MAX: 500,
  mem: [],
  all() { return TEST_MODE || REVIEW_MODE ? this.mem : store.get("log", []); },
  add(entry) {
    const list = [...this.all(), entry].slice(-this.MAX);
    if (TEST_MODE || REVIEW_MODE) this.mem = list; else store.set("log", list);
  },
  // workouts finished on any plan (an activity day's warm-up or cool-down isn't one)
  count() { return this.all().filter((e) => !e.part && !/ · (warm-up|cool-down)$/.test(e.day || "")).length; },
};

/* ============================================================ Workout: the session */
const Workout = {
  day: null, plan: null, warm: true, cool: true, recorded: false,
  steps: [], cur: 0, preview: false, label: "", startedAt: 0, tickId: null, wakeLock: null,
  timer: { phase: null, left: 0, total: 0, paused: false, t0: 0 },

  step() { return this.steps[this.cur]; },
  // Which demo (and so which variant's text) applies to an exercise right now
  variantOf(key) { return Video.key === key ? Video.idx : Video.preferred(key); },
  // The user switched to a different variant: redraw the panel and coach that variant from the top
  variantChanged() {
    const st = this.step();
    if (!st) return;
    if (st.type === "work") { UI.work(st); Voice.reset(); Voice.plan(Narration.work(st).lines); }
    else UI.rest(st, this.nextWork());
  },
  nextWork() { return this.steps.slice(this.cur + 1).find((s) => s.type === "work") || null; },

  // The day's parts, each exercise with its dose: the warm-up moves the day doesn't already have,
  // the day's own exercises (a stretch day's are cool-down stretches), then the cool-down stretches
  // the day doesn't already have
  parts(day, warm = true, cool = true) {
    const own = new Set(day.items.map((i) => i.key)), main = day.kind === "stretch" ? "cool" : "main";
    const entry = (key, item, section) => ({ key, section, dose: dose(key, item, section) });
    return {
      warm: warm ? WARMUP.filter((k) => !own.has(k)).map((key) => entry(key, {}, "warm")) : [],
      main: day.items.map((i) => entry(i.key, i, main)),
      cool: cool && day.kind !== "stretch" ? COOLDOWN.filter((k) => !own.has(k)).map((key) => entry(key, {}, "cool")) : [],
    };
  },
  build(day, warm, cool) {
    const p = this.parts(day, warm, cool), plan = [...p.warm, ...p.main, ...p.cool], steps = [];
    plan.forEach(({ key, section, dose: d }, i) => {
      for (let set = 1; set <= d.sets; set++) {
        for (const side of d.time && d.perSide ? ["Left side", "Right side"] : [null]) steps.push({ type: "work", key, set, sets: d.sets, side, section, dose: d });
        const last = i === plan.length - 1 && set === d.sets;
        if (!last && d.rest) steps.push({ type: "rest", dur: d.rest });
      }
    });
    return steps;
  },

  // In the warm-up (or a rest before its next move): the player offers to skip the rest of it
  inWarmup() {
    const st = this.step();
    return !this.preview && !!st && (st.type === "work" ? st.section === "warm" : this.nextWork()?.section === "warm");
  },
  skipWarmup() {
    const n = this.steps.findIndex((st) => st.type === "work" && st.section !== "warm");
    log("skip warm-up");
    if (n < 0) return this.finish();
    this.cur = n; this.render();
  },

  start({ warm, cool, label }) {
    this.begin(this.build(this.day, warm, cool), label, false);
    log("start workout:", label, "sound:", Sound.mode);
    Analytics.event("workout-start", { plan: Analytics.plan(Plans.current), warmup: !!warm, cooldown: !!cool });
  },
  startPreview(key, d = dose(key)) {
    this.begin([{ type: "work", key, set: 1, sets: d.sets, side: null, section: "main", dose: d, preview: true }], "Preview", true);
  },
  begin(steps, label, preview) {
    Sound.sessionDefault();
    Voice.unlock();                              // inside the tap that started the session
    Object.assign(this, { steps, cur: 0, preview, label, startedAt: Date.now(), recorded: false });
    UI.show("player");
    $("stage").hidden = false; $("finished").hidden = true;
    Video.start();
    UI.soundButtons();
    this.keepAwake();
    clearInterval(this.tickId); this.tickId = setInterval(() => this.tick(), 250);
    this.render();
  },
  exit() {
    clearInterval(this.tickId); this.tickId = null;
    $("exit-sheet").hidden = true;
    Voice.reset(); Video.stop(); UI.stopCues();
    try { this.wakeLock?.release(); } catch {}
    const back = this.returnTo; this.returnTo = null;
    UI.show(back || (this.day ? "day" : "home"));
  },
  go(delta) {
    const n = this.cur + delta;
    if (n < 0) return;
    if (n >= this.steps.length) return this.finish();
    this.cur = n; this.render();
  },
  render() {
    const st = this.step();
    log("step", `${this.cur + 1}/${this.steps.length}`, st.type, st.key || "", st.set ? `set ${st.set}` : "", st.side || "");
    if (st.section === "cool" && this.day?.kind === "workout") this.record();
    UI.progress();
    if (st.type === "work") {
      Video.endRest();
      Video.showExercise(st.key);
      const plan = Narration.work(st);
      this.timer = st.dose.time && !st.preview
        ? { phase: "ready", left: plan.ready, total: st.dose.time, paused: false, t0: Date.now() }
        : { phase: null };
      UI.work(st);
      Voice.plan(plan.lines);
    } else {
      const next = this.nextWork();
      this.timer = { phase: "rest", left: st.dur, total: st.dur, paused: false, t0: Date.now() };
      UI.rest(st, next);                          // also covers the video with what's next (Video.rest)
      Voice.plan(Narration.rest(st, next));
    }
  },
  finish() {
    clearInterval(this.tickId); this.tickId = null; this.timer.phase = null;
    Video.stop(); UI.stopCues();
    const mins = Math.round((Date.now() - this.startedAt) / 60000);
    UI.finished(mins);
    if (!this.preview) Analytics.event("workout-finish", { plan: Analytics.plan(Plans.current), mins, sound: Sound.mode, from: HomeScreen.standalone() ? "home screen" : "browser" });
    Voice.sayNow([SAY.done()]);
    this.record();
  },
  // A session counts once its exercises are done: at the cool-down (which is optional) or the end
  record() {
    if (this.preview || this.recorded || !this.day || !this.plan) return;
    this.recorded = true;
    const i = this.plan.days.indexOf(this.day), mins = Math.round((Date.now() - this.startedAt) / 60000);
    History.add({ day: this.label, at: Date.now(), mins, plan: planId(this.plan), i,
      ...(this.day.kind === "activity" ? { part: this.label.split(" · ").pop() } : {}) });
  },

  tick() {
    Video.poll();
    UI.elapsed();
    Voice.tick();
    const t = this.timer, now = Date.now();
    if (!t.phase || t.paused) { t.t0 = now; return; }
    const before = Math.ceil(t.left);
    t.left -= (now - t.t0) / 1000; t.t0 = now;
    const whole = Math.ceil(t.left);
    if (whole !== before && whole >= 1 && whole <= 3) Beep.tick();
    UI.timer();
    if (t.left > 0) return;
    if (t.phase === "ready") this.startHold();
    else { t.phase = null; Beep.go(); this.go(1); }
  },
  // The hold starts: when "get in position" runs out, or at once with I'm ready
  startHold() {
    const t = this.timer;
    if (t.phase !== "ready") return;
    Object.assign(t, { phase: "work", left: t.total, paused: false, t0: Date.now() });
    Beep.go(); UI.timer();
  },
  togglePause() { this.timer.paused = !this.timer.paused; UI.pauseButton(); },
  // +15 s: more rest, or more time to get into position (the hold itself stays as long)
  addTime(sec) { const t = this.timer; if (t.phase !== "ready") t.total += sec; t.left += sec; UI.timer(); },

  async keepAwake() { try { this.wakeLock = await navigator.wakeLock?.request("screen"); } catch {} },
};

document.addEventListener("visibilitychange", () => {
  log(document.hidden ? "app hidden" : "app visible");
  // back from an AI chat on the Create screen: ask for the link it gave you
  if (!document.hidden && UI.screen === "create" && Date.now() - store.get("leftForChat", 0) < 3600e3) UI.showPaste(true);
  if (!document.hidden && UI.screen === "home" && Plans.current) UI.week();   // a new day since: redrawn
  if (document.hidden || !Video.active) return;
  if (Voice.playing && Voice.el.paused) Voice.el.play().catch((e) => log("voice resume failed:", e.name));
  Workout.keepAwake();
  setTimeout(() => Video.resume(), 300);        // iOS pauses video in the background
});

// A demo's still for exercise rows: YouTube's thumbnail (or the still in `thumb`, for a black
// first frame; tools/thumbs.mjs), on a calm placeholder while it loads
const thumb = (v) => `<img src="https://i.ytimg.com/vi/${v.id}/${v.thumb || "mqdefault"}.jpg" alt="" loading="lazy" width="320" height="180">`;
const SWAP_ICON = `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 4 3 8l4 4"/><path d="M3 8h14"/><path d="m17 20 4-4-4-4"/><path d="M21 16H7"/></svg>`;
// Icons for the plan menu (outline, like the swap icon)
const MENU_ICON = (d) => `<span class="menu-ic"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg></span>`;
const MENU_ICONS = {
  adjust: MENU_ICON('<path d="M4 6h10"/><path d="M18 6h2"/><circle cx="16" cy="6" r="2"/><path d="M4 12h4"/><path d="M12 12h8"/><circle cx="10" cy="12" r="2"/><path d="M4 18h12"/><path d="M20 18h0"/><circle cx="18" cy="18" r="2"/>'),
  ai: MENU_ICON('<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>'),
  share: MENU_ICON('<path d="M12 3v12"/><path d="m7 8 5-5 5 5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/>'),
  home: MENU_ICON('<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8v8"/><path d="M8 12h8"/>'),
  swap: MENU_ICON('<path d="M7 4 3 8l4 4"/><path d="M3 8h14"/><path d="m17 20 4-4-4-4"/><path d="M21 16H7"/>'),
};
// Days with no muscle map (rest, and each kind in ACTIVITIES) get an icon in the badge's place in Coming up
const DAY_ICON = (d) => `<span class="day-ic" aria-hidden="true"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${d}</svg></span>`;
const DAY_ICONS = {
  rest: DAY_ICON('<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>'),
  walk: DAY_ICON('<path d="M4 16v-2.38C4 11.5 2.97 10.5 3 8c.03-2.72 1.49-6 4.5-6C9.37 2 10 3.8 10 5.5c0 3.11-2 5.66-2 8.68V16a2 2 0 1 1-4 0Z"/><path d="M20 20v-2.38c0-2.12 1.03-3.12 1-5.62-.03-2.72-1.49-6-4.5-6C14.63 6 14 7.8 14 9.5c0 3.11 2 5.66 2 8.68V20a2 2 0 1 0 4 0Z"/><path d="M16 17h4"/><path d="M4 13h4"/>'),
  run: DAY_ICON('<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>'),
  cycle: DAY_ICON('<circle cx="18.5" cy="17.5" r="3.5"/><circle cx="5.5" cy="17.5" r="3.5"/><circle cx="15" cy="5" r="1"/><path d="M12 17.5V14l-3-3 4-3 2 3h2"/>'),
  swim: DAY_ICON('<path d="M2 7c.6.5 1.2 1 2.5 1C7 8 7 6 9.5 6c2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/><path d="M2 12c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/><path d="M2 17c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/>'),
  hike: DAY_ICON('<path d="m8 3 4 8 5-5 5 15H2L8 3z"/>'),
  sport: DAY_ICON('<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>'),
  class: DAY_ICON('<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>'),
};

/* ============================================================ Figure: the muscle map
   Body art traced from the owner's images (figures/<male|female>.json, see design/README.md):
   front (f) and back (b) views, each a list of [muscle, svg path, bounding box]. Screens write an
   empty slot (Figure.slot) and paint() fills every slot once the figure chosen on this device
   has loaded, and again when the choice changes. */
const Figure = {
  // Main muscles solid green; helping muscles striped green (the #fig-help pattern in index.html),
  // so the two read apart at a glance instead of by comparing two shades of green
  COLORS: { body: "#4b5260", main: "#3ddc97", help: "url(#fig-help)" },
  kind: store.get("figure", "male") === "female" ? "female" : "male",
  data: null, fetched: {},                        // kind → promise of that figure

  get(kind) {
    return this.fetched[kind] ||= fetch(`figures/${kind}.json?v=${BUILD}`).then((r) => r.json())
      .catch((e) => { delete this.fetched[kind]; log("figure not loaded:", e.message); });
  },
  // The chosen figure; the other one is fetched afterwards so switching is instant
  load() {
    return this.get(this.kind).then((d) => {
      if (d) { this.data = d; this.paint(); }
      this.get(this.kind === "male" ? "female" : "male");
    });
  },
  // Switching: the current figure stays on screen until the new one is ready
  choose(kind) {
    if (kind === this.kind) return;
    this.kind = kind;
    store.set("figure", kind);
    return this.load();
  },
  // type: "badge" (a circle framed on the main muscles) or "full" (front and back)
  slot(type, muscles, label = "") {
    return `<span class="fig ${type}" data-fig="${type}" data-m="${esc(JSON.stringify(muscles))}" role="img" aria-label="${esc(label)}"></span>`;
  },
  paint(root = document) {
    if (!this.data) return;
    for (const el of root.querySelectorAll("[data-fig]")) {
      const m = JSON.parse(el.dataset.m);
      el.innerHTML = el.dataset.fig === "badge" ? this.badge(m) : this.svg("f", m) + this.svg("b", m);
    }
  },
  svg(view, m, box = this.data[view].box) {
    const role = (n) => (m.main.includes(n) ? "main" : m.help.includes(n) ? "help" : "body");   // the class lets a screen recolour them
    return `<svg viewBox="${box.map((v) => Math.round(v)).join(" ")}" aria-hidden="true">${this.data[view].parts.map(([n, d]) => `<path class="${role(n)}" d="${d}" fill="${this.COLORS[role(n)]}"/>`).join("")}</svg>`;
  },
  // A square around the main muscles, on the view where they take up the most room
  badge(m) {
    const main = (view) => this.data[view].parts.filter(([n]) => m.main.includes(n)).map((p) => p[2]);
    const area = (view) => main(view).reduce((a, [, , w, h]) => a + w * h, 0);
    const view = area("f") >= area("b") ? "f" : "b", boxes = main(view);
    if (!boxes.length) return this.svg(view, m);
    const x0 = Math.min(...boxes.map((b) => b[0])), y0 = Math.min(...boxes.map((b) => b[1]));
    const x1 = Math.max(...boxes.map((b) => b[0] + b[2])), y1 = Math.max(...boxes.map((b) => b[1] + b[3]));
    const side = Math.max(420, 1.6 * Math.max(x1 - x0, y1 - y0));   // room for the body around them, for contrast
    return this.svg(view, m, [(x0 + x1 - side) / 2, (y0 + y1 - side) / 2, side, side]);
  },
  // A session's muscles: main = what its exercises mainly work (most often first), help = the rest
  session(entries) {
    const count = {}, help = new Set();
    for (const e of entries) {
      const m = variant(e.key, Workout.variantOf(e.key)).muscles;
      m.main.forEach((k) => { count[k] = (count[k] || 0) + 1; });
      m.help.forEach((k) => help.add(k));
    }
    const main = Object.keys(count).sort((a, b) => count[b] - count[a]);
    return { main, help: [...help].filter((k) => !count[k]) };
  },
};

// The plan part of whatever was pasted: "https://…/workout/#v1/…", "[https://…](https://…)" or "v1/…"
const planInText = (text) => (text || "").trim().match(/(?:#|^|\s|\()(v\d+\/[^\s)\]]+)/)?.[1] || null;

/* ============================================================ Plans: which plan is your week
   A plan arrives in a link (#v1/…) or is started from the Plans tab. The one you're following is
   remembered on the device, so the plain address brings you back to it. Someone who has never
   picked one lands on the Plans tab. (People who used the app before plans existed had the owner's
   week, stored as "plan": null; they keep it.) The address always carries the plan (#v1/…), so a
   bookmark, a shared link or a Home Screen icon opens that week. */
const Plans = {
  current: null,
  MAX_RECENT: 6,

  boot() {
    const hash = location.hash.slice(1), saved = REVIEW_MODE ? null : this.saved();
    // A Home Screen app starts at the address it was added from (your plan then) with storage of its
    // own; once you've picked a plan inside the app, that one is your week
    if (hash && !(HomeScreen.standalone() && typeof saved === "string")) return this.open(hash);
    const r = typeof saved === "string" ? parsePlan(saved) : null;
    if (r?.plan && !r.problems.length) this.use(r.plan);
    else if (saved === null) this.use(null);                       // before plans existed: the owner's week
    else this.none();
  },
  // the stored plan link; null for the owner's week in older versions; undefined if never chosen
  saved() { try { const v = localStorage.getItem(STORE_PREFIX + "plan"); return v === null ? undefined : JSON.parse(v); } catch { return undefined; } },
  // A plan link from an AI (or a bookmark): open it, or explain what needs fixing
  open(text) {
    const r = parsePlan(text);
    if (text !== this.saved()) Analytics.event("plan-link", { result: r.problems.length || !r.plan ? "needs a fix" : "ok", plan: Analytics.plan(r.plan) });
    log("plan link:", r.plan ? r.plan.title : "none", "problems:", r.problems.length, "fixes:", r.fixes.join("; "));
    if (r.problems.length || !r.plan) return UI.fix(r);
    store.set("leftForChat", 0);                    // the chat's link arrived: no need to ask for it
    this.use(r.plan);
  },
  // Make a plan your week (null: the owner's week, the example)
  use(plan) {
    if (!plan || plan.link === EXAMPLE_PLAN.link) plan = examplePlan();
    const program = PROGRAMS.find((p) => p.link === plan.link);   // a ready-made plan keeps its proper name
    if (program?.title) plan.title = program.title;
    this.current = plan;
    if (!TEST_MODE && !REVIEW_MODE) {
      store.set("plan", plan.link);
      store.set("plans", [{ link: plan.link, title: plan.title }, ...this.recent().filter((p) => p.link !== plan.link)].slice(0, this.MAX_RECENT));
      history.replaceState(null, "", this.url());
    }
    Workout.day = null;
    UI.home(); UI.show("home");
  },
  // No plan yet: My week says so, and you start on the Plans tab
  none() { this.current = null; UI.home(); UI.tab("plans"); },
  // This page's address for your week (bookmarkable: the plan lives in it)
  url() { return location.pathname + location.search + (this.current ? "#" + this.current.link : ""); },
  recent() { return REVIEW_MODE ? [] : store.get("plans", []); },
  // Take a plan off Your plans (never the one you're following)
  forget(link) { if (!REVIEW_MODE && link !== this.current?.link) store.set("plans", this.recent().filter((p) => p.link !== link)); },
  link(plan = this.current) { return SITE + "#" + plan.link; },
};
addEventListener("resize", () => UI.fitMuscleKey());   // turning the phone changes how much fits
// A new plan link opened while the app is already open (e.g. tapped in the AI chat)
window.addEventListener("hashchange", () => {
  const hash = location.hash.slice(1);
  if (hash && hash !== Plans.current?.link && !Video.active) Plans.open(hash);
});

/* ============================================================ HomeScreen: the app one tap away
   Phones in a browser get a quiet row on My week (gone once its sheet is closed with Got it) that
   explains adding the app to the Home Screen: three small pictures (iPhone Safari can't add it for
   you), or Chrome's own install prompt on Android when it offers one. The icon starts at the
   manifest's page with no start_url, i.e. the address you added it from, which carries your plan. */
const HomeScreen = {
  prompt: null,                                   // Chrome's install prompt, kept until asked for
  standalone: () => navigator.standalone === true || matchMedia("(display-mode: standalone)").matches,
  ios: () => /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1),
  android: () => /Android/.test(navigator.userAgent),
  offer() { return !this.standalone() && (this.ios() || this.android()) && !store.get("homeSeen", false); },
  // what the sheet shows: Chrome's prompt, or pictures of where to tap
  steps() {
    const menu = (items, on) => `<div class="mock menu">${items.map((t) => `<span>${t}</span>`).join("")}<span class="on">${on}</span><i class="tap"></i></div>`;
    const icon = `<div class="mock icons"><figure><img src="icons/icon-180.png" alt=""><figcaption>Workout</figcaption><i class="tap"></i></figure>
      <figure><i></i></figure><figure><i></i></figure><figure><i></i></figure><figure><i></i></figure><figure><i></i></figure></div>`;
    const open = ["Open it from the icon", "Your plan opens with it", icon];
    return this.android()
      ? [["Open Chrome's menu", "The ⋮ at the top", `<div class="mock bar"><span class="url">workout.ashwinraghavan.com</span><span class="on">⋮</span><i class="tap"></i></div>`],
        ["Add to Home screen", "Or Install app", menu(["New tab", "Bookmarks"], "Add to Home screen")], open]
      : [["Tap Share", "In Safari's toolbar, or its ⋯ menu", menu(["Bookmarks", "Find on Page"], "Share")],
        ["Add to Home Screen", "Under View More if it's not listed", menu(["Favorites", "Find on Page"], "Add to Home Screen")], open];
  },
};
addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); HomeScreen.prompt = e; });
addEventListener("appinstalled", () => { store.set("homeSeen", true); HomeScreen.prompt = null; if (Plans.current) UI.planCard(); });

/* ============================================================ UI */
const UI = {
  cueIdx: 0, cueTimer: null, rows: [],
  TABS: ["home", "plans", "exercises"],

  show(screen) {
    for (const id of ["home", "plans", "plan-view", "exercises", "day", "player", "create", "fix"]) $(id).hidden = id !== screen;
    this.screen = screen;
    const tabbed = this.TABS.includes(screen);
    $("tabbar").hidden = !tabbed;
    if (tabbed) this.tabNow = screen;
    for (const b of $("tabbar").querySelectorAll("button")) b.setAttribute("aria-current", b.dataset.tab === screen ? "page" : "false");
    window.scrollTo(0, 0);
    if (screen === "home" && Plans.current) this.week();
    if (screen === "day" && Workout.day) this.dayKit();
    if (screen === "day" || screen === "home") this.fitMuscleKey();   // it can only be measured while showing
  },
  tab(name) {
    if (name === "exercises") this.exercises();
    if (name === "plans") this.plans();
    this.show(name);
  },
  // Back to a screen: tabs re-render, others are shown as they were
  back(to) { if (this.TABS.includes(to)) this.tab(to); else this.show(to); },
  // Tapping an exercise anywhere plays its preview, then comes back here
  preview(key, d) { Workout.returnTo = this.screen; Workout.startPreview(key, d || dose(key)); },

  /* ---------- Plans: your own plans (made with AI), then the ready-made ones, filtered by goal;
     creating your own comes after browsing */
  goal: null,
  plans() {
    // rebuilt only when something on it changed, so coming back to the tab doesn't reload its photos
    const key = JSON.stringify([this.goal, Plans.current?.link, Plans.recent().map((p) => p.link)]);
    if (key === this.plansKey) return;
    this.plansKey = key;
    const chip = (k, name) => `<button class="chip" data-goal="${k}" aria-pressed="${this.goal === k}">${esc(name)}</button>`;
    $("plans-goals").innerHTML = chip("", "All").replace('aria-pressed="false"', `aria-pressed="${!this.goal}"`) + Object.entries(GOALS).map(([k, n]) => chip(k, n)).join("");
    const own = this.goal ? [] : this.ownPlans(), ready = this.readyPlans().filter((e) => !this.goal || e.goals.includes(this.goal));
    const cards = (list, first) => `<div class="plan-cards">${list.map((e, i) => this.planTile(e, first && i < 2)).join("")}</div>`;
    $("plans-list").innerHTML = (own.length ? `<div class="label section-label">Your plans</div>${cards(own, true)}<div class="label section-label">Ready-made plans</div>` : "")
      + cards(ready, !own.length) + `<div class="create-tile"><b>None of these quite fit?</b>
        <span class="muted">Tell an AI your goals, any aches and what you train with, and it builds a plan for you.</span>
        <button class="link-accent" id="plans-create-2">Create your own with AI ›</button></div>`;
    $("plans-create-2").onclick = () => this.create(false);
  },
  // Everything a plan's card and preview show. A ready-made plan (programs.js) has it written down;
  // for one you made, it's worked out from its exercises.
  readyPlans() {
    return PROGRAMS.map((p) => ({ id: p.id, plan: this.programPlan(p), goals: p.goals, level: p.level, mins: p.mins, gear: p.gear, about: p.about, photo: p.photo }));
  },
  ownPlans() {
    const known = new Set([EXAMPLE_PLAN.link, ...PROGRAMS.map((p) => p.link)]);
    const links = [Plans.current, ...Plans.recent()].filter((p) => p && !known.has(p.link) && !p.example).map((p) => p.link);
    return [...new Set(links)].map((link, i) => this.ownEntry(parsePlan(link).plan, `own-${i}`));
  },
  ownEntry(plan, id) {
    const keys = plan.days.flatMap((d) => (d.items || []).map((x) => x.key));
    const kind = keys.length && keys.every((k) => EX[k].type === "stretch") ? "stretch"
      : Object.keys(GEAR).reverse().find((g) => keys.some((k) => gearOf(k).includes(g))) || "bodyweight";
    return { id, plan, goals: [], own: true, mins: null, photo: OWN_PHOTOS[kind],
      level: keys.some((k) => EX[k].videos.some((_, vi) => variant(k, vi).level === "intermediate")) ? "intermediate" : "beginner",
      gear: kind === "stretch" ? "Stretching" : GEAR[kind].name,
      about: "Your own plan, made with AI. Open a day to see its exercises, or adjust the plan with AI." };
  },
  planEntry(id) { return [...this.ownPlans(), ...this.readyPlans()].find((e) => e.id === id); },
  // The card facts for any plan: a ready-made one's, or worked out for one you made
  entryOf(plan) { return this.readyPlans().find((e) => e.plan.link === plan.link) || this.ownEntry(plan, "own"); },
  // A card that makes one statement: how many days, what it is, what you need (the whole card opens it)
  planTile(e, eager) {
    const mine = Plans.current?.link === e.plan.link;
    return `<button class="plan-tile" data-id="${e.id}"><img class="plan-photo" src="${photoUrl(e)}" alt=""${eager ? "" : ' loading="lazy"'}>
      ${mine ? '<span class="mine">Your week</span>' : ""}
      ${this.planDays(e.plan)}
      <span class="plan-name">${esc(e.plan.title)}</span>
      <span class="plan-meta"><span class="plan-level">${this.levelLabel(e)}</span>${esc(this.planFacts(e, false))}</span>
      <span class="plan-chev" aria-hidden="true">›</span></button>`;
  },
  programPlan(p) {
    if (p.link === EXAMPLE_PLAN.link) return examplePlan();
    const plan = parsePlan(p.link).plan;
    if (p.title) plan.title = p.title;
    if (p.dayGoals) plan.days.forEach((d) => { d.goal = p.dayGoals[d.key]; });
    return plan;
  },
  // "3 days a week + 1 walk", with the number big
  planDays(plan) {
    const w = this.planWeek(plan);
    return `<span class="plan-days"><b>${w.train}</b> day${w.train === 1 ? "" : "s"} a week${w.extra ? ` <small>+ ${w.extra}</small>` : ""}</span>`;
  },
  levelLabel(e) { return e.own ? "Made with AI" : e.level === "beginner" ? "Beginner" : "Intermediate"; },
  // A plan's week: training days, and any walks or other activities ("3 days + 3 walks")
  planWeek(plan) {
    const acts = plan.days.filter((d) => d.kind === "activity"), train = plan.days.length - acts.length;
    const walks = acts.every((d) => d.activity.key === "walk"), n = acts.length;
    return { train, extra: n ? `${n} ${walks ? (n === 1 ? "walk" : "walks") : n === 1 ? "activity" : "activities"}` : "" };
  },
  // "35 min · Resistance bands"; with the week: "3 days + 3 walks · 35 min · Resistance bands"
  planFacts(e, week = true) {
    const w = this.planWeek(e.plan);
    return [week ? `${w.train} day${w.train === 1 ? "" : "s"}${w.extra ? ` + ${w.extra}` : ""}` : "", e.mins ? `${e.mins} min` : "", e.gear].filter(Boolean).join(" · ");
  },
  // One plan's preview: browsing never changes your week; "Start this plan" does, after asking
  planView(id) {
    const e = this.planEntry(id), plan = e.plan, mine = Plans.current?.link === plan.link;
    // each day's next date: your week as it stands, or as it would fall if you started today
    const s = schedule(plan, mine ? History.all() : [], Date.now(), 14);
    const next = (i) => s.upcoming.find((x) => x.i === i)?.date ?? null;
    const when = (i) => (next(i) == null ? DAY_NAMES[plan.days[i].d] : this.when(next(i)));
    // each day opens its day screen (muscles, exercises to preview, even a try-out session)
    const dayCard = (d, i) => `<button class="card plan-day" data-day="${i}">${this.dayMark(d)}<span><span class="label">${when(i)}</span><b>${esc(d.name)}</b>
      ${d.kind === "activity" ? "" : `<span class="areas">${esc(this.dayAreas(d))}</span>`}
      <span class="muted">${esc(d.kind === "activity" ? this.daySummary(d) : d.items.map((x) => EX[x.key].name).join(" · "))}</span></span><span class="chev">›</span></button>`;
    // in the order they'll come, with the rest days between them
    const order = plan.days.map((_, i) => i).sort((a, b) => (next(a) ?? Infinity) - (next(b) ?? Infinity));
    let days = "", prev = addDays(dayStart(Date.now()), -1);
    for (const i of order) { if (next(i) != null) days += this.restRow(prev, next(i)); days += dayCard(plan.days[i], i); prev = next(i) ?? prev; }
    days += this.restRow(prev, addDays(dayStart(Date.now()), 7));
    $("plan-view-body").innerHTML = `<div class="plan-hero"><img class="plan-photo" src="${photoUrl(e)}" alt="">
        <div>${this.planDays(e.plan)}<h1 class="title">${esc(plan.title)}</h1></div></div>
      <p class="plan-meta view-meta"><span class="plan-level">${this.levelLabel(e)}</span>${esc(this.planFacts(e, false))}</p>
      <p class="card-text">${esc(e.about)}</p>
      ${days}
      ${s.fixed || mine ? "" : '<p class="note">Your first workout is the day you start. Miss a day and the plan waits for you.</p>'}
      <p class="note"><button class="link" id="plan-adjust">Adjust it to suit you with AI</button>${
        e.own && !mine ? ' · <button class="link" id="plan-forget">Remove from Your plans</button>' : ""}</p>`;
    Figure.paint($("plan-view-body"));
    $("plan-view-body").onclick = (ev) => { const b = ev.target.closest("button[data-day]"); if (b) this.openDay(plan.days[+b.dataset.day], "plan-view", plan, when(+b.dataset.day)); };
    $("plan-adjust").onclick = () => this.create(true, plan.link);
    if ($("plan-forget")) $("plan-forget").onclick = () => { Plans.forget(plan.link); this.tab("plans"); };
    $("plan-start").textContent = mine ? "This is your week" : "Start this plan";
    $("plan-start").disabled = mine;
    $("plan-start").onclick = () => (Plans.current ? this.confirmPlan(plan) : this.startPlan(plan));
    $("plan-view-back").onclick = () => this.tab("plans");
    this.show("plan-view");
    Analytics.event("plan-view", { plan: Analytics.plan(plan) });
  },
  confirmPlan(plan) {
    $("plan-confirm-title").textContent = `Switch to ${plan.title}?`;
    $("plan-confirm-text").textContent = `It replaces ${Plans.current.title} as your week. You can switch back anytime from Plans.`;
    $("plan-confirm-no").textContent = `Keep ${Plans.current.title}`;
    $("plan-confirm").hidden = false;
    $("plan-confirm-yes").onclick = () => { $("plan-confirm").hidden = true; this.startPlan(plan); };
    $("plan-confirm-no").onclick = () => { $("plan-confirm").hidden = true; };
  },
  startPlan(plan) { log("start plan:", plan.title); Analytics.event("plan-start", { plan: Analytics.plan(plan) }); Plans.use(plan.example ? null : plan); },

  /* ---------- Exercises: the library, searchable and filterable */
  exFilter: { q: "", gear: null, area: null },
  exercises() {
    const F = this.exFilter;
    const chips = (list, on, attr) => list.map(([k, name]) => `<button class="chip" data-${attr}="${k}" aria-pressed="${on === k}">${esc(name)}</button>`).join("");
    $("ex-gear").innerHTML = chips(Object.entries(GEAR).map(([k, g]) => [k, g.name]), F.gear, "gear");
    $("ex-area").innerHTML = chips(Object.entries(AREAS).map(([k, a]) => [k, a.name]), F.area, "area");
    $("ex-search").value = F.q;
    this.exerciseList();
  },
  // What the filters leave, A to Z; grouped by body area (A to Z) under the area of its first main muscle
  exerciseMatches() {
    const F = this.exFilter, q = F.q.trim().toLowerCase(), allowed = F.gear && GEAR[F.gear].with;
    return Object.keys(EX).sort((a, b) => EX[a].name.localeCompare(EX[b].name)).filter((k) => {   // A to Z
      const ex = EX[k], v = ex.videos.map((_, vi) => variant(k, vi).name.toLowerCase());
      return (!q || v.some((n) => n.includes(q)) || ex.name.toLowerCase().includes(q) || muscleList(ex.muscles.main).toLowerCase().includes(q))
        && (!allowed || gearOf(k).some((g) => allowed.includes(g)))
        && (!F.area || areasOf(k).includes(F.area));
    });
  },
  exerciseList() {
    const listKey = JSON.stringify([this.exFilter, Figure.kind]);   // unchanged: keep the list (and its loaded thumbnails)
    if (listKey === this.exListKey) return;
    this.exListKey = listKey;
    const F = this.exFilter, keys = this.exerciseMatches(), n = keys.length;
    // "18 leg exercises you can do with dumbbells or just your body weight"
    const kit = { bodyweight: "with just your body weight", bands: "with bands or just your body weight",
      dumbbells: "with dumbbells or just your body weight", gym: "in a gym" }[F.gear];
    const what = `${n} ${F.area ? AREAS[F.area].name.toLowerCase().replace(/s$/, "") + " " : ""}exercise${n === 1 ? "" : "s"}`;
    $("ex-note").textContent = F.gear ? `${what} you can do ${kit}` : F.q || F.area ? `${what}` : `All ${n} exercises`;
    const groups = Object.keys(AREAS).map((a) => [a, keys.filter((k) => (F.area || areasOf(k)[0]) === a && areasOf(k).includes(a))]).filter(([, ks]) => ks.length);
    $("ex-results").innerHTML = n ? groups.map(([a, ks]) => `<div class="label section-label">${AREAS[a].name}</div>
      <div class="ex-list">${ks.map((k) => this.libraryRow(k)).join("")}</div>`).join("")
      : `<p class="note">No exercises match. Try fewer filters or another word.</p>`;
    Figure.paint($("ex-results"));
  },
  libraryRow(key) {
    const ex = EX[key], m = ex.muscles;
    return `<button class="ex-row" data-ex="${key}" aria-label="Preview ${esc(ex.name)}">
      ${thumb(ex.videos[0])}
      <div><div class="ex-title">${esc(ex.name)}</div><div class="ex-meta">${esc(muscleList(m.main))} · ${ex.level === "beginner" ? "Beginner" : "Intermediate"}</div></div>
      ${Figure.slot("badge", m, muscleList(m.main))}<span class="chev">›</span></button>`;
  },



  /* ---------- home */
  home() {
    const plan = Plans.current;
    $("week-empty").hidden = !!plan;
    for (const id of ["week-hero", "days", "plan-card"]) $(id).hidden = !plan;
    $("week-browse").onclick = () => this.tab("plans");
    $("week-create").onclick = () => this.create(false);
    $("home").classList.toggle("no-plan", !plan);
    if (!plan) {
      $("plan-title").textContent = ""; document.title = "Workout Coach";
      $("empty-photo").src = photoUrl(PROGRAMS.find((p) => p.id === "start"));
      return;
    }
    document.title = `${plan.title} · Workout Coach`;
    $("plan-title").textContent = plan.title;
    $("week-photo").src = photoUrl(this.entryOf(plan));
    $("plan-subtitle").textContent = plan.subtitle || this.planSummary(plan);
    this.weekKey = null;                            // the days are drawn when My week shows (show)
    this.planCard();
  },
  // My week's days: what's next (today's session, or the next one after a rest day), this round so
  // far, then the rest of the next seven days. Days follow when you train (schedule in plan.js).
  week() {
    const plan = Plans.current, now = Date.now(), log = History.all();
    const key = JSON.stringify([plan.link, log.length, log[log.length - 1]?.at, new Date(now).toDateString()]);
    if (key === this.weekKey) return;               // unchanged: keep what's drawn
    this.weekKey = key;
    const s = schedule(plan, log, now), [top, ...rest] = s.upcoming, what = (day) => day.goal || this.daySummary(day);
    let html = "";
    if (top) {
      const today = daysBetween(now, top.date) === 0, back = today && s.back && top.day.kind !== "activity";
      const trained = log.some((e) => !e.part && daysBetween(e.at, now) === 0);
      const [kicker, when] = back ? ["Welcome back", "Today"] : today ? [DAY_NAMES[new Date(now).getDay()], "Today"] : ["Up next", this.when(top.date)];
      const sub = back ? `Picking up where you left off · ${what(top.day)}` : today ? what(top.day) : `${trained ? "Done for today" : "Rest today"} · ${what(top.day)}`;
      // the muscle map as on the day screen (no swap icon: that lives with the day's details); an activity has its icon
      const m = top.day.kind === "activity" ? null : Figure.session(top.day.items);
      const head = `<span class="day-focus">${esc(top.day.name)}</span><span class="goal">${esc(sub)}</span>`;
      html += `<button class="day-card today" data-u="0"><span class="day-name label"><span>${kicker}</span><span class="today">${when}</span></span>
        ${m ? `${head}<span class="day-muscles">${Figure.slot("full", m, muscleList(m.main))}${this.muscleGroups(m)}</span>`
          : `<span class="act-head">${this.dayMark(top.day)}<span>${head}</span></span>`}</button>`;
    }
    if (s.done.length) {
      const n = Math.min(new Set(s.done.map((e) => e.i)).size, s.size);
      html += `<div class="round"><div class="label day-name"><span>${s.fixed ? "This week" : "This round"}</span><span>${n} of ${s.size}</span></div>
        <div class="round-bar" aria-hidden="true">${Array.from({ length: s.size }, (_, k) => `<i${k < n ? ' class="on"' : ""}></i>`).join("")}</div>
        ${s.done.map((e, k) => `<button class="round-row" data-done="${k}"><span><span class="tick" aria-hidden="true">✓</span>${esc(e.day.name)}</span><span class="muted">${this.when(e.at)}</span><span class="chev" aria-hidden="true">›</span></button>`).join("")}</div>`;
    }
    html = `<div class="week-top">${html}</div>`;
    if (rest.length) {
      let rows = "", prev = top.date;
      rest.forEach((u, k) => {
        rows += this.restRow(prev, u.date, true) + `<button class="coming-row" data-u="${k + 1}">
          ${this.dayMark(u.day)}<span><b>${esc(u.day.name)}</b><small>${esc(what(u.day))}</small></span><span class="muted">${this.when(u.date)}</span><span class="chev" aria-hidden="true">›</span></button>`;
        prev = u.date;
      });
      html += `<div class="label section-label">Coming up</div><div class="coming">${rows + this.restRow(prev, addDays(dayStart(now), 7), true)}</div>`;
    }
    const total = History.count(), note = [s.fixed ? "" : "Miss a day and your plan waits for you.", total ? `Workouts done: ${total}` : ""].filter(Boolean).join(" · ");
    if (note) html += `<p class="note">${note}</p>`;
    $("days").innerHTML = html;
    Figure.paint($("days"));
    this.fitMuscleKey();
    // a finished day opens like the days to come: its kicker says it's done and when, and Start reads "Start again"
    $("days").onclick = (e) => {
      const b = e.target.closest("[data-u], [data-done]");
      if (b?.dataset.u) { const u = s.upcoming[+b.dataset.u]; this.openDay(u.day, "home", plan, this.when(u.date)); }
      else if (b) { const d = s.done[+b.dataset.done]; this.openDay(d.day, "home", plan, `Done · ${this.when(d.at)}`, true); }
    };
  },
  // The days with nothing on them between two dates (neither included), shown like any other day
  // (a row in Coming up, a card in a preview) with nothing to tap
  restRow(after, before, inList = false) {
    const first = addDays(after, 1), last = addDays(before, -1);
    if (first > last) return "";
    const n = daysBetween(first, last) + 1, a = this.when(first), b = this.when(last);
    const days = n === 1 ? a : n === 2 ? `${a} and ${b}` : `${a} to ${b}`, what = `Rest day${n === 1 ? "" : "s"}`;
    return inList
      ? `<div class="coming-row rest">${DAY_ICONS.rest}<span><b>${what}</b><small>Time to recover</small></span><span class="muted">${days}</span><span class="chev" aria-hidden="true">›</span></div>`
      : `<div class="card plan-day rest">${DAY_ICONS.rest}<span><span class="label">${days}</span><b>${what}</b><span class="muted">Time to recover</span></span><span class="chev" aria-hidden="true">›</span></div>`;
  },
  // "Today", "Tomorrow", "Yesterday", a weekday this coming week, "3 days ago" (a weekday could be
  // either way: last Saturday beside next Saturday), else "8 Nov"
  when(date, now = Date.now()) {
    const n = daysBetween(now, date);
    return n === 0 ? "Today" : n === 1 ? "Tomorrow" : n === -1 ? "Yesterday" : n > 1 && n < 7 ? DAY_NAMES[new Date(date).getDay()]
      : n < 0 && n > -7 ? `${-n} days ago` : new Date(date).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
  },
  planSummary(plan) {
    const count = (kind, word) => { const n = plan.days.filter((d) => d.kind === kind).length; return n ? `${n} ${word} day${n === 1 ? "" : "s"}` : ""; };
    return [count("workout", "workout"), count("activity", "activity"), count("stretch", "stretch")].filter(Boolean).join(" · ");
  },
  daySummary(day) {
    if (day.kind === "activity") {
      const act = ACTIVITIES[day.activity.key].name, mins = day.activity.mins ? `${day.activity.mins} min` : "";
      return [act.toLowerCase() === day.name.toLowerCase() ? "" : act, mins].filter(Boolean).join(" · ") || act;
    }
    const n = day.items.length, count = `${n} ${day.kind === "stretch" ? "stretch" : "exercise"}${n === 1 ? "" : day.kind === "stretch" ? "es" : "s"}`;
    return [this.dayAreas(day), count].filter(Boolean).join(" · ");     // "Chest, back, shoulders and arms · 6 exercises"
  },
  // A day at a glance, beside its name in a list: a badge of its main muscles, or its activity's icon
  dayMark(day) {
    if (day.kind === "activity") return DAY_ICONS[day.activity.key];
    const m = Figure.session(day.items);
    return Figure.slot("badge", m, muscleList(m.main));
  },
  // The body areas a day works, in the day's order (main lifts come first): "Chest, back, shoulders and arms"
  dayAreas(day) {
    const areas = [...new Set((day.items || []).flatMap((x) => areasOf(x.key)))].map((a, k) => (k ? AREAS[a].name.toLowerCase() : AREAS[a].name));
    return areas.length > 1 ? `${areas.slice(0, -1).join(", ")} and ${areas.at(-1)}` : areas[0] || "";
  },
  // Under the days: one row that opens a sheet to change your week with AI, share it, or switch plan
  planCard() {
    $("plan-card").innerHTML = (HomeScreen.offer() ? `<button class="menu-row" id="pc-home">${MENU_ICONS.home}<span><b>Add to your Home Screen</b>
      <small>Opens like an app, one tap away</small></span><span class="chev">›</span></button>` : "")
      + `<button class="menu-row" id="pc-open">${MENU_ICONS.adjust}<span><b>Change or share this plan</b>
      <small>Adjust it with AI, share it, or switch</small></span><span class="chev">›</span></button>`;
    $("pc-open").onclick = () => this.planMenu();
    if ($("pc-home")) $("pc-home").onclick = () => this.homeSheet();
  },
  // How to put the app on the Home Screen: Chrome's install prompt where there is one, else pictures
  homeSheet() {
    const install = !!HomeScreen.prompt, steps = install ? [] : HomeScreen.steps();
    Analytics.event("home-screen-help", { phone: HomeScreen.android() ? "android" : "iphone", install });
    $("home-how").innerHTML = steps.map(([t, d, pic]) => `<li>${pic}<b>${t}</b><span>${d}</span></li>`).join("");
    $("home-how").setAttribute("aria-label", steps.map(([t, d]) => `${t}: ${d}`).join(". "));
    $("home-how").hidden = install;
    $("home-install").hidden = !install;
    const close = () => { $("home-sheet").hidden = true; };
    $("home-install").onclick = async () => {
      HomeScreen.prompt.prompt();
      const { outcome } = await HomeScreen.prompt.userChoice;
      log("install prompt:", outcome);
      Analytics.event("install", { outcome });
      HomeScreen.prompt = null; close();
      if (outcome === "accepted") { store.set("homeSeen", true); this.planCard(); }
    };
    $("home-done").textContent = install ? "Not now" : "Got it";
    $("home-done").onclick = () => { close(); if (!install) { store.set("homeSeen", true); this.planCard(); } };
    $("home-sheet").onclick = (e) => { if (e.target === $("home-sheet")) close(); };   // tap outside the sheet
    $("home-sheet").hidden = false;
  },
  planMenu() {
    const opt = (id, icon, title, sub) => `<button class="menu-opt" id="${id}">${MENU_ICONS[icon]}<span><b>${title}</b><small>${sub}</small></span></button>`;
    $("plan-menu-title").textContent = Plans.current.title;
    $("plan-menu-status").textContent = "";
    $("plan-menu-opts").innerHTML = opt("pm-change", "ai", "Change it with AI", "Your AI gets this plan and asks what to change")
      + opt("pm-share", "share", "Share", "Send the link: it opens this exact plan")
      + opt("pm-switch", "swap", "Switch plan", "Your own plans and the ready-made ones");
    const close = () => { $("plan-menu").hidden = true; };
    $("pm-change").onclick = () => { close(); this.create(true); };
    $("pm-switch").onclick = () => { close(); this.tab("plans"); };
    // the phone's share sheet where there is one (Messages, WhatsApp, AirDrop…); otherwise copy the link
    $("pm-share").onclick = async () => {
      Analytics.event("share", { plan: Analytics.plan(Plans.current) });
      const url = Plans.link();
      if (navigator.share) {
        try { await navigator.share({ title: Plans.current.title, url }); close(); return; }
        catch (e) { if (e.name === "AbortError") return; }
      }
      $("plan-menu-status").textContent = (await copyText(url)) ? "Link copied" : "Couldn't copy the link";
    };
    $("plan-menu-cancel").onclick = close;
    $("plan-menu").onclick = (e) => { if (e.target === $("plan-menu")) close(); };   // tap outside the sheet
    $("plan-menu").hidden = false;
  },

  /* ---------- create or change a plan with an AI */
  create(change, link = Plans.current?.link) {
    const text = coachPrompt(change ? link : null), from = this.screen;
    $("create-back").onclick = () => this.back(from || "home");
    $("create-title").textContent = change ? "Change your plan" : "Create your own plan";
    $("create-intro").textContent = change
      ? "Your AI chat changes your plan with you. It takes a few minutes."
      : "Your own AI chat builds a plan around you, in about five minutes.";
    // what happens, as three small pictures you can take in at a glance: pick an AI, chat, tap the link
    const bubbles = (lines) => lines.map(([who, t]) => `<p class="${who}">${t}</p>`).join("");
    const steps = [
      ["Pick your AI", change ? "It gets your plan" : "It becomes your coach",
        `<div class="mock pick">${AI_CHATS.map((ai, i) => `<span${i === 1 ? ' class="on"' : ""}>${esc(ai.name)}</span>`).join("")}<i class="tap"></i></div>`],
      [change ? "Say what to change" : "Answer its questions", change ? "It asks, then updates it" : "About 8, one at a time",
        `<div class="mock chat">${bubbles(change
          ? [["them", "What would you like to change?"], ["me", "Add a Thursday"], ["them", "Here's your new week…"]]
          : [["them", "What do you want from it?"], ["me", "Get stronger"], ["them", "Does anything ache?"]])}</div>`],
      [change ? "Tap your new link" : "Tap your link", "It opens here as your weekly plan",
        `<div class="mock chat">${bubbles([["them", "Here's your plan: <u>tap to open</u>"]])}<i class="tap"></i>
          <div class="mock-week"><strong>My week</strong><span>Mon · Full body</span></div></div>`],
    ];
    $("create-how").innerHTML = steps.map(([t, d, pic]) => `<li>${pic}<b>${t}</b><span>${d}</span></li>`).join("");
    $("create-how").setAttribute("aria-label", steps.map(([t, d]) => `${t}: ${d}`).join(". "));
    // Every choice is a plain link, so the phone can hand it to the AI's app when it's installed.
    // Where the chat can't take the message in its address, the same tap copies it first.
    $("ai-list").innerHTML = AI_CHATS.map((ai, i) => `<a class="ai-btn" data-i="${i}" href="${esc(chatLink(ai, text))}" target="_blank" rel="noopener">
      <b>${esc(ai.name)}</b><small>${esc(ai.note)}</small></a>`).join("");
    const say = (msg) => { $("create-status").textContent = msg; $("create-status").hidden = !msg; };
    $("ai-list").onclick = (e) => {
      const a = e.target.closest("a.ai-btn"), ai = a && AI_CHATS[+a.dataset.i];
      if (!ai) return;
      this.leftForChat();
      Analytics.event("ai-chat", { ai: ai.name, change: !!change });
      if (!ai.paste) return;
      copyText(text).then((ok) => say(ok ? `✓ Your message is copied. In ${ai.name}, tap the message box, paste, and send.`
        : `Couldn't copy the message. Tap "Copy the message" below, then paste it into ${ai.name}.`));
    };
    // the link pasted back from the chat: a whole address, a Markdown link, or just the plan part.
    // Its box appears once you've been to a chat and come back (or ask for it), not before.
    $("plan-paste").value = ""; $("plan-paste-status").textContent = "";
    $("paste-card").hidden = true;
    if (Date.now() - store.get("leftForChat", 0) < 3600e3) this.showPaste(true);
    $("show-paste").onclick = () => this.showPaste(false);
    const label = () => { $("plan-paste-go").textContent = $("plan-paste").value.trim() ? "Open" : "Paste"; };
    $("plan-paste").oninput = label; label();
    $("plan-paste-form").onsubmit = async (e) => {
      e.preventDefault();
      if (!$("plan-paste").value.trim()) {                  // "Paste": take it from the clipboard (asks on phones)
        try { $("plan-paste").value = await navigator.clipboard.readText(); } catch { return $("plan-paste").focus(); }
        label();
      }
      const plan = planInText($("plan-paste").value);
      if (!plan) { $("plan-paste-status").textContent = "That doesn't look like a plan link. It starts with the app's address and has #v1/ in it."; return; }
      Plans.open(plan);
    };
    $("copy-prompt").onclick = async () => { this.leftForChat(); Analytics.event("ai-chat", { ai: "other", change: !!change }); say((await copyText(text)) ? "✓ Your message is copied. Paste it into any AI chat and send." : "Couldn't copy the message."); };
    say("");
    this.show("create");
  },

  // Off to an AI chat: when you come back, Create asks for the link it gave you
  leftForChat() { store.set("leftForChat", Date.now()); },
  showPaste(back) {
    $("paste-title").textContent = back ? "Back from your chat?" : "Paste your plan link";
    $("paste-text").textContent = back ? "Tap the link your AI gave you. If you can't tap it, copy it and paste it here."
      : "The link your AI gave you at the end of the chat.";
    $("paste-card").hidden = false;
    $("paste-card").classList.toggle("back", back);
    if (back) window.scrollTo(0, 0);
  },

  /* ---------- a plan link with mistakes: say what, and give the person a message for their AI */
  fix(r) {
    const message = "The workout app couldn't read parts of my plan link:\n"
      + r.problems.map((p) => `- ${p}`).join("\n")
      + "\nPlease fix only those parts, using the exercises and amounts from your instructions, and give me the corrected link.";
    $("fix-msg").textContent = message;
    $("fix-status").textContent = "";
    $("fix-copy").onclick = async () => { $("fix-status").textContent = (await copyText(message)) ? "Copied. Paste it into your AI chat." : "Couldn't copy; select the message and copy it."; };
    $("fix-anyway").hidden = !r.plan;
    $("fix-anyway").onclick = () => Plans.use(r.plan);
    $("fix-home").onclick = () => { history.replaceState(null, "", location.pathname + location.search); Plans.boot(); };
    this.show("fix");
  },

  /* ---------- day */
  // from: the screen its back button returns to (your week, or the plan being previewed)
  openDay(day, from = "home", plan = Plans.current, when = DAY_NAMES[day.d], again = false) {
    this.dayFrom = from; this.dayAgain = again;
    $("day-back").textContent = from === "home" ? "‹ Days" : "‹ Plan";
    Object.assign(Workout, { day, plan, warm: true, cool: true });
    $("day-kicker").textContent = when;
    $("day-title").textContent = day.name;
    this.day();
    this.show("day");
  },
  exRow(entry) {
    const ex = EX[entry.key], m = variant(entry.key, Workout.variantOf(entry.key)).muscles;
    this.rows.push(entry);
    return `<button class="ex-row" data-r="${this.rows.length - 1}" aria-label="Preview ${esc(ex.name)}">
      ${thumb(ex.videos[Workout.variantOf(entry.key)] || ex.videos[0])}
      <div><div class="ex-title">${esc(ex.name)}</div><div class="ex-meta">${esc(this.amount(entry.dose))} · ${esc(muscleList(m.main))}</div></div>
      ${Figure.slot("badge", m, muscleList(m.main))}<span class="chev">›</span></button>`;
  },
  amount(d) {
    const amount = d.time ? `${fmt(d.time)}${d.perSide ? " each side" : ""}` : amountText(d);
    return d.sets > 1 ? `${d.sets} × ${amount}` : amount;
  },
  // Front and back figures for the day's own exercises, with a small swap icon under them to view
  // the other figure (a way of looking at the picture, not a workout setting; remembered on the device)
  dayMuscles(entries) {
    const s = Figure.session(entries), other = Figure.kind === "male" ? "female" : "male";
    return `<div class="day-muscles">${Figure.slot("full", s, muscleList(s.main))}${this.muscleGroups(s)}
      <button class="fig-toggle" data-kind="${other}" aria-label="Show ${other} figure" title="Show ${other} figure">${SWAP_ICON}</button></div>`;
  },
  // The figure's key: each group marked by a bar drawn like its muscles (solid main, striped helping)
  muscleGroups(m) {
    const group = (label, tone, keys) => keys.length
      ? `<div class="muscle-group ${tone}"><div class="label">${label}</div><div class="names" data-keys="${keys.join(",")}">${esc(muscleList(keys))}</div></div>` : "";
    return `<div class="muscle-groups">${group("Main", "main", m.main)}${group("Helping", "help", m.help)}</div>`;
  },
  // Swapping the figure redraws only the figure card, not the exercise rows
  redrawDayMuscles() {
    const card = $("day-body").querySelector(".day-muscles");
    card.outerHTML = this.dayMuscles(this.dayMain);
    Figure.paint($("day-body").querySelector(".day-muscles"));
    this.fitMuscleKey();
  },
  // A figure card's key (the day screen's, My week's next workout) stays within the figures' height:
  // a long list ends "and 3 more" (helping muscles give way first); the figures still show every muscle
  fitMuscleKey() {
    for (const card of document.querySelectorAll(".day-muscles")) if (card.offsetParent) this.fitKey(card);
  },
  fitKey(card) {
    const fig = card.querySelector(".fig.full"), key = card.querySelector(".muscle-groups");
    const groups = [...key.querySelectorAll(".names")].map((el) => ({ el, keys: el.dataset.keys.split(","), n: 0 }));
    const show = (g) => { g.el.textContent = muscleList(g.keys.slice(0, g.n)) + (g.n < g.keys.length ? ` and ${g.keys.length - g.n} more` : ""); };
    groups.forEach((g) => { g.n = g.keys.length; show(g); });
    const over = () => key.getBoundingClientRect().bottom > fig.getBoundingClientRect().bottom + 0.5;   // below the feet
    for (const g of [...groups].reverse()) while (over() && g.n > 1) { g.n--; show(g); }
  },
  // A part of the day; `id` gives its header a line for the kit it adds (dayKit)
  section(label, entries, id) {
    return entries.length ? (id ? `<div class="section-head"><span class="label">${label}</span><small id="${id}-sub"></small></div>` : `<div class="label section-label">${label}</div>`)
      + `<div class="ex-list">${entries.map((e) => this.exRow(e)).join("")}</div>` : "";
  },
  // An optional part of the day (warm-up, cool-down): its section header carries the switch, and
  // its exercises are listed only while it's on (switching just shows or hides them: nothing reloads)
  optional(id, on, label, sub, entries, what) {
    return `<div class="section-head"><span class="label">${label}</span><small id="${id}-sub" data-sub="${sub}">${sub}</small>
      <button class="switch" id="${id}" aria-pressed="${on}" aria-label="Include the ${what}"></button></div>
      <div class="ex-list" id="${id}-list"${on ? "" : " hidden"}>${entries.map((e) => this.exRow(e)).join("")}</div>`;
  },
  day() {
    const W = Workout, day = W.day, all = W.parts(day), p = W.parts(day, W.warm, W.cool), label = `${DAY_NAMES[new Date().getDay()]} · ${day.name}`;
    this.rows = [];
    if (day.kind === "activity") {
      const act = ACTIVITIES[day.activity.key];
      $("day-body").innerHTML = `<div class="match-card"><div class="act-head">${this.dayMark(day)}<b>${esc(this.daySummary(day))}</b></div><p class="muted" style="margin-top:6px">${esc(act.tip)} No lifting today: do the warm-up before you start and the cool-down stretches afterwards.</p></div>`
        + this.section("Warm-up before", all.warm, "wu-toggle") + this.section("Cool-down after", all.cool, "cd-toggle");
      $("start-bar").innerHTML = `<button class="big-btn" id="start-pre">Warm-up ▶</button><button class="big-btn" id="start-post">Cool-down ▶</button>`;
      $("start-pre").onclick = () => W.start({ warm: true, cool: false, label: `${label} · warm-up` });
      $("start-post").onclick = () => W.start({ warm: false, cool: true, label: `${label} · cool-down` });
    } else {
      this.dayMain = all.main;
      $("day-body").innerHTML = this.dayMuscles(all.main)
        + (all.warm.length ? this.optional("wu-toggle", W.warm, "Warm-up", `${all.warm.length} moves · ${all.warm.length === WARMUP.length ? "6–8" : `about ${Math.round(all.warm.length * 1.4)}`} min`, all.warm, "warm-up") : "")
        + this.section(day.kind === "stretch" ? "Stretches" : "Workout", p.main)
        + (all.cool.length ? this.optional("cd-toggle", W.cool, "Cool-down stretches", `${all.cool.length} stretches · about ${all.cool.length * 3} min`, all.cool, "cool-down stretches") : "");
      $("start-bar").innerHTML = `<button class="big-btn" id="start-btn">${this.dayAgain ? "Start again" : "Start workout"} ▶</button>`;
      $("start-btn").onclick = () => W.start({ warm: W.warm, cool: W.cool, label });
      const flip = (id, part) => { W[part] = !W[part]; $(id).setAttribute("aria-pressed", W[part]); $(`${id}-list`).hidden = !W[part]; };
      if ($("wu-toggle")) $("wu-toggle").onclick = () => flip("wu-toggle", "warm");
      if ($("cd-toggle")) $("cd-toggle").onclick = () => flip("cd-toggle", "cool");
    }
    // Only phones mirror to a TV; the tip sits where you're about to start
    if (matchMedia("(pointer: coarse)").matches)
      $("day-body").insertAdjacentHTML("beforeend", `<p class="note tv-tip">Want it bigger? Mirror your phone to a TV: turn off Rotation Lock, hold the phone sideways, then Control Center → Screen Mirroring.</p>`);
    $("day-body").onclick = (e) => {
      const f = e.target.closest(".fig-toggle");
      if (f) { Figure.choose(f.dataset.kind); return this.redrawDayMuscles(); }
      const r = e.target.closest(".ex-row"); if (r) { const x = this.rows[+r.dataset.r]; this.preview(x.key, x.dose); }
    };
    this.dayKit();
    Figure.paint($("day-body"));
    this.fitMuscleKey();
  },
  // What the day needs, from its own exercises (with the demos chosen for them): "You'll need dumbbells
  // and an adjustable bench" under the title; the warm-up and cool-down headers add what they need on top
  // (the cool-down: "a doorway, a couch or wall and a cushion"). Redone in place when the day shows
  // again, since a preview may have switched an exercise to a demo with other kit.
  dayKit() {
    const W = Workout, day = W.day, all = W.parts(day), names = (ks) => listText(ks.map((k) => KIT[k].name));
    const kit = (entries, have) => kitFor(entries.map((e) => ({ key: e.key, vi: W.variantOf(e.key) })), have);
    const main = kit(all.main), line = $("day-kit");
    line.hidden = day.kind === "activity";
    line.textContent = [main.need.length ? `You'll need ${names(main.need)}` : "No equipment needed",
      main.optional.length ? `${names(main.optional)} optional` : ""].filter(Boolean).join(" · ");
    for (const [id, part] of [["wu-toggle", all.warm], ["cd-toggle", all.cool]]) {
      const el = $(`${id}-sub`), adds = kit(part, main.need).need;
      if (el) el.textContent = [el.dataset.sub, adds.length ? names(adds) : ""].filter(Boolean).join(" · ");
    }
  },

  /* ---------- player: top bar */
  progress() {
    const W = Workout, work = W.steps.filter((s) => s.type === "work").length;
    const done = W.steps.slice(0, W.cur).filter((s) => s.type === "work").length;
    this.whereText = W.preview ? "Preview" : `${W.label} · ${Math.min(done + 1, work)}/${work}`;
    $("progress").parentElement.hidden = W.preview;
    $("progress").style.width = `${(100 * W.cur) / Math.max(1, W.steps.length)}%`;
    this.elapsed();
  },
  elapsed() { $("where").textContent = `${this.whereText} · ${fmt((Date.now() - Workout.startedAt) / 1000)}`; },
  demoNav() {
    const multi = Video.list.length > 1, v = Video.current();
    $("vid-prev").hidden = $("vid-next").hidden = $("vid-count").hidden = !multi;
    $("vid-count").textContent = `Demo ${Video.idx + 1}/${Video.list.length}${v.label ? ` · ${v.label}` : ""}`;
  },
  speaker(on) {
    return `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M11 5 6 9H3v6h3l5 4z" fill="currentColor"/>${on ? '<path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/>' : '<path d="M3 3l18 18"/>'}</svg>`;
  },
  soundButtons() {
    const set = (el, on, label, title = "") => {
      el.innerHTML = `${this.speaker(on)}<span>${label}</span>`;
      el.classList.toggle("on", on); el.setAttribute("aria-pressed", on); el.title = title;
    };
    const video = Sound.mode === "video", silentDemo = video && !Video.talks();
    set($("voice-btn"), Sound.coachSpeaks(), "Coach", silentDemo ? "This demo has no voice, so the coach is talking" : "");
    set($("sound-btn"), video, "Video");
    $("sound-btn").classList.toggle("idle", silentDemo);
  },

  /* ---------- player: exercise */
  context(st) {
    // which set you're on is the set tracker's job (beside the target), not this line's
    const what = st.preview ? `${this.facts(st.key, Workout.variantOf(st.key)).level}${st.sets > 1 ? ` · ${st.sets} sets` : ""}`
      : st.section === "warm" ? "Warm-up" : st.section === "cool" ? "Cool-down" : "";
    const m = variant(st.key, Workout.variantOf(st.key)).muscles;
    return [what && esc(what), st.side && `<span class="side">${st.side}</span>`, `<span class="muscles">${esc(muscleList(m.main))}</span>`].filter(Boolean).join(" · ");
  },
  // Where you are in an exercise's sets, big enough to read from across the room: a bar per set
  // (done, now, to come) and "Set 2 of 3", or "Last set"
  setTracker(st) {
    if (st.preview || st.sets < 2) return "";
    const bars = Array.from({ length: st.sets }, (_, i) => `<i class="${i < st.set - 1 ? "done" : i === st.set - 1 ? "now" : ""}"></i>`).join("");
    return `<span class="sets" id="set-tracker">${bars}<em>${st.set === st.sets ? "Last set" : `Set ${st.set} of ${st.sets}`}</em></span>`;
  },
  // An exercise's quick facts. A preview shows each beside what it's about (level in the top line,
  // equipment under the target, joints with the safety line); the rest screen, all on one line.
  facts(key, vi) {
    const v = variant(key, vi), joints = (l) => l.map((j) => JOINTS[j]).join(", ");
    return { level: v.level === "beginner" ? "Beginner" : "Intermediate",
      equip: kitText(key, vi),
      joints: [v.easyOn.length ? `Easy on ${joints(v.easyOn)}` : "", v.loads.length ? `Loads ${joints(v.loads)}` : ""].filter(Boolean).join(" · ") };
  },
  exerciseFacts(key, vi) { const f = this.facts(key, vi); return [f.level, f.equip, f.joints].filter(Boolean).join(" · "); },
  target(d) {
    return d.time ? `<b>${fmt(d.time)}</b> ${d.perSide ? "each side" : "hold"}`
      : `<b>${esc(d.reps)}${d.measure === "m" ? " m" : ""}</b> ${esc(d.unit)}`;
  },
  work(st) {
    const vi = Workout.variantOf(st.key), v = variant(st.key, vi), hold = st.dose.time && !st.preview, f = st.preview && this.facts(st.key, vi);
    $("panel").innerHTML = `<div class="panel-body">
      <div class="context">${this.context(st)}</div>
      <div class="head"><div class="head-text"><h2 class="name">${esc(v.name)}</h2>
        ${hold ? `<div class="hold" id="hold"><span class="clock" id="clock"></span><span class="hold-side">${this.setTracker(st)}<span class="state" id="hold-state"></span></span></div>`
               : `<div class="target-row"><div class="target">${this.target(st.dose)}</div>${this.setTracker(st)}${f ? `<p class="equip">${esc(f.equip)}</p>` : ""}</div>`}</div>
        ${Figure.slot("badge", v.muscles, muscleList(v.muscles.main))}</div>
      <i class="grow"></i>
      <div class="focus"><div class="label">Focus</div><p>${esc(v.key)}</p></div>
      <div class="form">
        <ul class="cues" id="cues">${v.cues.map((c, i) => `<li${i ? "" : ' class="on"'}>${esc(c)}</li>`).join("")}</ul>
        <div class="dots" id="dots">${v.cues.map((_, i) => `<i${i ? "" : ' class="on"'}></i>`).join("")}</div>
      </div>
      <i class="grow"></i>
      <p class="safety">${esc(v.stop)}</p>
      ${f && f.joints ? `<p class="joints">${esc(f.joints)}</p>` : ""}
      </div>
      <div class="controls">
        ${st.preview ? `<button class="ctl primary" id="c-done">Close</button>`
          : `${Workout.cur > 0 ? `<button class="ctl" id="c-prev" aria-label="Previous step" title="Previous step">‹</button>` : ""}${hold ? `<button class="ctl" id="c-pause">+15s</button>` : ""}${
             Workout.inWarmup() ? `<button class="ctl" id="c-skipwarm">Skip warm-up</button>` : ""}
             <button class="ctl primary" id="c-done">${hold ? "I'm ready" : "Done ✓"}</button>`}
      </div>`;
    // a hold: while you get into position, I'm ready starts it and +15s gives more time; then Pause and Skip
    const ready = () => Workout.timer.phase === "ready";
    $("c-done").onclick = st.preview ? () => Workout.exit() : () => { if (ready()) return Workout.startHold(); Beep.done(); Workout.go(1); };
    if ($("c-skipwarm")) $("c-skipwarm").onclick = () => Workout.skipWarmup();
    if ($("c-prev")) $("c-prev").onclick = () => Workout.go(-1);   // only when there's a step to go back to
    if (hold) $("c-pause").onclick = () => (ready() ? Workout.addTime(15) : Workout.togglePause());
    $("cues").onclick = () => this.showCue(this.cueIdx + 1, true);   // tap for the next cue
    this.cueIdx = 0; this.restartCues();
    this.timer();
    Figure.paint($("panel"));
  },
  timer() {
    const t = Workout.timer;
    if (t.phase === "rest") {
      if (!$("rest-num")) return;
      $("rest-num").textContent = Math.max(0, Math.ceil(t.left));
      $("rest-arc").style.strokeDashoffset = this.ringLength * (1 - Math.max(0, t.left) / t.total);
    } else if (t.phase && $("clock")) {
      $("clock").textContent = fmt(Math.ceil(t.left));
      $("hold").classList.toggle("ready", t.phase === "ready");
      $("hold-state").textContent = t.phase === "ready" ? "Get in position" : t.paused ? "Paused" : "Hold";
      this.holdButtons();
    }
  },
  // A hold's two buttons follow its phase: +15s / I'm ready while you get into position, then Pause / Skip
  holdButtons() {
    const t = Workout.timer, b = $("c-pause"), done = $("c-done");
    if (!b || !t.phase || t.phase === "rest") return;
    const [left, right] = t.phase === "ready" ? ["+15s", "I'm ready"] : [t.paused ? "Resume" : "Pause", "Skip ›"];
    if (b.textContent !== left) b.textContent = left;
    if (done.textContent !== right) done.textContent = right;
  },
  pauseButton() { this.timer(); },

  // The spoken cue is highlighted (and on small screens it's the only one shown)
  showCue(i, fromVoice) {
    const items = $("cues")?.children, dots = $("dots")?.children;
    if (!items?.length) return;
    this.cueIdx = (i + items.length) % items.length;
    for (let j = 0; j < items.length; j++) { items[j].classList.toggle("on", j === this.cueIdx); dots[j].classList.toggle("on", j === this.cueIdx); }
    if (fromVoice) this.restartCues();
  },
  restartCues() { clearInterval(this.cueTimer); this.cueTimer = setInterval(() => this.showCue(this.cueIdx + 1), 9000); },
  stopCues() { clearInterval(this.cueTimer); },

  /* ---------- player: rest */
  ringLength: 2 * Math.PI * 54,
  rest(st, next) {
    this.stopCues();
    const nex = next && variant(next.key, Workout.variantOf(next.key));
    // another set of the exercise you've just done says so in its heading, so it can't look like a repeat
    const prev = Workout.steps.slice(0, Workout.cur).reverse().find((x) => x.type === "work");
    const same = next && prev && prev.key === next.key && next.set > prev.set;
    const heading = same ? (next.set === next.sets ? "Next: last set" : `Next: set ${next.set} of ${next.sets}`) : "Up next";
    Video.rest(next?.key, heading, nex?.name);
    const detail = next ? [same || next.section === "warm" ? "" : `Set ${next.set} of ${next.sets}`, next.side].filter(Boolean).join(" · ") : "";
    $("panel").innerHTML = `<div class="panel-body">
      <div class="context rest">Rest</div>
      <div class="rest-main">
        <div class="ring">
          <svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="none" stroke="var(--line)" stroke-width="8"/>
            <circle id="rest-arc" cx="60" cy="60" r="54" fill="none" stroke="var(--rest)" stroke-width="8" stroke-linecap="round" stroke-dasharray="${this.ringLength}" stroke-dashoffset="0"/></svg>
          <div class="num" id="rest-num">${st.dur}</div>
        </div>
        ${nex ? `<div class="rest-info"><div class="upnext"><div><div class="label${same ? " next-set" : ""}" id="rest-heading">${heading}</div><h3>${esc(nex.name)}</h3>${detail ? `<div class="muted">${esc(detail)}</div>` : ""}</div>${Figure.slot("badge", nex.muscles, muscleList(nex.muscles.main))}</div>
        <div class="focus"><div class="label">Focus</div><p>${esc(nex.key)}</p></div>
        <p class="rest-facts">${esc(this.exerciseFacts(next.key, Workout.variantOf(next.key)))}</p></div>` : ""}
      </div>
      </div>
      <div class="controls">
        <button class="ctl" id="c-prev" aria-label="Previous step" title="Previous step">‹</button>
        <button class="ctl" id="c-add">+15s</button>
        <button class="ctl primary rest" id="c-skip">Skip rest ›</button>
      </div>`;
    $("c-prev").onclick = () => Workout.go(-1);
    $("c-add").onclick = () => Workout.addTime(15);
    $("c-skip").onclick = () => Workout.go(1);
    Figure.paint($("panel"));
  },

  finished(mins) {
    $("progress").style.width = "100%";
    $("stage").hidden = true; $("finished").hidden = false;
    // what the session worked: its main exercises (a warm-up or stretch-only session: all of it)
    const work = Workout.steps.filter((st) => st.type === "work"), main = work.filter((st) => st.section === "main");
    const worked = Figure.session((main.length ? main : work).filter((st, i, all) => all.findIndex((x) => x.key === st.key) === i));
    $("finished").innerHTML = `<h1 class="title">Workout complete</h1>
      <p class="muted">${esc(Workout.label)} · ${mins} min</p>
      ${Figure.slot("full", worked, muscleList(worked.main))}
      ${this.muscleGroups(worked)}
      ${main.some((st) => !["stretch", "mobility"].includes(EX[st.key].type)) && !Workout.preview ? '<p class="muted next-time">Every set at the top of its range? Make it a little harder next time.</p>' : ""}
      <button class="big-btn" id="done-close">Back to the plan</button>
      ${Plans.current?.example && !Workout.preview ? '<button class="link" id="done-create">Create your own plan</button>' : ""}`;
    $("done-close").onclick = () => { Workout.day = null; Workout.exit(); };
    if ($("done-create")) $("done-create").onclick = () => { Workout.day = null; Workout.exit(); this.create(false); };
    Figure.paint($("finished"));
  },

  // ✕ closes a preview (or a finished workout) at once; mid-workout it asks first, with the clock paused
  exitButton() {
    if (Workout.preview || !$("finished").hidden) return Workout.exit();
    const t = Workout.timer, wasPaused = t.paused;
    if (t.phase) { t.paused = true; this.pauseButton(); }
    const close = (leave) => {
      $("exit-sheet").hidden = true;
      if (leave) return Workout.exit();
      if (t.phase) { t.paused = wasPaused; this.pauseButton(); }
    };
    $("exit-keep").onclick = () => close(false);
    $("exit-leave").onclick = () => close(true);
    $("exit-sheet").onclick = (e) => { if (e.target === $("exit-sheet")) close(false); };
    $("exit-sheet").hidden = false;
  },
};

/* ============================================================ Diagnostics panel & phone check */
const Diagnostics = {
  render() { $("diag-text").textContent = Diag.lines.slice(-250).join("\n"); },
  async copy() {
    try { await navigator.clipboard.writeText(Diag.lines.join("\n")); $("diag-status").textContent = "Copied ✓"; }
    catch {
      const r = document.createRange(); r.selectNodeContents($("diag-text"));
      getSelection().removeAllRanges(); getSelection().addRange(r);
      $("diag-status").textContent = "Selected; use Copy from the menu";
    }
  },
  // ~30 s of real playback on the device: voice clips, a beep, and a demo's autoplay/sound rules
  async phoneCheck() {
    Voice.unlock();                              // must happen inside this tap
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    const btn = $("diag-check"); btn.disabled = true; btn.textContent = "Checking…";
    let problems = 0;
    const note = (ok, msg) => { if (!ok) problems++; log("check:", ok ? "PASS" : "FAIL", msg); this.render(); };
    log("=== phone check", navigator.userAgent.match(/OS [\d_]+/)?.[0] || "", "standalone:", !!navigator.standalone, "sound:", Sound.mode);

    const texts = [SAY.name("rdl"), SAY.key("rdl"), SAY.go()], events = [];
    const onPlay = () => events.push("start"), onEnd = () => events.push("end");
    Voice.el.addEventListener("playing", onPlay); Voice.el.addEventListener("ended", onEnd);
    const mode = Sound.mode; Sound.mode = "coach";
    Voice.sayNow(texts);
    const deadline = performance.now() + texts.reduce((t, x) => t + (Voice.manifest[clipId(x)] || 2) * 1000 + 300, 3000);
    while (performance.now() < deadline && !Voice.idle()) await wait(200);
    Sound.mode = mode;
    Voice.el.removeEventListener("playing", onPlay); Voice.el.removeEventListener("ended", onEnd);
    note(Object.keys(Voice.manifest).length > 0, `voice recordings available (${Object.keys(Voice.manifest).length})`);
    note(events.filter((e) => e === "end").length === 3, `coach voice finished ${events.filter((e) => e === "end").length}/3 clips`);
    note(!events.some((e, i) => e === "start" && events[i - 1] === "start"), "voice clips never overlapped");

    Beep.play(880, 0.2);
    note(Beep.ctx?.state === "running", `beep audio ${Beep.ctx ? Beep.ctx.state : "unavailable"}`);

    if (!window.YT?.Player) note(false, "YouTube player didn't load");
    else {
      $("diag-video").hidden = false;
      const box = document.createElement("div"); $("diag-video").replaceChildren(box);
      let state = -9;
      const p = new YT.Player(box, { width: 200, height: 112, videoId: EX.armcircles.videos[0].id,
        playerVars: { autoplay: 1, mute: 1, playsinline: 1 },
        events: { onReady: (e) => e.target.playVideo(), onStateChange: (e) => { state = e.data; }, onError: (e) => note(false, `demo video error ${e.data}`) } });
      const until = performance.now() + 10000;
      while (state !== 1 && performance.now() < until) await wait(250);
      note(state === 1, `demo video autoplays muted (${state === 1 ? "yes" : `no, state ${state}; Low Power Mode blocks this`})`);
      if (state === 1) {
        p.unMute(); p.setVolume(100); await wait(2000);
        const ok = p.getPlayerState() === 1 && !p.isMuted();
        note(ok, `demo sound can turn on without tapping the video (${ok ? "yes" : "no, needs a tap on the video"})`);
      }
      p.destroy(); $("diag-video").hidden = true;
    }
    log("=== phone check done:", problems, "problems");
    this.render();
    btn.disabled = false; btn.textContent = "Run phone check";
  },
};

// ?debug: a one-line status bar for device testing (sound mode, video state, last line spoken)
function debugBar() {
  const bar = document.createElement("div");
  bar.setAttribute("role", "status");
  bar.style.cssText = "position:fixed;left:0;right:0;bottom:0;z-index:9998;background:#300;color:#fff;font:11px monospace;padding:2px 6px;pointer-events:none";
  document.body.appendChild(bar);
  setInterval(() => {
    const said = [...Diag.lines].reverse().find((l) => l.includes("said:")) || "";
    const v = Video.ready ? `muted=${Video.yt.isMuted()} state=${Video.yt.getPlayerState()}` : "no player";
    bar.textContent = `DBG sound=${Sound.mode} ${v} hint=${!$("video-hint").hidden} unlocked=${Voice.unlocked} last=${said.slice(9, 60)}`;
  }, 500);
}

/* ============================================================ boot */
$("day-back").onclick = () => { Workout.day = null; UI.show(UI.dayFrom); };
$("plans-create").onclick = () => UI.create(false);
$("plans-goals").onclick = (e) => { const b = e.target.closest("button[data-goal]"); if (b) { UI.goal = b.dataset.goal || null; UI.plans(); } };
$("plans-list").onclick = (e) => { const b = e.target.closest(".plan-tile[data-id]"); if (b) UI.planView(b.dataset.id); };
$("tabbar").onclick = (e) => { const b = e.target.closest("button[data-tab]"); if (b) UI.tab(b.dataset.tab); };
$("ex-search").oninput = (e) => { UI.exFilter.q = e.target.value; UI.exerciseList(); };
const chipFilter = (id, field) => ($(id).onclick = (e) => {
  const b = e.target.closest("button"); if (!b) return;
  const k = b.dataset[field]; UI.exFilter[field] = UI.exFilter[field] === k ? null : k;
  for (const c of $(id).children) c.setAttribute("aria-pressed", c === b && UI.exFilter[field] === k);
  UI.exerciseList();
});
chipFilter("ex-gear", "gear"); chipFilter("ex-area", "area");
$("ex-results").onclick = (e) => { const b = e.target.closest("[data-ex]"); if (b) UI.preview(b.dataset.ex); };
$("exit-btn").onclick = () => UI.exitButton();
$("rest-cover").onclick = () => { $("rest-cover").hidden = true; };   // watch the next demo (still muted) during the rest
$("vid-prev").onclick = () => Video.choose(Video.idx - 1);
$("vid-next").onclick = () => Video.choose(Video.idx + 1);
$("vid-restart").onclick = () => Video.restart();
$("voice-btn").onclick = () => Sound.set(Sound.mode === "coach" ? "off" : "coach");
$("sound-btn").onclick = () => Sound.set(Sound.mode === "video" ? "coach" : "video");
$("diag-open").onclick = () => { $("diag").hidden = !$("diag").hidden; Diagnostics.render(); };
$("diag-clear").onclick = () => { Diag.clear(); Diagnostics.render(); };
$("diag-copy").onclick = () => Diagnostics.copy();
$("diag-check").onclick = () => Diagnostics.phoneCheck();

log("--- page loaded", navigator.userAgent.replace(/^Mozilla\/5.0 /, ""), "standalone:", !!navigator.standalone);
Voice.load();
Video.load();
Plans.boot();
Analytics.event("open", { from: HomeScreen.standalone() ? "home screen" : "browser", plan: Plans.current ? Analytics.plan(Plans.current) : "none" });
Figure.load();
if (QUERY.has("debug")) debugBar();
if (TEST_MODE) document.body.appendChild(Object.assign(document.createElement("script"), { src: "tests/selftest.js" }));
if (REVIEW_MODE) document.body.appendChild(Object.assign(document.createElement("script"), { src: "tests/review.js" }));
