/* Workout player — app
 *
 * Parts (each owns its own state):
 *   Diag       rolling diagnostics log (Home → Diagnostics)
 *   Beep       countdown beeps
 *   Link       the sound link to a TV, kept open between the coach's lines
 *   Voice      the coach: pre-recorded clips (audio/*.m4a), played in order on a schedule
 *   Film       our own films of an exercise: the lesson before it, the loop beside it
 *   Video      which demo is on, and the YouTube player
 *   Sound      which one talks — the coach, the demo video, or neither
 *   Narration  what the coach says on each step, and when
 *   Workout    the session: steps, timer, moving between steps
 *   Figure     the muscle map: badges and front/back figures, male or female
 *   Back       the phone's own back button: a step back in the app, never out of a workout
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

/* ============================================================ Beep, and the sound link kept open
   No Web Audio anywhere: while a page has an AudioContext, even a silent one, iPhones run all its sound on
   the smallest buffer there is (128 samples, under 3 ms), so a busy phone mirroring to a TV can drop bits of the
   coach's voice. Beeps are small recordings made here and played like the coach's clips.
   docs/decisions.md, Coach pacing (Stutter). */
// A sound as an audio address: sample(t) from -1 to 1, 16-bit mono
function wavUrl(sec, sample, rate = 24000) {
  const n = Math.round(sec * rate), b = new DataView(new ArrayBuffer(44 + n * 2));
  const text = (at, x) => [...x].forEach((c, i) => b.setUint8(at + i, c.charCodeAt(0)));
  text(0, "RIFF"); b.setUint32(4, 36 + n * 2, true); text(8, "WAVEfmt "); b.setUint32(16, 16, true);
  b.setUint16(20, 1, true); b.setUint16(22, 1, true); b.setUint32(24, rate, true); b.setUint32(28, rate * 2, true);
  b.setUint16(32, 2, true); b.setUint16(34, 16, true); text(36, "data"); b.setUint32(40, n * 2, true);
  for (let i = 0; i < n; i++) b.setInt16(44 + i * 2, Math.round(sample(i / rate) * 32767), true);
  const bytes = new Uint8Array(b.buffer);
  let out = "";
  for (let i = 0; i < bytes.length; i += 8192) out += String.fromCharCode(...bytes.subarray(i, i + 8192));
  return "data:audio/wav;base64," + btoa(out);
}
const Beep = {
  el: new Audio(),
  made: {},                                       // each beep's sound, made the first time it's played
  wake() {
    // Let sound play even with the iPhone's silent switch on (Safari 16.4+)
    try { if (navigator.audioSession) navigator.audioSession.type = "playback"; } catch {}
    if (this.el.paused) this.play(0, 0.05, 0);    // inside a tap: afterwards beeps can play on their own
  },
  play(freq = 880, dur = 0.14, vol = 0.18) {
    // soft attack and release: no clicks
    this.el.src = this.made[`${freq} ${dur} ${vol}`] ||= wavUrl(dur, (t) =>
      vol * Math.min(1, t / 0.012) * Math.min(1, Math.exp(-(t - 0.012) * 7.5 / dur)) * Math.min(1, (dur - t) / 0.01) * Math.sin(2 * Math.PI * freq * t));
    const p = this.el.play();
    p?.catch?.((e) => { if (e.name !== "AbortError") log("beep blocked:", e.name); });
    return p;
  },
  tick: () => Beep.play(660), go: () => Beep.play(1320, 0.25), done: () => Beep.play(1320, 0.1),
};
// A TV (or AirPlay, or a Bluetooth speaker) lets go of the sound between the coach's lines and can swallow the start of the
// next one while it wakes. During a session a hiss far too quiet to hear (about -80 dB) plays on, so it never lets go.
// It stops with the session and whenever the app is hidden, so it never keeps a workout running in the background.
const Link = {
  el: new Audio(), on: false,
  open() {
    this.on = true;
    if (!this.el.src) { this.el.loop = true; this.el.src = wavUrl(10, () => (Math.random() - 0.5) * 0.0003, 8000); }
    this.keep();
  },
  // Paused by the device: on again, with the coach's next line
  keep() { if (this.on && !document.hidden && this.el.paused) this.el.play()?.catch?.((e) => { if (e.name !== "AbortError") log("sound link not open:", e.name); }); },
  rest() { this.el.pause(); },
  close() { this.on = false; this.rest(); },
};

/* ============================================================ Voice (the coach)
   Every phrase is pre-recorded (audio/<clipId>.m4a, see tools/make_audio.py) and played
   through one <audio> element; iPhones allow that once it has been started by a tap.
   A plan is a list of lines, each { texts, cue?, at? (s after step start) | when? (fn),
   gap? (s after the previous line), late? (s it may run late before being dropped) }.
   A sentence is never cut by the workout moving on: a new step drops what's queued, but the line
   being spoken carries on to the end of its sentence ("Remember," runs on into the Focus it
   introduces) and the new step's first line waits for it. Leaving, switching the coach off and
   switching demo variant stop it at once (reset).
   Nor by the network: a clip is fetched into memory a step before it's needed (prefetch) and played
   from there, so saying a line never waits on a download (a phone mirroring to a TV shares its Wi-Fi
   with the mirroring). A clip not in memory yet plays from its address, and whenever it starts it gets
   its whole length (playClip). docs/decisions.md, Coach pacing. */
const START_WAIT = 8;                             // seconds a clip may take to start before the coach moves on
const SILENCE = "data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=";
const Voice = {
  el: new Audio(),
  manifest: {},                                   // clipId → seconds
  unlocked: false,
  held: new Map(),                                // clipId → the clip in memory (a blob: address), null while it's fetched
  memory: true,                                   // false once this browser has refused a clip played from memory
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
  // Fetch these lines' clips into memory, so each starts at once (Workout.render does it a step ahead)
  prefetch(lines) {
    if (TEST_MODE) return;
    for (const line of lines) for (const text of line.texts) {
      const id = clipId(text);
      if (this.held.has(id) || !this.manifest[id]) continue;
      this.held.set(id, null);
      fetch(this.url(text)).then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(new Error(r.status))))
        .then((data) => this.held.set(id, URL.createObjectURL(new Blob([data], { type: "audio/mp4" }))),
          () => this.held.delete(id));              // not fetched: asked for again the next time it's wanted
    }
  },
  // A new session: let go of the last one's clips
  forget() { for (const u of this.held.values()) if (u) URL.revokeObjectURL(u); this.held.clear(); },

  // Silence now: leaving the workout, the coach switched off, a different demo variant
  reset() {
    Film.endTail();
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
    this.tick();                                  // a line due now starts now, not at the next tick
  },
  // Seconds until the sentence being spoken ends (0 when quiet): a new step's timing makes room for it.
  // whole: until the line ends, unless it's finishing (it then stops at the end of its sentence)
  busyFor(whole = false) {
    if (!this.playing) return Film.busyFor();
    const line = this.line, left = (t) => this.manifest[clipId(t)] || 2, rest = whole && !this.finishing;
    let sec = Math.max(0, (this.el.duration || left(line.texts[line.at - 1])) - (this.el.currentTime || 0));
    for (let i = line.at; i < line.texts.length && (rest || !/[.!?]$/.test(line.texts[i - 1].trim())); i++) sec += 0.25 + left(line.texts[i]);
    return sec;
  },
  // Seconds of talking still owed that isn't tied to the clock: the line being spoken, then every queued
  // line without a moment of its own. Up next's count waits for it (Workout.tick).
  owed(which = () => true) { return this.busyFor(true) + Narration.secs(this.queue.filter((l) => !l.when && which(l))); },
  // More to say, after what's queued
  add(lines) { this.queue.push(...lines); this.prefetch(lines); },
  sayNow(texts) { this.plan([{ texts, gap: 0 }]); this.tick(); },
  idle() { return !this.playing && !this.queue.length; },
  // the coach is heard right now, from its clips or in one of our films
  talking() { return this.playing || Film.speaking(); },
  // It has finished a line: a demo with its own voice that waited for it (Video mode) speaks now, and the next line
  // starts on time even when nothing else is ticking (the finish screen)
  fellSilent() {
    this.lastEnd = Date.now();
    if (Sound.videoSounds() && Video.active) { Video.applySound(); Video.watchSound(); }
    if (this.queue.length) setTimeout(() => this.tick(), ((this.queue[0].gap ?? 0.6) * 1000) + 10);
  },

  // Called every tick: start the next line when it's due
  tick() {
    if (!Sound.coachSpeaks() || !this.queue.length || Film.hasFloor() || (Film.still && Film.teaching())) return;
    const line = this.queue[0], now = Date.now();
    const due = line.when ? line.when() : (now - this.stepT0) / 1000 >= (line.at || 0);
    if (line.after && Film.teaching()) return;      // said once the lesson is over
    if (due && !line.dueAt) line.dueAt = now;
    if (!due || this.playing || now - this.lastEnd < (line.gap ?? 0.6) * 1000) return;
    if (line.show && !Video.shows(...line.show) && now - line.dueAt < 15000) return;   // the picture is about to show it
    this.queue.shift();
    // Time-critical lines ("Go", "Ten seconds left") are dropped rather than said late
    if (line.late != null && (now - line.dueAt) / 1000 > line.late) return;
    this.speak(line);
  },
  speak(line) {
    const gen = this.gen;
    this.playing = true; this.line = line; line.at = 0;
    if (line.show) UI.showPart(...line.show, true);
    if (line.amount && Workout.step()?.type === "work") Video.toReps(Narration.secs([line]) + 0.6);
    const next = () => {
      if (gen !== this.gen) return;
      const i = line.at, sentenceEnded = i > 0 && /[.!?]$/.test(line.texts[i - 1].trim());
      if (i >= line.texts.length || (this.finishing && sentenceEnded)) {
        this.playing = this.finishing = false;
        return this.fellSilent();
      }
      line.at++;
      if (line.amount && line.texts[i] === SAY.target(line.amount)) Workout.told = line.amount;
      this.playClip(line.texts[i], () => setTimeout(next, line.at < line.texts.length ? 250 : 0), gen);
    };
    next();
  },
  // One clip, from memory when it's there. It must never stall the coach, and a slow start must never shorten
  // it: it has START_WAIT to start, and from the moment it starts its whole length and a little more. Counted
  // from when it was asked for, a clip that arrived late was cut short by the next one.
  playClip(text, done, gen) {
    const id = clipId(text), dur = this.manifest[id], el = this.el;
    Link.keep();
    let finished = false;
    // why: it never started or never ended; it's stopped, so it can't sound later over another line
    const finish = (why) => {
      if (finished || gen !== this.gen) return;
      finished = true; clearTimeout(this.safety);
      if (why) { log(why, text.slice(0, 30)); try { el.pause(); } catch {} }
      done();
    };
    if (!dur) { log("no recording, device voice:", text); return this.deviceSpeak(text, finish); }
    const giveUp = (sec, why) => { clearTimeout(this.safety); this.safety = setTimeout(() => finish(why), sec * 1000); };
    // How far the clip falls behind the clock once it's under way (a slow start isn't a stutter): a hesitation heard
    // on the TV but not logged here came from the casting
    let least = Infinity, behind = 0;
    el.ontimeupdate = () => {
      if (finished || gen !== this.gen || !el.currentTime) return;
      const lag = Date.now() / 1000 - el.currentTime;
      least = Math.min(least, lag); behind = Math.max(behind, lag - least);
    };
    el.onended = () => {
      if (behind > 0.3) log(`voice hesitated ${behind.toFixed(1)} s in:`, text.slice(0, 30));
      finish();
    };
    el.onplaying = () => giveUp(dur - el.currentTime + 4, "clip never ended:");
    // Paused by the device (another sound, an interruption): it carries on from where it stopped rather than
    // lose the rest of its sentence, twice at most (a device that keeps pausing it isn't fought). Only its time
    // running out (giveUp) ends it.
    let resumes = 0;
    el.onpause = () => {
      if (finished || gen !== this.gen || el.ended) return;
      log("voice paused by the device at", el.currentTime.toFixed(1), "of", dur, "s:", text.slice(0, 30));
      if (!document.hidden && resumes++ < 2) setTimeout(() => {
        if (!finished && gen === this.gen && el.paused && !el.ended) el.play()?.catch?.((e) => log("voice resume failed:", e.name));
      }, 250);
    };
    const start = (src) => {
      const asked = Date.now();
      el.src = src;
      const p = el.play();
      giveUp(START_WAIT, "clip never started:");
      if (p && p.then) p.then(() => {
        const late = (Date.now() - asked) / 1000;
        this.unlocked = true; log("said:", text.slice(0, 50), ...(late > 1 ? [`(started ${late.toFixed(1)} s late)`] : []));
      }, (e) => {
        if (finished || gen !== this.gen) return;
        log("clip blocked:", e.name, text.slice(0, 30));
        if (e.name === "NotAllowedError") { this.unlocked = false; finish(); }
        else if (e.name === "AbortError") finish();
        else if (src !== this.url(text)) { this.memory = false; log("clips in memory don't play here: playing them from the site"); start(this.url(text)); }
        else this.deviceSpeak(text, finish);        // this file can't play here: use the device voice
      });
    };
    start((this.memory && this.held.get(id)) || this.url(text));
  },
  deviceSpeak(text, done) {
    clearTimeout(this.safety);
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

/* ============================================================ Film: our own lessons
   An exercise with `film` in the library has two films of its own in films/<key>/: lesson.mp4, with the coach's own
   clips as its sound and the picture following them, and loop.mp4, silent, to train beside. lesson.json says when each
   line is said. They are the first demo of that exercise; YouTube's stay behind ‹ ›.
   A hold has a third, getin.mp4, silent: getting into position, ending as the loop (the hold itself) begins.
     Up next, a preview   the lesson, once, then the loop. It opens with the whole move while the coach says the name
                          (the film runs muted under it, and speaks from what the exercise works). This plan's amount,
                          which only the app knows, the coach says when the lesson is over, just before you start.
     the exercise         the loop. The coach says only what the lesson didn't get to (Film.said).
     a hold               the picture keeps to the workout's clock (keepTime): before every hold (the end of Up next, a
                          change of sides, a rest) it gets into position, to be there with "Go.", and the loop runs for
                          as long as the hold does. On the second side both are mirrored; the words aren't.
   The film's sound IS the coach: Sound.coachSpeaks() switches it, only one of Film and Voice ever has the floor, and
   moving on lets its sentence finish. Both films are in memory before they're needed, so nothing waits on a download.
   One that can't be had, or won't play, gives way to the YouTube demo, and the coach carries on from the same line.
   docs/decisions.md, Our own lessons. */
const Film = {
  WAIT: 8,                                        // seconds a lesson may take to arrive before the YouTube demo takes over
  STUCK: 5,                                       // seconds it may stand still
  OPENING: ["next", "name"],                      // the clips the app's coach says itself
  // two for lessons, so one you've moved on from can finish its sentence while the next one starts
  lessons: [$("film-lesson"), $("film-lesson-2")], getin: $("film-getin"), loop: $("film-loop"),
  held: new Map(),                                // key → { data, lesson, getin, loop, failed, first }: what's in memory
  key: null, film: null,                          // the one in the demo panel
  run: null,                                      // its lesson under way: { from, going, gate, open, holding, line, heardFrom, endAt }
  getting: false, looping: false,                 // or getting into a hold, or the loop
  tail: null,                                     // the last sentence of a lesson you've moved on from: { el, key, until }
  heard: {},                                      // key → the lines its lesson has said aloud this session
  still: false, hushed: false, refused: false,    // paused by you; the browser refused its sound; or playing at all
  stuck: false,                                   // the loop or the getting-in has stood still so long that a tap is asked for
  timer: null, since: 0, lastT: 0, movedAt: 0,    // since: when what's next was wanted

  get el() { return this.lessons[0]; },
  get players() { return [...this.lessons, this.getin, this.loop]; },
  // the one that should be on screen, and the film it plays
  get now() { return this.run ? this.el : this.getting ? this.getin : this.loop; },
  get playing() { return this.run ? "lesson" : this.getting ? "getin" : "loop"; },
  // the demo in view is a film
  on() { return Video.active && !!Video.current()?.film; },
  // a step that opens with the lesson
  lessonFor: (st) => st.type === "next" || !!st.preview,
  // its lesson is playing, or about to
  teaching() { return this.on() && !!this.run; },
  // the workout's clock and the picture are one: a pause of either is a pause of both
  onClock() { return this.teaching() || (this.on() && (this.getting || Workout.holding())); },

  /* ---------- in memory, a step ahead */
  get(key, name) {
    return fetch(`films/${key}/${name}?v=${BUILD}`).then((r) => (r.ok ? r : Promise.reject(new Error(`${name}: ${r.status}`))))
      .then((r) => (name.endsWith(".json") ? r.json() : r.arrayBuffer().then((data) => URL.createObjectURL(new Blob([data], { type: "video/mp4" })))));
  },
  need(key) {
    let film = this.held.get(key);
    if (film && !film.failed) return film;
    // first: the lesson's first frame as a picture, small enough to be there while the film is still on its way
    const first = Object.assign(new Image(), { alt: "", src: `films/${key}/first.jpg?v=${BUILD}` });
    this.held.set(key, film = { data: null, lesson: null, getin: null, loop: null, failed: null, first });
    const put = (field, name) => this.get(key, name).then((x) => { film[field] = x; });
    Promise.all([put("data", "lesson.json"), put("lesson", "lesson.mp4"), put("loop", "loop.mp4"), ...(EX[key].time ? [put("getin", "getin.mp4")] : [])])
      .catch((e) => { film.failed = e.message || "not loaded"; });
    return film;
  },
  // steps: this one, the next two and the last two. What's coming up is fetched, what's well past is let go
  ahead(steps, cur) {
    for (const st of steps.slice(cur, cur + 3)) if (EX[st.key].film) this.need(st.key);
    const near = steps.slice(Math.max(0, cur - 2), cur + 3).map((st) => st.key);
    for (const [key, film] of this.held) if (!near.includes(key) && key !== this.key && key !== this.tail?.key) {
      for (const url of [film.lesson, film.getin, film.loop]) if (url) URL.revokeObjectURL(url);
      this.held.delete(key);
    }
  },
  // Must run inside a tap, like Voice.unlock: afterwards a film can start by itself, with sound
  unlock(steps) {
    if (!steps.some((st) => EX[st.key].film)) return;
    for (const el of this.players) if (!el.getAttribute("src")) { el.src = SILENCE; el.play()?.catch?.(() => {}); }
  },

  /* ---------- what's on */
  show(key) {
    this.leave();
    this.key = key; this.film = this.need(key); this.since = Date.now();
    $("film").querySelector("img").replaceWith(this.film.first);
    $("film").hidden = false;
  },
  // Play the lesson: from the first thing after its opening, or (Again) from the movement. Until its first line is
  // due it runs muted, and it waits there for the coach to finish.
  teach(from = null) {
    this.letFinish();
    this.getin.pause();
    Object.assign(this, { run: { from }, getting: false, looping: false, still: false, since: Date.now(), movedAt: Date.now() });
    Narration.afterLesson();
    UI.stopCues();                                // the panel waits at its line for the film to reach it
    this.paint();
    this.tick();
  },
  // from: null, what follows the coach's opening; "name", the film says that too; "move", Again
  first(from) { return this.film.data.lines.find((l) => (from ? l.clip.startsWith(from) : !this.OPENING.includes(l.clip))); },
  // seconds of picture before that line: the whole move is shown from its start, whoever talks over it
  lead(from = null) { return from === "move" ? 0.4 : this.film?.data ? this.first(from).at : 3; },
  begin() {
    const r = this.run, el = this.el;
    r.gate = r.heardFrom = this.first(r.from).at; r.going = true; this.hushed = false; this.movedAt = Date.now();
    const at = Math.max(0, r.gate - this.lead(r.from));
    log("film: lesson", this.key, "from", at.toFixed(1), "s,", ((Date.now() - this.since) / 1000).toFixed(1), "s after it was wanted");
    Video.hint(null); Link.keep();
    this.source(el, this.film.lesson); el.muted = true;
    this.seek(el, at); this.play(el);
    for (const name of ["getin", "loop"]) if (this.film[name]) this.source(this[name], this.film[name]);
  },
  // seconds of its opening the coach has still to say
  opening() { return Sound.coachSpeaks() ? Voice.owed((l) => l.opening) : 0; },
  source(el, url) { if (el.dataset.film !== url) { el.dataset.film = url; el.src = url; } },
  seek(el, t) {
    const film = el.dataset.film, go = () => { if (el.dataset.film === film) el.currentTime = t; };
    if (el.readyState) go(); else el.addEventListener("loadedmetadata", go, { once: true });
  },
  // A browser may refuse sound, or playing at all, until the picture itself is tapped
  play(el) {
    this.refused = false;
    el.play()?.catch?.((e) => {
      if (e.name !== "NotAllowedError") return;   // a load or a pause came in between; one that can't play has its error event
      log("film held back by the browser", el.muted ? "" : "(its sound)");
      if (el.muted) { this.refused = true; return Video.hint("Tap the picture to play it"); }
      this.hushed = true; el.muted = true; Video.hint("Tap the picture to hear the coach"); this.play(el);
    });
  },
  startLoop() {
    this.getting = false; this.looping = true;
    if (Workout.step()?.type === "work" && UI.sec === "setup") UI.showPart("move", 0, true);   // you're in
    this.silent(this.loop, 0);
  },
  // Getting in or the loop, from second t, on the side you're on
  silent(el, t) {
    this.source(el, this.film[this.playing]);
    el.classList.toggle("mirror", !!Workout.part()?.second);
    this.stuck = false; this.movedAt = Date.now(); el.muted = true;
    this.seek(el, t); this.play(el);
  },
  // Before a hold the picture gets into position, wherever the clock says it should be: at its end with "Go.". Until
  // that's due, and through the hold, the loop; on a change of sides it turns round only with the getting-in. With +15s
  // it goes back; with I'm ready the loop starts at once, unless the getting-in is as good as over
  keepTime() {
    if (this.still) return;
    const left = Workout.toHold(), length = this.film.data?.getin, at = length - left;
    if (left > 1 && at >= 0 && this.film.getin) {
      if (this.getting && Math.abs(this.getin.currentTime - at) < 1) return;
      this.getting = true; this.looping = false;
      this.silent(this.getin, at);
    } else if (this.getting ? left > 1 || length - this.getin.currentTime > 1.5 : !(left > 1 && at < 0 && this.film.getin) && this.loop.classList.contains("mirror") !== !!Workout.part()?.second) this.startLoop();
  },
  // A hold's next part has begun
  part() {
    if (!this.on() || this.run) return;
    if (this.still) this.resume();
    this.tick();
  },
  // the exercise begins: a lesson still talking finishes its sentence first, then the loop
  finish() {
    this.paint();                                 // Watch again was Up next's
    if (!this.run) { if (this.still) this.resume(); return this.tick(); }
    const s = this.speaking() && this.sentence(this.el);
    if (!s) return this.over();
    this.run.endAt = s.until; this.note(s.texts);
  },
  over() {
    clearTimeout(this.timer); this.el.pause();
    Object.assign(this, { run: null, still: false, since: Date.now() });
    if (Workout.step()?.type === "next") UI.showPart("setup", 0, true); else UI.restartCues();   // you're about to set up
    this.paint();
    Voice.fellSilent();
    this.tick();
  },
  // The lesson stops, but a sentence is said to its end, out of sight, while the other player takes over
  letFinish() {
    clearTimeout(this.timer);
    const el = this.el, s = this.speaking() && !this.tail && this.sentence(el);
    if (s) {
      this.note(s.texts);
      this.tail = { el, key: this.key, until: s.until };
      this.tailTimer = setTimeout(() => { this.endTail(); Voice.fellSilent(); }, (s.until - el.currentTime) * 1000 + 30);
      this.lessons.reverse();
    } else el.pause();
  },
  // On to another demo or exercise: out of sight at once
  leave() {
    this.letFinish();
    this.getin.pause(); this.loop.pause();
    Object.assign(this, { run: null, key: null, film: null, getting: false, looping: false, still: false, refused: false });
    for (const v of this.players) v.classList.remove("now");
    this.paint();
    $("film").hidden = true;
  },
  endTail() { clearTimeout(this.tailTimer); this.tail?.el.pause(); this.tail = null; },
  // Silence now: leaving the workout, or a film that won't play
  stop() { this.endTail(); this.run = null; this.leave(); },
  // The YouTube demo takes over, and the coach says what the lesson hadn't
  fail(why) {
    log("film failed:", this.key, why);
    const was = Video.current();
    Video.hint(null);
    this.stop();
    Video.show(Video.list.findIndex((v) => !v.film), was);
    Workout.filmChanged();
  },

  /* ---------- who's talking */
  sounds() { return !!this.run?.open && Sound.coachSpeaks() && !this.hushed; },
  // The sentence being said at this moment of a lesson: { at, until, texts } ("Remember," runs on into the Focus)
  sentence(el, film = this.film) {
    const lines = film.data.lines, t = el.currentTime, ends = (l) => /[.!?]$/.test(l.text.trim());
    let from = lines.findLastIndex((l) => l.at - 0.15 <= t);
    if (from < 0) return null;
    while (from && !ends(lines[from - 1])) from--;
    let to = from; while (to < lines.length - 1 && !ends(lines[to])) to++;
    return t < lines[to].until ? { at: lines[from].at, until: lines[to].until, texts: lines.slice(from, to + 1).map((l) => l.text) } : null;
  },
  speaking() { return !!this.tail || (this.sounds() && !this.el.paused && !!this.sentence(this.el)); },
  // the lesson has the floor: the coach's own clips wait for it
  hasFloor() { return !!this.tail || !!this.run?.open; },
  busyFor() {
    if (this.tail) return Math.max(0, this.tail.until - this.tail.el.currentTime);
    return this.speaking() ? this.sentence(this.el).until - this.el.currentTime : 0;
  },
  // How long the lesson has to teach for, from its first line; how much of that is still to come (Up next's count waits
  // for it whatever the sound is on: with the sound off its words teach)
  length() { const d = this.film?.data; return d ? d.lines.at(-1).until - this.first(null).at : 60; },   // about a minute, until its file says
  owed() {
    if (!this.teaching()) return 0;
    const r = this.run, coach = this.opening();
    if (!r.going) return Math.max(coach, this.lead(r.from)) + this.length();
    const end = this.film.data.lines.at(-1).until, t = this.el.currentTime;
    return r.open ? Math.max(0, end - t) : Math.max(coach, r.gate - t) + end - r.gate;
  },
  note(texts) { if (this.sounds()) for (const t of texts) (this.heard[this.key] ||= new Set()).add(t); },
  said: (key, line) => !!Film.heard[key]?.has(line.texts.at(-1)),
  // what's played silently hasn't been said
  applySound() {
    if (this.run?.open && this.el.muted && this.sounds()) this.run.heardFrom = this.el.currentTime;
    this.el.muted = !this.sounds();
  },

  /* ---------- keeping time */
  // Every tick while a film is the demo
  tick() {
    if (!this.on()) return;
    const f = this.film, r = this.run, now = Date.now(), showing = r ? r.going : this.looping || this.getting;
    if (this.still && !showing) return;            // paused before its film came: it waits for you
    if (r && !r.going) {
      if (f.data && f.lesson) { this.begin(); return this.follow(); }
      if (f.failed) return this.fail(f.failed);
      if (now - this.since > this.WAIT * 1000 && !(Sound.coachSpeaks() && this.coachBusy())) return this.fail("slow to arrive");
      if (now - this.since > 1500) Video.hint("Loading the lesson…");
      return;
    }
    if (!r && Workout.step().dose.time) {
      if (f.failed) return this.fail(f.failed);
      if (f.loop) this.keepTime();
    }
    if (!r && !this.looping && !this.getting) return f.loop ? this.startLoop() : f.failed || now - this.since > this.WAIT * 1000 ? this.fail(f.failed || "slow to arrive") : undefined;
    this.watch(this.now);
    if (this.run === r) this.follow();
  },
  // Paused by the device (or by a browser that won't let it speak), or standing still: it's asked to play again, and in the end the YouTube demo takes over
  watch(el) {
    const now = Date.now();
    if (this.still || this.refused || this.run?.holding || document.hidden || el.currentTime !== this.lastT) {
      this.lastT = el.currentTime; this.movedAt = now;
      if (this.stuck) { this.stuck = false; Video.hint(null); }   // it moves again
      return;
    }
    if (now - this.movedAt > this.STUCK * 1000) {
      if (this.run) return this.fail("stood still");
      this.stuck = true; return Video.hint("Tap the picture to play it");
    }
    if (el.paused && now - this.movedAt > 700) this.play(el);
  },
  coachBusy() { return Voice.playing || !!this.tail || Voice.queue.some((l) => l.opening); },
  // Where the film is: who may speak, the line on the panel, the words on the picture. Runs at every tick and at the
  // exact moment something is due
  follow() {
    clearTimeout(this.timer);
    const r = this.run, el = this.now, d = this.film.data, t = el.currentTime;
    if (this.still || (r && !r.going)) return;
    if (r && !r.open && t >= r.gate - 0.1) {
      if (Sound.coachSpeaks() && this.coachBusy()) { if (!r.holding) { r.holding = true; el.pause(); } return; }
      r.open = true;
      Voice.queue = Voice.queue.filter((l) => !l.opening);     // unsaid with the sound off: not to be said later
      if (t > r.gate - 0.02) this.seek(el, r.gate - 0.05);
      this.applySound();
      if (r.holding) { r.holding = false; this.play(el); }
    }
    if (r?.open) {
      this.note(d.lines.filter((l) => l.at >= r.heardFrom - 0.2 && l.until <= t + 0.05).map((l) => l.text));
      const line = d.lines.findLastIndex((l) => l.at <= t + 0.05);
      if (line !== r.line) {
        r.line = line;
        this.panel(d.lines[line]?.clip);
      }
      if (r.endAt && t >= r.endAt) return this.over();
    }
    // none until that film is the one you see: changing sides, the new words would stand over the old picture
    const list = (el.classList.contains("now") && d[{ lesson: "words", getin: "getinWords", loop: "loopWords" }[this.playing]]) || [];
    const word = list.find((w) => w.at <= t + 0.02 && t < w.until) || null;
    if (word !== this.shown && !r) this.remind(word);
    this.words(word);
    if (el.paused) return;
    const due = [...(r ? [r.open ? r.endAt : r.gate - 0.08, ...d.lines.map((l) => l.at)] : []), ...list.flatMap((w) => [w.at, w.until])].filter((x) => x > t + 0.02);
    const next = Math.min(...due) - t;
    clearTimeout(this.timer);                     // play() above may have come back in here and set one
    if (next < 0.3) this.timer = setTimeout(() => this.follow(), next * 1000 + 10);   // sooner than the next tick
  },

  /* ---------- on the screen */
  // The panel shows the line the film is at (one of lesson.json's `clip` names)
  panel(clip) {
    const [, part, i] = clip?.match(/^(setup|move|rep|feel|watch|kit)(\d*)$/) || [];
    if (part) UI.showPart(part, +i);
    else if (/^(remember|key)$/.test(clip)) UI.showFocus();
    UI.stopCues();
  },
  // In the loop and while getting in too: beside "Hips back" stands the line that says it (the word's `line`), and
  // between words the panel turns its own pages again. Not over the coach, a line you've just tapped, or, in the loop,
  // Up next's set-up. While getting in, "Switch sides." has no line of its own to show, so it doesn't count
  remind(word) {
    const coach = Sound.coachSpeaks() && (Voice.queue.some((l) => l.show) || (Voice.playing && (this.looping || !!Voice.line?.show)));
    if ((this.looping && Workout.step()?.type === "next") || Date.now() - UI.pickedAt < 15000 || coach) return;
    if (word?.line) this.panel(word.line); else if (!word && this.shown?.line) UI.restartCues();
  },
  // The words over the picture (lesson.json: words, loopWords): real text, so it stays readable at any size
  words(w) {
    if (w === this.shown) return;
    this.shown = w;
    const box = $("film-words");
    box.classList.toggle("on", !!w);
    if (!w) return;                               // the old words fade out as they are
    box.classList.toggle("bad", !!w.bad);
    box.classList.toggle("mirror", this.now.classList.contains("mirror"));   // where the picture is empty
    box.firstElementChild.textContent = w.title; box.lastElementChild.textContent = w.sub || "";
  },
  // Which film shows, and the two controls on it. A film appears with its first frame (onplaying)
  paint() {
    const box = $("film"), st = Workout.step(), again = $("film-again");
    if (!this.run && !this.getting && !this.looping) this.words(null);
    box.classList.toggle("still", this.still);
    $("film-tap").setAttribute("aria-label", this.still ? "Play" : "Pause");
    again.hidden = !(st?.type === "next" || st?.preview);
    again.classList.toggle("bare", !!this.run);
    again.lastElementChild.textContent = this.run ? "" : "Watch again";
    again.setAttribute("aria-label", this.run ? "Start the lesson again" : "Watch the lesson again");
  },
  // a film's first frame is there: it takes the place of the one before
  appear(el) {
    if (!this.on() || el !== this.now || el.dataset.film !== this.film[this.playing]) return;
    for (const v of this.players) v.classList.toggle("now", v === el);
    for (const v of [this.getin, this.loop]) if (v !== el) v.pause();
    this.follow();                                // its words
  },

  /* ---------- your taps */
  // The picture: pause and play, as on any video. Up next's clock stops with the lesson
  tap() {
    const el = this.now, t = Workout.timer;
    if (this.hushed) { this.hushed = false; Video.hint(null); return this.applySound(); }
    if (this.run && !this.run.going) return;
    if (this.refused || this.stuck) { this.stuck = false; this.movedAt = Date.now(); Video.hint(null); return this.play(el); }   // held back until now
    if (this.still) this.resume(); else this.pause();
    if (t.phase) { t.paused = this.still; UI.pauseButton(); }
  },
  pause() {
    if (this.still || !this.on()) return false;
    this.still = true; clearTimeout(this.timer);
    this.now.pause();
    this.paint();
    return true;
  },
  // From the start of the sentence it stopped in
  resume() {
    this.still = false; this.paint();
    if (!this.on() || !(this.run ? this.run.going : this.looping || this.getting)) return;   // nothing shows yet: the next tick starts it
    const el = this.now, s = this.run?.open && this.sentence(el);
    if (s && el.currentTime > s.at + 0.3) this.seek(el, s.at - 0.1);
    if (!this.run?.holding) this.play(el);
    this.follow();
  },
  // Back from another app, which may have paused it
  back() { if (this.on() && !this.still && !this.run?.holding && this.now.paused) this.resume(); },
  restart() {
    if (this.still) this.tap();
    if (this.getting && Workout.holding()) return;   // it's on its way in, by the clock
    if (Workout.step().type === "work" && !Workout.preview && !this.run) return this.startLoop();
    Voice.queue = Voice.queue.filter((l) => l.opening || l.after);
    this.teach(this.run?.from || (this.opening() ? null : "name"));   // the coach has said the name: this time the film does
  },
  // Again, on the exercise: from the movement to the Focus
  again() { Voice.plan([]); this.teach("move"); },
};
for (const el of Film.players) {
  el.onplaying = () => Film.appear(el);
  el.onended = () => {
    if (el === Film.el && Film.run?.open) { Film.follow(); if (Film.run) Film.over(); }
    if (el === Film.getin && Film.getting) Film.startLoop();      // you're in it: hold
  };
  el.onerror = () => {
    if (!Film.on() || !el.dataset.film || el !== (Film.run && !Film.run.going ? Film.loop : Film.now)) return;
    log("film error", el.error?.code, el.error?.message || ""); Film.fail("can't play here");
  };
}

/* ============================================================ Video: which demo is on, and YouTube's
   An exercise's demos are its film, if it has one (Film plays it), then its YouTube videos.
   Browsers (iPhones especially) may refuse sound until the video itself is tapped. When that
   happens the demo keeps playing muted and we ask for a tap; the app never mutes on a guess. */
const Video = {
  yt: null, ready: false, active: false, looped: null,   // looped: the demo whose loop is in the log
  key: null, list: [], idx: 0, tried: new Set(), pending: null,
  blocked: false, lastMuteCall: 0, stallTimer: null, soundTimer: null,
  span: null, led: {}, seekAt: 0, seeking: false, retriedAt: 0,

  // YouTube's player is over a megabyte and calls Google's servers, so it's fetched the first time one of its demos is
  // wanted (chosen with ‹ ›, or in a film's place), never just for opening the app. docs/decisions.md, Nimble screens
  asked: false,
  load() {
    if (TEST_MODE || this.asked) return;          // the self-test supplies its own player
    this.asked = true;
    window.onYouTubeIframeAPIReady = () => this.create();
    const s = Object.assign(document.createElement("script"), { src: "https://www.youtube.com/iframe_api" });
    s.onerror = () => {                           // asked for again with the next demo
      log("YouTube didn't load"); this.asked = false; s.remove();
      if (this.pending && this.active) this.hint("YouTube didn't load. Check your connection, then tap ↺");
    };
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
        onError: (e) => { log("video error", e.data, this.current()?.id); this.onError(e.data); },
      },
    });
  },
  onState(state) {
    const S = YT.PlayerState;
    // a demo's loops aren't logged after the first: a few lines every ten seconds would push the coach's out of the log
    const id = this.current()?.id;
    if (this.looped !== id || ![S.ENDED, S.PLAYING, S.BUFFERING].includes(state)) log("video", id, ["unstarted", "ended", "playing", "paused", "buffering", "", "cued"][state + 1] ?? state, "muted:", this.yt.isMuted());
    if (!this.active || this.current()?.film) { if (state === S.PLAYING || state === S.BUFFERING) this.yt.pauseVideo(); return; }
    if (state === S.ENDED) { this.looped = id; this.restart(); }  // demos loop
    if (state === S.CUED) this.yt.playVideo();
    if (state === S.PLAYING) { clearTimeout(this.stallTimer); if (!this.blocked) this.hint(null); this.watchSound(); this.hideCaptions(); this.landed(); }
  },
  // The demo's own subtitles follow its speaker, not the coach, and cover the movement. YouTube
  // turns them on by itself (on a muted video, by the viewer's YouTube setting) despite
  // cc_load_policy 0, and says so with onApiChange: whenever they load, they're unloaded.
  hideCaptions() {
    try { if (this.yt.getOptions?.().includes("captions")) this.yt.unloadModule("captions"); } catch {}
  },

  current() { return this.list[this.idx]; },
  talks() { return !!this.current()?.voice; },

  // The YouTube demo you last chose for this exercise (remembered across sessions), and whether its film comes first:
  // it does until you choose a YouTube demo over it
  preferred(key) { const i = store.get("demos", {})[key] || 0; return i < EX[key].videos.length && !this.filmFirst(key) ? i : 0; },
  filmFirst(key) { return !!EX[key].film && !store.get("noFilm", {})[key]; },
  // Which of the exercise's `videos` is on (its variant): a film shows the exercise as the library writes it, like the first
  get vi() { return this.current()?.film ? 0 : this.idx - (this.list[0]?.film ? 1 : 0); },
  // The exercise's demo: loaded when its Up next opens, kept running through all its sets
  showExercise(key) {
    if (this.key === key) return;
    this.key = key; this.tried = new Set();
    this.list = [...(EX[key].film ? [{ film: key, label: "Lesson" }] : []), ...EX[key].videos];
    this.show(this.filmFirst(key) ? 0 : this.preferred(key) + (EX[key].film ? 1 : 0));
  },
  // ‹ › : another demo; if it's a different variant, the screen and coach switch to it
  choose(i) {
    if (this.list.length < 2) return;
    const was = this.current();
    this.show(i, was);
    const v = this.current(), keep = (name, value) => store.set(name, { ...store.get(name, {}), [this.key]: value });
    if (EX[this.key].film) keep("noFilm", !v.film);
    if (!v.film) keep("demos", this.vi);
    if (isVariant(was) || isVariant(v)) Workout.variantChanged();
    else if (was.film || v.film) Workout.filmChanged();
  },
  // was: the demo before it, when it's another of the same exercise
  show(i, was) {
    this.idx = (i + this.list.length) % this.list.length;
    this.tried.add(this.idx);
    UI.demoNav(); UI.soundButtons();
    this.play(this.current());
    // Switched to a silent demo in Video mode with nothing left to say: the coach picks up
    if (Sound.mode === "video" && !this.talks() && Voice.idle() && !was?.film) Narration.resume();
  },
  play(v) {
    if (!this.active) return;
    this.span = null; this.led = {};
    if (v.film) {
      clearTimeout(this.stallTimer); this.pending = null; this.hint(null); $("video-fallback").hidden = true;
      if (this.ready) this.yt.pauseVideo();
      return Film.show(v.film);
    }
    Film.leave();
    if (!this.ready) { this.pending = v; this.hint("Loading the video…"); return this.load(); }
    $("video-fallback").hidden = true;
    this.cue(v);
    this.applySound();
    if (!this.blocked) this.hint(null);
    this.watchStall();
  },
  cue(v) {
    this.clip = v; this.seekAt = Date.now(); this.seeking = false; this.lineAt = 0;
    this.yt.loadVideoById({ videoId: v.id, startSeconds: (this.span || this.home())[0], endSeconds: v.end || undefined });
  },
  restart() {
    const v = this.current();
    if (v?.film) return Film.restart();
    if (!this.ready) return v && this.play(v);    // YouTube hasn't come yet
    if (v) { this.seekAt = Date.now(); this.yt.seekTo((this.span || this.home())[0], true); this.yt.playVideo(); }
  },

  /* Picture and coach together (docs/decisions.md, same name). A demo with `sync` marks (library.js) says where its
     set-up and its reps are, and the moments that show each movement line. The part being talked about loops, and a
     movement line waits for the next moment that shows it. The coach waits for the picture, rather than the picture
     jumping to the coach, because YouTube covers the picture with its title and buttons for about four seconds after
     every jump. A demo without marks loops whole, and nothing waits for it.
     A hold runs on a clock, so there nothing waits: its lines have no moments, the hold itself loops, and leadIn has
     the picture come out of the getting-in as the hold starts. */
  // What loops when no line has asked for a part: the reps, or the whole trimmed demo when its own voice is on, or in
  // Up next with no coach to go with the set-up
  home() {
    const v = this.current(), s = v.sync;
    if (s && !Sound.videoSounds() && (Sound.coachSpeaks() || Workout.step()?.type === "work")) return s.reps;
    return [v.start || 0, v.end || Infinity];
  },
  // A line of the description is due: is the picture right for it? (Voice.tick asks until it is.) A set-up line: at
  // once, from its moment if it has one, which the picture then loops back to. A movement line: as one of its moments
  // comes round, or at once with a jump there when that's more than WAIT seconds off (the first line hardly waits: it
  // answers Again, or starts the exercise). Either waits rather than jump within five seconds of the last jump, except
  // from the set-up into the reps. Loading: a few seconds for it, never for one you paused.
  WAIT: 8,
  shows(part, i) {
    const s = this.current()?.sync, playing = () => this.yt.getPlayerState() === YT.PlayerState.PLAYING;
    if (!this.active || !this.ready || !s) return true;
    if (part === "setup") {
      const at = s.at?.setup?.[i], t = this.yt.getCurrentTime() || 0;
      const span = s.setup ? [at ?? (i && this.span ? this.span[0] : s.setup[0]), s.setup[1]] : s.reps;
      const jump = at != null ? Math.abs(t - at) >= 0.4 : t >= span[1] || t <= span[0] - 0.5;
      if (jump && this.yt.getPlayerState() !== YT.PlayerState.PAUSED && Date.now() - this.seekAt < 5000) return false;   // the picture has just looped (it may still be loading)
      this.span = span;
      if (at != null) this.seek(at); else this.keepIn(true);
      return true;
    }
    const moments = s.at?.[part]?.[i];
    this.span = s.reps; this.lineAt = 0;          // also from a set-up that runs on into the reps
    if (!moments || !playing()) return !moments || this.yt.getPlayerState() === YT.PlayerState.PAUSED || Date.now() - this.seekAt > 4000;
    const t = this.yt.getCurrentTime() || 0, [from, to] = s.reps;
    if (t < from - 0.5 || t > to + 0.5) { this.seek(moments[0]); return true; }   // from the set-up
    if (moments.some((m) => t >= m - 0.15 && t <= m + 0.5)) return true;
    const wait = (m) => (m > t ? m - t : to - t + m - from), next = moments.reduce((a, m) => (wait(m) < wait(a) ? m : a));
    const first = part === "move" && i === 0;
    if (wait(next) <= (first ? 1.5 : this.WAIT) || Date.now() - this.seekAt < 5000) return false;   // never two jumps in a row
    // not to one just before the reps go round, which is a jump of its own: another, or (Voice.tick's patience allowing) it comes round
    const roomy = [next, ...moments].find((m) => to - m >= 5);
    if (roomy == null && !first) return false;
    this.seek(roomy ?? next);
    return true;
  },
  // Before a hold starts by itself (at the end of Up next, a change of sides or a rest), once: the picture goes back to
  // the getting-in, timed to reach the demo's `go` second with "Go." and play on into the hold. When the part that's
  // playing ends just before that, one jump does for both. True when it has the picture where it should be.
  leadIn(t) {
    const s = this.current().sync, timer = Workout.timer, left = Workout.toHold();
    if (s?.go == null || left == null || this.led.timer === timer || Sound.videoSounds() || this.yt.getPlayerState() !== YT.PlayerState.PLAYING) return false;
    const start = (s.setup || s.reps)[0], ended = t >= (this.span || this.home())[1], to = Math.max(start, s.go - left);
    if (left > s.go - start + (ended ? 5 : 0)) return false;
    if (Math.abs(t - to) >= 1) {
      if (Date.now() - this.seekAt < 5000) return false;
      this.seek(to);
    }
    this.led = { timer, from: to }; this.span = null;
    return true;
  },
  // You've started, and the coach begins with how much, for `sec` seconds: from the set-up to the reps, once, to a
  // place from which the first movement line's moment comes round as that line is due. A jump just made: a little
  // later (keepIn), or not at all, and the line itself takes it there (shows)
  toReps(sec) {
    const v = this.current(), s = v?.sync, t = this.yt?.getCurrentTime?.();
    if (this.active && this.ready && !v.film && s && t != null && (t < s.reps[0] - 0.5 || t > s.reps[1] + 0.5)) this.lineAt = Date.now() + sec * 1000;
    this.keepIn();
  },
  // Every tick: past the end of the part that's playing (or outside it), back to its start. Trimmed demos too:
  // YouTube forgets endSeconds once it has been sent to another second.
  keepIn(now = false) {
    if (!this.ready) return;
    const t = this.yt.getCurrentTime?.(), v = this.current();
    if (t == null || !v || v.film || (!now && Date.now() - this.seekAt < 1000)) return;
    if (!Sound.coachSpeaks() || Workout.holding()) this.span = null;
    if (this.lineAt) {
      const left = (this.lineAt - Date.now()) / 1000, { reps, at } = v.sync;
      if (Date.now() - this.seekAt < 5000 && left > 0) return;
      this.lineAt = 0;
      if (left > 1.5) { this.span = reps; return this.seek((at?.move?.[0] || []).map((m) => m - left - 0.3).find((m) => m >= reps[0]) ?? reps[0]); }
    }
    if (!now && this.leadIn(t)) return;
    const part = this.span || this.home(), [from, to] = part, go = part === v.sync?.reps ? v.sync.go : null;
    // On its way into the hold (I'm ready came early, or leadIn): it plays on. Too far off for that: straight to `go`
    if (go != null && t < to) {
      if (t > Math.min(from, go - 4, this.led.from ?? from) - 0.5 || Voice.finishing || Date.now() - this.seekAt < 5000) return;
      return this.seek(go);
    }
    // (without marks: only what endSeconds missed)
    if (v.sync ? t < to && t > from - 0.5 : t < to + 0.3) return;
    if (!now && !Voice.playing && !Voice.queue.some((l) => !l.when)) this.span = null;    // the coach has said it all: the reps
    this.seek((this.span || this.home())[0]);
  },
  seek(t) {
    if (this.yt.getPlayerState() !== YT.PlayerState.PLAYING) return;    // loading, or paused by you: once it plays (keepIn)
    if (Math.abs((this.yt.getCurrentTime() || 0) - t) < 0.4) return;
    this.seekAt = Date.now(); this.seeking = true;
    this.yt.seekTo(t, true);
    clearTimeout(this.stallTimer);
    this.stallTimer = setTimeout(() => {          // stuck on the way there: load it again (watchStall)
      if (this.active && this.clip && this.yt.getPlayerState() === YT.PlayerState.BUFFERING) { log("video stuck after a jump: reloaded"); this.cue(this.clip); this.watchStall(); }
    }, 4000);
  },
  // It plays: a slow jump goes in the phone's log
  landed() {
    const took = (Date.now() - this.seekAt) / 1000;
    if (this.seeking && took > 1) log(`video took ${took.toFixed(1)} s to jump`);
    this.seeking = false;
  },
  onError(code) {
    if (this.current()?.film) return;             // not on screen
    // 5: the player broke off part-way, not a demo that can't be shown: load it again, unless that just failed too
    if (code === 5 && this.active && this.clip && Date.now() - this.retriedAt > 8000) { this.retriedAt = Date.now(); this.cue(this.clip); return this.watchStall(); }
    const untried = this.list.findIndex((_, i) => !this.tried.has(i));
    if (untried >= 0) { this.show(untried); return this.current().film && Workout.filmChanged(); }
    $("video-fallback").innerHTML = `<div>This demo can't play here.</div><a href="https://www.youtube.com/watch?v=${this.current().id}" target="_blank" rel="noopener">Open it on YouTube ↗</a>`;
    $("video-fallback").hidden = false;
  },

  applySound() {
    if (!this.ready) return;
    this.lastMuteCall = Date.now();
    // one voice at a time: a demo's own voice waits for the coach to finish its sentence (Voice.speak unmutes it)
    if (Sound.videoSounds() && !Voice.talking()) { this.yt.unMute(); this.yt.setVolume(100); } else this.yt.mute();
  },
  // After a clip starts, check whether the browser actually let it make sound
  watchSound() {
    clearTimeout(this.soundTimer);
    if (!Sound.videoSounds() || Voice.talking()) return;
    this.soundTimer = setTimeout(() => {
      if (this.active && Sound.videoSounds() && !Voice.talking() && this.yt.getPlayerState() === YT.PlayerState.PLAYING && this.yt.isMuted()) {
        this.blocked = true; this.hint("Tap the video's 🔇 icon to hear it"); log("video sound blocked by browser");
      }
    }, 2500);
  },
  // A clip that hasn't started: nudge it, and again five seconds later while asking for a tap. Stuck loading, it's
  // loaded again: a stream that stalls (seen in WebKit, a different demo each time) plays at once when reloaded,
  // while play() on it does nothing. Not started (autoplay held back): play() it, and it may get stuck after that.
  watchStall(again = false) {
    clearTimeout(this.stallTimer);
    this.stallTimer = setTimeout(() => {
      if (!this.active || this.yt.getPlayerState() === YT.PlayerState.PLAYING) return;
      if (again) { this.hint("Tap the video to play it"); log("video stalled"); }
      if (this.yt.getPlayerState() === YT.PlayerState.BUFFERING && this.clip) { this.cue(this.clip); log("video reloaded"); }
      else if (!again) this.yt.playVideo();
      if (!again) this.watchStall(true);
    }, again ? 5000 : 4000);
  },
  // Every tick: notice the user unmuting with YouTube's own speaker button
  poll() {
    if (this.active && this.current()?.film) return Film.tick();
    if (!this.ready || !this.active) return;
    this.keepIn();
    const muted = this.yt.isMuted(), playing = this.yt.getPlayerState() === YT.PlayerState.PLAYING;
    if (!muted && playing && Sound.mode !== "video" && this.talks() && Date.now() - this.lastMuteCall > 1500) Sound.set("video", true);
    if (!muted && this.blocked) { this.blocked = false; this.hint(null); }
  },
  hint(msg) { $("video-hint").textContent = msg || ""; $("video-hint").hidden = !msg; },
  start() { this.active = true; this.key = null; },
  stop() {
    clearTimeout(this.stallTimer); clearTimeout(this.soundTimer); this.hint(null);
    Film.leave(); this.active = false; this.pending = null; this.key = null;
    try { if (this.ready) { this.yt.pauseVideo(); this.yt.stopVideo(); this.yt.mute(); } } catch {}
  },
  resume() { if (this.current()?.film) return Film.back(); if (this.active && this.ready) { this.yt.playVideo(); this.watchStall(); } },
};

/* ============================================================ Sound: one thing talks
   coach  — the coach speaks, demos are muted
   video  — the demo's own voice (on demos with no voice, the coach speaks instead)
   off    — silence (beeps only)
   The voice in our own films is the coach's: it goes on and off with it.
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
    if (!this.coachSpeaks()) Voice.reset();       // first, so the demo isn't held back for the coach's sentence
    Film.applySound();
    if (!fromVideo) Video.applySound();          // inside the tap, which browsers need for sound
    UI.soundButtons();
    if (this.coachSpeaks()) Narration.resume();
    if (this.videoSounds() && !fromVideo && Video.active && Video.ready) { Video.yt.playVideo(); Video.watchSound(); }
  },
  sessionDefault() { if (this.mode === "video") { this.mode = "coach"; store.set("audioMode", "coach"); } },
};

/* ============================================================ Narration: what the coach says, and when
   Up next: what the exercise is, what it works, what you need, the set-up lines, and last, just before you
   start, how much. "I'm ready" before that: the exercise opens with it.
   On the exercise, one walkthrough that doesn't loop: the movement lines over about the first 40 s,
   then with gaps where to feel it and one thing to watch for, then "Remember," and the Focus, all
   within about two and a half minutes; then quiet (Again replays the movement and the Focus).
   On a hold the walkthrough runs on the time spent holding, clear of each hold's first and last
   seconds; what doesn't fit one hold carries on in the next.
   With one of our films on, the coach opens (the lines marked `opening`) and the film's lesson says the rest (Film).
   docs/decisions.md, Coach pacing. */
const Narration = {
  // seconds a list of lines takes to say (recorded lengths, the gaps between them)
  secs(lines) {
    return lines.reduce((t, l) => t + (l.gap ?? 0.6) + l.texts.reduce((a, x) => a + (Voice.manifest[clipId(x)] || 2) + 0.25, 0), 0);
  },
  line(st, part, i) { return { texts: [SAY.line(st.key, part, i, Workout.variantOf(st.key))], show: [part, i] }; },
  focus(st) { return { texts: [SAY.remember(), SAY.key(st.key, Workout.variantOf(st.key))], show: ["focus", 0] }; },
  movement(st) {
    const d = describe(st.key, Workout.variantOf(st.key));
    return [...d.move.map((_, i) => this.line(st, "move", i)), ...(d.rep ? [this.line(st, "rep", 0)] : [])];
  },
  // after the movement: where to feel it, one mistake to watch for, then the Focus
  later(st) {
    const d = describe(st.key, Workout.variantOf(st.key));
    return [...d.feel.map((_, i) => this.line(st, "feel", i)), ...(d.watch.length ? [this.line(st, "watch", 0)] : []), this.focus(st)];
  },

  // This plan's sets, reps and rest. `amount` is the dose it's about: said once (Workout.told), and a new choice
  // changes what's still to be said. brief: only the reps or the time, after the rest has been said
  amount(st, brief = false) {
    const z = st.dose, sets = !brief && z.sets > 1;
    return { texts: [...(sets ? [SAY.sets(z.sets)] : []), SAY.target(z), ...(sets && !z.time && z.rest ? [SAY.restBetween(z.rest)] : [])], gap: 0.8, amount: z, brief };
  },

  // "Up next": what, what it works, the kit, the set-up, how much (a hold: which side first)
  next(st, at = Workout.cur) {
    const vi = Workout.variantOf(st.key), d = describe(st.key, vi), z = st.dose, kit = SAY.kit(st.key, vi);
    const first = !Workout.steps.slice(0, at).some((x) => x.type === "work");
    const lines = [
      { texts: [first ? SAY.firstUp() : SAY.nextUp(), SAY.name(st.key, vi)], opening: true },
      { texts: [SAY.works(st.key, vi)], gap: 0.5 },
      kit && { texts: [kit], gap: 0.5 },
      ...d.setup.map((_, i) => ({ ...this.line(st, "setup", i), gap: 1 })),
      { ...this.amount(st), after: true },
      z.time && z.perSide ? { texts: [SAY.side("First side")], gap: 0.8, after: true } : null,
    ].filter(Boolean);
    // the hold starts on its own when this ends: a warning first, when there's room
    if (z.time) lines.push({ texts: [SAY.tenToGo()], when: () => Workout.timer.phase === "next" && Workout.timer.left <= WARN_AT, late: 2, warn: true, after: true });
    return lines;
  },
  // How long Up next runs on after the coach's last line: before a hold, until "Ten seconds. Get ready." is due
  // (said at ten seconds, so the talking must be over by then); otherwise room for the 3-2-1 beeps after the voice.
  // lesson: the step whose lesson is still playing: what the coach says after it (how much) needs its time too, and a
  // hold the time to get into it, which that may be said over
  tail(lines, lesson = null) {
    const after = lesson && Sound.coachSpeaks() ? this.secs(lines.filter((l) => l.after && !l.when)) : 0;
    if (lesson?.dose.time) return Math.max(variant(lesson.key, Workout.variantOf(lesson.key)).getIn, WARN_AT + 1.5 + Math.max(2, after));
    if (after) return after + 3.5;
    return lines.some((l) => l.warn) ? WARN_AT + 1.5 : 3.5;
  },

  // a counted exercise (or a preview): the walkthrough, once
  work(st) {
    const name = { texts: [SAY.name(st.key, Workout.variantOf(st.key))], opening: true };
    if (st.preview) {
      const d = describe(st.key, Workout.variantOf(st.key));
      const kit = SAY.kit(st.key, Workout.variantOf(st.key));
      return [name, ...(kit ? [{ texts: [kit], show: ["kit", 0] }] : []), ...d.setup.map((_, i) => this.line(st, "setup", i)), ...this.movement(st), ...this.later(st)]
        .map((l, i) => (i ? { ...l, gap: 1.2 } : l));
    }
    const left = (l) => !Film.said(st.key, l), move = this.movement(st).filter(left), later = this.later(st).filter(left);
    // one set (a warm-up move) is over in well under a minute; several sets take minutes
    const several = st.dose.sets > 1, moveSpan = !move.length ? 0 : several ? 40 : 15, step = several ? Math.min(37, (150 - moveSpan) / later.length) : 8;
    move.forEach((l, i) => { l.at = (i * moveSpan) / move.length; l.gap = 1.5; });
    later.forEach((l, i) => { l.at = moveSpan + (i + (several && move.length ? 1 : 0)) * step; l.gap = 1.5; });
    // you started before it was said: that first (without "Three sets." if you've just heard that much)
    return [...(Workout.told === st.dose ? [] : [this.amount(st, Voice.playing && Voice.line.amount === st.dose)]), ...move, ...later];
  },
  // What the coach itself says as Up next or an exercise starts: all of it, or with a lesson, its opening and what
  // follows it: how much, and before a hold which side is first and that it's about to start
  start(st) {
    const lines = st.type === "next" ? this.next(st) : this.work(st);
    return Film.on() && Film.lessonFor(st) ? lines.filter((l) => l.opening || l.after) : lines;
  },
  // Those last lines again, if they're gone: the coach was off, or the lesson is starting over
  afterLesson() {
    const st = Workout.step();
    if (st.type === "next" && !Voice.queue.some((l) => l.after)) Voice.add(this.next(st).filter((l) => l.after && l.amount !== Workout.told));
  },
  // A new amount chosen while the old one is still to be said: the new one is said in its place, even with
  // "Three sets." already on the way
  changeAmount(st) {
    const saying = Voice.playing && Voice.line.amount && Voice.line.texts.indexOf(SAY.target(Voice.line.amount)) >= Voice.line.at;
    const line = saying ? Voice.line : Voice.queue.find((l) => l.amount);
    if (!line) return false;
    const { texts, amount } = this.amount(st, line.brief);
    Object.assign(line, { texts, amount }); Voice.prefetch([line]);
    return true;
  },
  // One chosen after that: the coach says it and nothing else, before what's still to come. Close to a hold there may
  // be no room before "Ten seconds. Get ready.": then it's only on the screen
  newAmount(st) {
    if (!Sound.coachSpeaks() || this.changeAmount(st)) return;
    const line = { ...this.amount(st, true), gap: 0.5 };
    if (st.dose.time && Workout.timer.left < Voice.owed() + this.secs([line]) + WARN_AT) return;
    Voice.queue.unshift(line); Voice.prefetch([line]);
  },
  // Again: the movement lines and the Focus, now. In a hold, its clock's own lines still to come stay
  // ("Ten seconds left", "Ten seconds. Get ready.")
  again(st) {
    const timed = Workout.holding() ? this.phase(st, Workout.pi, true).filter((l) => l.late != null) : [];
    return [...[...this.movement(st), this.focus(st)].map((l) => ({ ...l, gap: 1.2 })), ...timed];
  },

  // A hold's walkthrough, placed on the hold clock: { phase index: [lines with `sec` into that hold] }
  // (what a lesson hasn't said)
  holdPlan(st) {
    const left = (l) => !Film.said(st.key, l), move = this.movement(st).filter(left), holds = st.seq.map((p, i) => (p.kind === "hold" ? i : -1)).filter((i) => i >= 0);
    const h = st.dose.time, end = h >= 30 ? h - 11 : h - 2, span = Math.min(150, holds.length * h - 11), moveSpan = move.length ? Math.min(40, span * 0.4) : 0;
    const place = (lines, nMove) => {
      const out = {};
      let k = 0, clock0 = 0, t = 3, placed = 0;                       // which hold, the hold clock at its start, the next free second in it
      for (const [i, l] of lines.entries()) {
        const want = i < nMove ? 3 + (i * moveSpan) / nMove : moveSpan + ((i - nMove + 1) * (span - moveSpan)) / (lines.length - nMove + 1);
        const len = this.secs([l]);
        let at = Math.max(want - clock0, t);
        if (at + len > end && k === holds.length - 1) at = Math.max(t, end - len);     // the last hold: as late as still fits
        while (k < holds.length && at + len > end) { k++; clock0 += h; t = 3; at = Math.max(want - clock0, t); }
        if (k >= holds.length) break;
        (out[holds[k]] ||= []).push({ ...l, sec: at, gap: 1.5 }); placed++;
        t = at + len + 1.5;
      }
      return placed === lines.length ? out : null;
    };
    // everything if it fits; if not, the Focus still does: the feel and watch lines go first, then later movement lines
    const later = this.later(st).filter(left), focus = later.splice(-1);
    for (let m = move.length; m >= Math.min(1, move.length); m--) for (let n = m === move.length ? later.length : 0; n >= 0; n--) {
      const fits = place([...move.slice(0, m), ...later.slice(0, n), ...focus], m);
      if (fits) return fits;
    }
    return place(move, move.length) || {};
  },
  // What's said in one part of a hold. late: the coach was switched on mid-way (only what's still ahead)
  phase(st, pi, late = false) {
    const p = st.seq[pi], t = Workout.timer, into = () => t.total - t.left, now = late ? into() : 0;
    const here = (sec) => () => Workout.pi === pi && t.phase === p.kind && into() >= sec;
    let lines;
    if (p.kind === "hold") {
      lines = [{ texts: [SAY.go()], when: here(0), late: Voice.busyFor() + 1.5, gap: 0, sec: 0 },
        ...((st.plan ||= this.holdPlan(st))[pi] || []).map((l) => ({ ...l, when: here(l.sec) })),
        p.dur >= 30 ? { texts: [SAY.tenLeft()], when: here(p.dur - 10), late: 1.5, gap: 0.5, sec: p.dur - 10 } : null];
    } else if (p.kind === "swap") lines = [{ texts: [SAY.switchSides(), SAY.side(p.side)], sec: 0 }];
    else lines = [{ texts: [SAY.rest(p.dur), ...(st.dose.sets > 1 ? [SAY.setOf(p.set, st.dose.sets)] : []), ...(p.side ? [SAY.side(p.side)] : [])], sec: 0 },
      p.dur >= 20 ? { texts: [SAY.tenToGo()], when: () => Workout.pi === pi && t.left <= WARN_AT, late: 2, sec: p.dur - 10 } : null];
    return lines.filter((l) => l && (!late || l.sec > now));
  },

  // Every line step number `at` can say, whenever it's reached: what Voice fetches ahead of it
  all(st, at) {
    if (st.type === "next") return this.next(st, at);
    if (!st.dose.time || st.preview) return this.work(st);
    const hold = { ...st, seq: Workout.phases(st), plan: null };
    return hold.seq.flatMap((_, pi) => this.phase(hold, pi));
  },

  // Coach switched on mid-step: pick up from where the step is now
  resume() {
    const st = Workout.step();
    if (!st || !Video.active) return;
    if (Film.on() && Film.lessonFor(st)) return Workout.timer.left > WARN_AT && this.afterLesson();   // what the lesson says silently, the exercise says
    if (Film.teaching() && !Workout.holding()) return;
    if (st.type === "next") return Voice.plan(Workout.timer.left > 8 ? this.next(st) : []);
    if (Workout.holding()) return Voice.plan(this.phase(st, Workout.pi, true));
    Voice.plan(this.work(st));
  },
};

/* ============================================================ History: finished sessions, on this phone only
   { day: what the finished screen showed, at, mins, plan: planId, i: the plan day's index,
   part?: "warm-up" / "cool-down" of an activity day, marked?: ticked off with "Mark it as done"
   (done on another device, or without the app) }. Entries from before plans had a schedule
   carry only day, at and mins. Test and review runs keep theirs in memory. */
const History = {
  MAX: 500,
  mem: [],
  all() { return TEST_MODE || REVIEW_MODE ? this.mem : store.get("log", []); },
  add(entry) {
    const list = [...this.all(), entry].slice(-this.MAX);
    if (TEST_MODE || REVIEW_MODE) this.mem = list; else store.set("log", list);
  },
  // Undo "Mark it as done": only a marked session can be taken back, never one you played
  unmark(at) {
    const list = this.all().filter((e) => !(e.marked && e.at === at));
    if (TEST_MODE || REVIEW_MODE) this.mem = list; else store.set("log", list);
  },
  move(change) { const list = this.all().map(change); if (TEST_MODE || REVIEW_MODE) this.mem = list; else store.set("log", list); },
  // workouts finished on any plan (an activity day's warm-up or cool-down isn't one)
  count() { return this.all().filter((e) => !e.part && !/ · (warm-up|cool-down)$/.test(e.day || "")).length; },
};

/* ============================================================ Swaps: an exercise made easier or harder
   Too hard or too easy? Any exercise of a workout can be switched on the spot for the next step down or
   up in the library (EX easier/harder), or kept with fewer or more reps. The choice stays for that plan
   on this phone, under the exercise the plan asked for: { planId: { plannedKey: { key, reps?, time? } } }.
   The plan's link never changes. apply() puts the choices into a plan's days, so every screen that
   lists them shows what you'll do; each day keeps what the plan asked for in `planned`. */
const Swaps = {
  mem: {},
  all() { return TEST_MODE || REVIEW_MODE ? this.mem : store.get("swaps", {}); },
  of(plan) { return this.all()[planId(plan)] || {}; },
  save(plan, mine) {
    const all = { ...this.all(), [planId(plan)]: mine };
    if (!Object.keys(mine).length) delete all[planId(plan)];
    if (TEST_MODE || REVIEW_MODE) this.mem = all; else store.set("swaps", all);
  },
  apply(plan) {
    const mine = this.of(plan);
    for (const day of plan.days) if (day.kind === "workout") {
      day.planned ||= day.items;
      const taken = new Set(day.planned.map((i) => i.key));
      day.items = day.planned.map((i) => {
        const s = mine[i.key];
        // an exercise the library no longer has, or one the day already does, is left as planned
        if (!s || !EX[s.key] || (s.key !== i.key && taken.has(s.key))) return i;
        taken.add(s.key);
        const d = dose(s.key, { ...s, sets: i.sets });
        return { key: s.key, sets: d.sets, ...(d.time ? { time: d.time } : { reps: d.reps }), planned: i };
      });
    }
    return plan;
  },
  // Every screen's plan takes the choice: the one being played, and your week when it's the same one
  choose(plan, planned, { key, reps, time }) {
    const mine = { ...this.of(plan) }, was = dose(planned.key, planned);
    const asPlanned = key === planned.key && (reps ?? was.reps) === was.reps && (time ?? was.time) === was.time;
    if (asPlanned) delete mine[planned.key]; else mine[planned.key] = { key, ...(time ? { time } : reps ? { reps } : {}) };
    this.save(plan, mine);
    this.apply(plan);
    if (Plans.current && Plans.current !== plan && Plans.current.link === plan.link) this.apply(Plans.current);
  },
  // The next amount down (-1) or up (1) that the coach has a recording for, or null at the end of the range
  amount(d, dir) {
    if (d.time) { const { min, max } = DOSE.hold, t = clamp(d.time + dir * 10, { min, max }); return t === d.time ? null : { time: t }; }
    const list = d.measure === "m" ? DOSE.metres.map(String) : DOSE.reps.ranges, i = list.indexOf(d.reps);
    if (i >= 0) return list[i + dir] ? { reps: list[i + dir] } : d.measure === "m" || dir > 0 ? null : { reps: String(DOSE.reps.min) };
    const n = clamp(+d.reps + dir * 2, DOSE.reps);
    return Number.isNaN(n) || n === +d.reps ? null : { reps: String(n) };
  },
  // What an exercise can become now: { easier, harder } (exercises first, then the amount), each { key, dose, reps?, time? };
  // back: what the plan asked for, once neither list has it; load: "band" or "weight" where a lighter or heavier one does it too
  options(plan, day, item) {
    const planned = item.planned || item, now = dose(item.key, item), onDay = new Set([...(day.planned || day.items), ...day.items].map((i) => i.key));
    onDay.delete(planned.key);
    const side = (field, dir) => {
      const amount = this.amount(now, dir);
      return [...(EX[item.key][field] || []).filter((k) => !onDay.has(k))
        .map((key) => (key === planned.key ? { key, ...planned, dose: dose(key, planned) } : { key, dose: dose(key, { sets: now.sets }) })),
      ...(amount ? [{ key: item.key, ...amount, dose: { ...now, ...amount } }] : [])];
    };
    const v = variant(item.key, Workout.variantOf(item.key)), gear = [...v.kit, ...v.kitOptional].map((k) => KIT[k].gear).filter(Boolean);
    const easier = side("easier", -1), harder = side("harder", 1), was = item.planned && { ...planned, dose: dose(planned.key, planned) };
    const listed = was && [...easier, ...harder].some((c) => c.key === was.key && c.dose.reps === was.dose.reps && c.dose.time === was.dose.time);
    return { easier, harder, load: gear.includes("bands") ? "band" : gear.length ? "weight" : null,
      back: was && !listed ? was : null };
  },
};

/* ============================================================ Workout: the session
   One step per exercise, each after an "Up next" step that gets you ready for it:
     next  counts down (the previous exercise's rest, or a short set-up time; a hold's at least its
           getIn, since the hold starts when it ends), stretched to fit what the coach says
     work  a counted exercise stays until All sets done (no rest timer); a hold runs its parts on
           its own (st.seq): hold → change sides → hold → rest → … for every set */
const SETUP_SEC = 15;
const ASLEEP = 5;                                 // seconds between two ticks that mean the phone had stopped the app
const WARN_AT = 10.5;                             // seconds left when "Ten seconds. Get ready." is due
const Workout = {
  day: null, plan: null, warm: true, cool: true, recorded: false,
  told: null,                                     // the dose the coach has said how much of (Narration.amount)
  steps: [], cur: 0, pi: -1, preview: false, label: "", startedAt: 0, tickId: null, wakeLock: null,
  timer: { phase: null, left: 0, total: 0, paused: false, t0: 0 },

  step() { return this.steps[this.cur]; },
  // a hold's part right now (hold, swap or rest), or null
  part() { const st = this.step(); return st?.seq && this.pi >= 0 ? st.seq[this.pi] : null; },
  holding() { return !!this.part(); },
  // seconds until a hold starts by itself, or null when none is coming up
  toHold() { const { phase, left } = this.timer; return phase === "swap" || phase === "rest" || (phase === "next" && this.step().dose.time) ? left : null; },
  // Which demo (and so which variant's text) applies to an exercise right now
  variantOf(key) { return Video.key === key ? Video.vi : Video.preferred(key); },
  // The user switched to a different variant: redraw the panel and coach that variant from the top
  variantChanged() {
    const st = this.step();
    if (!st) return;
    Voice.reset();
    if (st.type === "next") UI.next(st);
    if (Film.on() && Film.lessonFor(st)) { Voice.plan(Narration.start(st)); return Film.teach(); }
    if (st.type === "next") return Voice.plan(Narration.next(st));
    if (this.holding()) {
      const kinds = st.seq.map((p) => p.dur);
      st.seq = this.phases(st).map((p, i) => (i <= this.pi ? { ...p, dur: kinds[i] } : p)); st.plan = null;
      UI.work(st); return Voice.plan(Narration.phase(st, this.pi, true));
    }
    UI.work(st); Voice.plan(Narration.work(st));
  },
  // The demo changed between our film and YouTube's of the same movement, by your choice or because the film couldn't
  // play: a lesson starts, or the coach carries on with what the lesson hadn't said
  filmChanged() {
    const st = this.step();
    if (!st || !Film.lessonFor(st)) return;
    if (st.type === "next") UI.next(st);
    if (Film.on()) { Voice.plan(Voice.queue.filter((l) => l.opening || l.after)); return Film.teach(); }
    Voice.queue = Voice.queue.filter((l) => !l.after);     // they come after the rest
    Voice.add((st.type === "next" ? Narration.next(st) : Narration.work(st)).filter((l) => !l.opening && l.amount !== this.told && !Film.said(st.key, l)));
    if (st.type !== "next") return;
    const t = this.timer, rest = st.after - (Date.now() - this.stepAt) / 1000;
    t.left = t.total = Math.ceil(Math.max(rest, st.dose.time ? variant(st.key, this.variantOf(st.key)).getIn : 5, Sound.coachSpeaks() ? Voice.owed() + Narration.tail(Voice.queue) : 0));
    UI.timer();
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
      main: day.items.map((i) => ({ ...entry(i.key, i, main), item: i })),
      cool: cool && day.kind !== "stretch" ? COOLDOWN.filter((k) => !own.has(k)).map((key) => entry(key, {}, "cool")) : [],
    };
  },
  build(day, warm, cool) {
    const p = this.parts(day, warm, cool), steps = [];
    const all = ["warm", "main", "cool"].flatMap((group) => p[group].map((e, i) => ({ ...e, group, n: i + 1, of: p[group].length })));
    all.forEach((e, i) => {
      const { key, section, group, n, of, item, dose: d } = e;
      steps.push({ type: "next", key, section, group, n, of, item, dose: d, after: all[i - 1]?.dose.rest || SETUP_SEC });
      steps.push({ type: "work", key, section, group, n, of, item, dose: d, sets: d.sets });
    });
    return steps;
  },
  // A hold's parts: each set's hold (each side, with time to change sides), a rest between sets that
  // ends with time to get back into position
  phases(st) {
    const d = st.dose, v = variant(st.key, this.variantOf(st.key)), out = [];
    for (let set = 1; set <= d.sets; set++) (d.perSide ? ["First side", "Second side"] : [null]).forEach((side, i) => {
      const second = i > 0;
      if (second) out.push({ kind: "swap", set, side, second, dur: v.swap });
      else if (set > 1) out.push({ kind: "rest", set, side, second, dur: Math.max(d.rest || 0, v.getIn) });
      out.push({ kind: "hold", set, side, second, dur: d.time });
    });
    return out;
  },

  // In the warm-up (or getting ready for one of its moves): the player offers to skip the rest of it
  inWarmup() { const st = this.step(); return !this.preview && st?.section === "warm"; },
  skipWarmup() {
    const n = this.steps.findIndex((st) => st.section !== "warm");
    log("skip warm-up");
    if (n < 0) return this.finish();
    this.cur = n; this.render();
  },

  // Easier or harder, there and then (Swaps). Another exercise starts from its own Up next; a new amount
  // changes in place, and a hold under way carries on to its new length.
  canSwap() { const st = this.step(); return !this.preview && this.day?.kind === "workout" && st?.section === "main" && !!st.item; },
  swap(choice) {
    const st = this.step(), n = this.steps.findIndex((s) => s.item === st.item), i = this.day.items.indexOf(st.item), was = st.dose;
    Swaps.choose(this.plan, st.item.planned || st.item, choice);
    const item = this.day.items[i], d = dose(item.key, item), another = item.key !== st.key;
    for (const s of [this.steps[n], this.steps[n + 1]]) Object.assign(s, { key: item.key, item, dose: d }, s.type === "work" ? { sets: d.sets } : {});
    if (this.steps[n + 2]) this.steps[n + 2].after = d.rest || SETUP_SEC;
    this.changed = true;
    log("swap:", choice.key, d.time || d.reps);
    if (another && st.type === "work") { this.steps[n].after = SETUP_SEC; this.cur = n; }
    if (!another && st.type === "next" && Film.on() && (!Film.run || Film.run.open)) {   // the lesson plays on, or it's been
      UI.next(st);
      if (Film.run) { Film.run.line = null; Narration.changeAmount(st); } else Narration.newAmount(st);
      return;
    }
    if (another || st.type === "next") return this.render();
    if (this.holding()) {
      const t = this.timer, by = d.time - was.time;
      st.seq = this.phases(st).map((p, k) => (k < this.pi ? st.seq[k] : p)); st.plan = null;
      if (t.phase === "hold") { t.left = Math.max(0.1, t.left + by); t.total += by; }
      UI.work(st);
      return Voice.plan(Narration.phase(st, this.pi, true));
    }
    UI.work(st); Narration.changeAmount(st);
  },

  start({ warm, cool, label }) {
    this.begin(this.build(this.day, warm, cool), label, false);
    log("start workout:", label, "sound:", Sound.mode);
    Analytics.event("workout-start", { plan: Analytics.plan(this.plan), warmup: !!warm, cooldown: !!cool });
  },
  startPreview(key, d = dose(key)) {
    this.begin([{ type: "work", key, section: "main", group: "main", n: 1, of: 1, sets: d.sets, dose: d, preview: true }], "Preview", true);
  },
  begin(steps, label, preview) {
    Sound.sessionDefault();
    Voice.unlock(); Film.unlock(steps);          // inside the tap that started the session
    if (steps.some((st) => !Video.filmFirst(st.key))) Video.load();   // a YouTube demo you chose is coming up
    Film.heard = {};
    Link.open();
    Voice.forget(); Voice.prefetch([{ texts: [SAY.done()] }]);
    Object.assign(this, { steps, cur: 0, told: null, preview, label, startedAt: Date.now(), recorded: false });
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
    $("exit-sheet").hidden = $("swap-sheet").hidden = true;
    Voice.reset(); Film.stop(); Link.close(); Video.stop(); UI.stopCues();
    try { this.wakeLock?.release(); } catch {}
    const back = this.returnTo; this.returnTo = null;
    if (this.changed) UI.viewStale = true;
    if (this.changed && this.day) UI.day();      // an exercise was made easier or harder: the day lists the new one
    this.changed = false;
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
    log("step", `${this.cur + 1}/${this.steps.length}`, st.type, st.key);
    if (st.section === "cool" && this.day?.kind === "workout") this.record();
    UI.progress();
    Video.showExercise(st.key);                  // Up next shows its demo, which plays on into the exercise
    this.pi = -1; st.seq = st.plan = null; this.stepAt = Date.now();
    const lesson = Film.on() && Film.lessonFor(st);
    if (Film.on() && !lesson) Film.finish();      // before the coach's lines are planned: it says what the lesson didn't
    if (st.type === "next") {
      const lines = Narration.start(st), v = variant(st.key, this.variantOf(st.key));
      const coach = Sound.coachSpeaks() ? Voice.busyFor() + Narration.secs(lines.filter((l) => !l.when && !(lesson && l.after))) : 0;
      const talk = coach || lesson ? (lesson ? Math.max(coach, Film.lead()) + Film.length() : coach) + Narration.tail(lines, lesson ? st : null) : 0;
      const sec = Math.ceil(Math.max(st.after, st.dose.time ? v.getIn : 0, talk));
      this.timer = { phase: "next", left: sec, total: sec, paused: false, t0: Date.now() };
      UI.next(st);
      Voice.plan(lines);
    } else if (st.dose.time && !st.preview) {
      st.seq = this.phases(st);
      UI.work(st);
      this.nextPart();
    } else {
      this.timer = { phase: null };
      UI.work(st);
      Voice.plan(Narration.start(st));
    }
    if (lesson) Film.teach(); else if (Film.looping) Film.remind(Film.shown);   // the word already on the picture
    Film.ahead(this.steps, this.cur);
    // this step's clips and the next two steps' (an exercise and the Up next before or after it) go into memory now
    for (let i = this.cur; i <= this.cur + 2 && i < this.steps.length; i++) Voice.prefetch(Narration.all(this.steps[i], i));
  },
  // A hold moves on to its next part (the first hold, when the step starts); after the last, the next step
  nextPart() {
    const st = this.step();
    if (++this.pi >= st.seq.length) { this.pi = -1; this.timer = { phase: null }; Beep.done(); return this.go(1); }
    const p = st.seq[this.pi];
    this.timer = { phase: p.kind, left: p.dur, total: p.dur, paused: false, t0: Date.now() };
    Beep[p.kind === "hold" ? "go" : "done"]();
    UI.part();
    Voice.plan(Narration.phase(st, this.pi));
    Film.part();
  },
  finish() {
    clearInterval(this.tickId); this.tickId = null; this.timer.phase = null;
    Video.stop(); UI.stopCues();
    const mins = Math.round((Date.now() - this.startedAt) / 60000);
    UI.finished(mins);
    if (!this.preview) Analytics.event("workout-finish", { plan: Analytics.plan(this.plan), mins, sound: Sound.mode, from: HomeScreen.standalone() ? "home screen" : "browser" });
    Voice.sayNow([SAY.done()]);
    setTimeout(() => { if (!this.tickId) Link.close(); }, 10000);   // the coach's last line is over by then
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
    const before = Math.ceil(t.left), passed = (now - t.t0) / 1000;
    t.t0 = now;
    if (passed > ASLEEP) return;                  // a call, or another app: the count waits for you, and a hold isn't over
    t.left -= passed;
    // Up next never ends on the coach: while it talks, its count holds above what's still to be said and the tail
    // after it (a line that started late, lines planned after the count was set)
    const lesson = t.phase === "next" && Film.owed(), owed = lesson || (t.phase === "next" && Sound.coachSpeaks() ? Voice.owed() : 0);
    if (owed) { t.left = Math.max(t.left, owed + Narration.tail(Voice.queue, lesson ? this.step() : null)); t.total = Math.max(t.total, t.left); }
    const whole = Math.ceil(t.left);
    // 3, 2, 1: a beep, unless the coach is talking (its voice marks the moment; a beep over it cuts in)
    if (whole !== before && whole >= 1 && whole <= 3 && !Voice.talking()) Beep.tick();
    UI.timer();
    if (t.left > 0) return;
    this.ready();
  },
  // I'm ready, or the count ran out: Up next ends, or a hold's change of sides / rest ends (the hold starts)
  ready() {
    const t = this.timer;
    if (t.phase === "next") { t.phase = null; if (!this.steps[this.cur + 1]?.dose.time) Beep.go(); return this.go(1); }
    if (this.holding()) this.nextPart();
  },
  // Skip › during a hold: on to its next part
  skipPart() { if (this.timer.phase === "hold") this.nextPart(); },
  togglePause() {
    this.timer.paused = !this.timer.paused; UI.pauseButton();
    if (Film.onClock()) Film[this.timer.paused ? "pause" : "resume"]();
  },
  // +15 s: more time to get ready, to change sides or to rest (a hold itself stays as long)
  addTime(sec) { const t = this.timer; if (t.phase && t.phase !== "hold") { t.left += sec; t.total += sec; UI.timer(); } },

  async keepAwake() { try { this.wakeLock = await navigator.wakeLock?.request("screen"); } catch {} },
};

document.addEventListener("visibilitychange", () => {
  log(document.hidden ? "app hidden" : "app visible");
  // back from an AI chat on the Create screen: ask for the link it gave you
  if (!document.hidden && UI.screen === "create" && Date.now() - store.get("leftForChat", 0) < 3600e3) UI.showPaste(true);
  if (!document.hidden && UI.screen === "home" && Plans.current) UI.week();   // a new day since: redrawn
  if (document.hidden) Link.rest(); else Link.keep();
  if (document.hidden || !Video.active) return;
  if (Voice.playing && Voice.el.paused) Voice.el.play().catch((e) => log("voice resume failed:", e.name));
  Workout.keepAwake();
  setTimeout(() => Video.resume(), 300);        // iOS pauses video in the background
});

// An exercise's still for its row, from the demo that will play: our own lesson's (tools/film_thumbs.py), else YouTube's
// thumbnail (or the still in `thumb`, for a black first frame; tools/thumbs.mjs), on a calm placeholder while it loads
const thumb = (key, vi = 0) => {
  const v = EX[key].videos[vi] || EX[key].videos[0];
  const src = Video.filmFirst(key) ? `films/${key}/thumb.jpg?v=${BUILD}` : `https://i.ytimg.com/vi/${v.id}/${v.thumb || "mqdefault"}.jpg`;
  return `<img src="${src}" alt="" loading="lazy" width="320" height="180">`;
};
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
    const program = PROGRAMS.find((p) => p.link === plan.link) || this.updateOf(plan);   // a ready-made plan keeps its proper name
    if (program?.title) plan.title = program.title;
    this.current = Swaps.apply(plan);
    if (!TEST_MODE && !REVIEW_MODE) {
      store.set("plan", plan.link);
      store.set("plans", [{ link: plan.link, title: plan.title }, ...this.recent().filter((p) => p.link !== plan.link)].slice(0, this.MAX_RECENT));
      history.replaceState(history.state, "", this.url());
    }
    Workout.day = null;
    UI.home(); UI.show("home");
  },
  // A plan on a phone is the link it was started with, so a ready-made plan changed since then reaches nobody by
  // itself (the owner trained from a two-month-old copy, 2026-12-30). The ready-made plan this one is an older copy of:
  updateOf(plan = this.current) { const id = plan && planId(plan); return PROGRAMS.find((p) => p.versions.split(" ").slice(0, -1).includes(id)); },
  // the new version to offer on My week, unless you said to keep yours
  offer() { const p = this.updateOf(); return p && store.get("keptPlan", null) !== planId(p) ? p : null; },
  keep() { store.set("keptPlan", planId(this.updateOf())); },
  // Starting a ready-made plan carries on from any older copy of it you followed: the workouts you finished (so your
  // place in the week), and your easier or harder choices for exercises it still has
  carryTo(plan) {
    const olds = [this.current, ...this.recent().map((p) => parsePlan(p.link).plan)].filter((p) => p && this.updateOf(p)?.link === plan.link);
    const keys = new Set(plan.days.flatMap((d) => (d.planned || d.items || []).map((x) => x.key)));
    for (const old of olds) {
      const from = planId(old), to = planId(plan), day = (i) => plan.days.findIndex((d) => d.d === old.days[i]?.d && d.name === old.days[i].name);
      History.move((e) => (e.plan === from && day(e.i) >= 0 ? { ...e, plan: to, i: day(e.i) } : e));
      const mine = Object.entries(Swaps.of(old)).filter(([k]) => keys.has(k));
      if (mine.length) Swaps.save(plan, { ...Object.fromEntries(mine), ...Swaps.of(plan) });
    }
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

/* ============================================================ Back: the phone's own back button or swipe
   The app is one page, so Back used to leave it, mid-workout too, and the session was gone. Under any screen with a way
   back, and under a sheet, there's one extra step in the browser's history. Back uses it up and does what the
   screen's own button does (in a workout: asks first); then it's put there again if there's still somewhere to go.
   From a tab, Back leaves as ever. */
const Back = {
  armed: false,
  SHEETS: ["swap-sheet", "exit-sheet", "plan-confirm", "home-sheet", "plan-menu"],
  arm() {
    if (this.armed) return;
    this.armed = true;
    history.replaceState({ app: "base" }, ""); history.pushState({ app: "guard" }, "");
  },
  // Close the sheet that's open, as its Keep or Cancel does; false when there's none
  closeSheet() {
    const id = this.SHEETS.find((x) => $(x).getClientRects().length);   // showing
    if (!id) return false;
    const keep = { "swap-sheet": "swap-keep", "exit-sheet": "exit-keep" }[id];
    if (keep) $(keep).click(); else $(id).hidden = true;
    return true;
  },
  go() {
    if (this.closeSheet()) return true;
    const button = { player: "exit-btn", day: "day-back", "plan-view": "plan-view-back", create: "create-back", fix: "fix-home" }[UI.screen];
    if (button) $(button).click();
    return !!button;
  },
};
window.addEventListener("popstate", (e) => {
  if (e.state?.app === "guard") { Back.armed = true; return; }   // forward again
  Back.armed = false;
  if (e.state?.app !== "base") return;                           // a new plan link: hashchange opens it
  if (Plans.current) history.replaceState(e.state, "", Plans.url());   // the step below may hold the plan from before
  if (!Back.go()) return history.back();
  if (!UI.TABS.includes(UI.screen)) Back.arm();
});
window.addEventListener("keydown", (e) => { if (e.key === "Escape") Back.closeSheet(); });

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
  cueIdx: 0, cueTimer: null, pickedAt: 0, doneNew: 0, rows: [],   // doneNew: when the player's main button last changed
  TABS: ["home", "plans", "exercises"],

  show(screen) {
    for (const id of ["home", "plans", "plan-view", "exercises", "day", "player", "create", "fix"]) $(id).hidden = id !== screen;
    this.screen = screen;
    const tabbed = this.TABS.includes(screen);
    if (!tabbed) Back.arm();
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
    const links = [Plans.current, ...Plans.recent()].filter((p) => p && !known.has(p.link) && !p.example && !Plans.updateOf(p)).map((p) => p.link);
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
    const mine = Plans.current?.link === e.plan.link, newer = Plans.updateOf()?.link === e.plan.link;
    return `<button class="plan-tile" data-id="${e.id}"><img class="plan-photo" src="${photoUrl(e)}" alt=""${eager ? "" : ' loading="lazy"'}>
      ${mine || newer ? `<span class="mine">${mine ? "Your week" : "Your plan, updated"}</span>` : ""}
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
    this.viewId = id; this.viewStale = false;
    const e = this.planEntry(id), plan = Swaps.apply(e.plan), mine = Plans.current?.link === plan.link;
    // each day's next date: your week as it stands, or as it would fall if you started today
    const s = schedule(plan, mine ? History.all() : [], Date.now(), 14);
    const next = (i) => s.upcoming.find((x) => x.i === i)?.date ?? null;
    const when = (i) => (next(i) == null ? DAY_NAMES[plan.days[i].d] : this.when(next(i)));
    // how its days fall: from the day you start, or on the weekdays a match or class fixes
    const whenNote = mine ? "" : s.fixed ? this.calendarNote(plan) : "Your first workout is the day you start. Miss a day and the plan waits for you.";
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
      ${whenNote ? `<p class="note plan-when">${esc(whenNote)}</p>` : ""}
      ${days}
      <p class="note"><button class="link" id="plan-adjust">Adjust it to suit you with AI</button>${
        e.own && !mine ? ' · <button class="link" id="plan-forget">Remove from Your plans</button>' : ""}</p>`;
    Figure.paint($("plan-view-body"));
    $("plan-view-body").onclick = (ev) => { const b = ev.target.closest("button[data-day]"); if (b) this.openDay(plan.days[+b.dataset.day], "plan-view", plan, when(+b.dataset.day)); };
    $("plan-adjust").onclick = () => this.create(true, plan.link);
    if ($("plan-forget")) $("plan-forget").onclick = () => { Plans.forget(plan.link); this.tab("plans"); };
    $("plan-start").textContent = mine ? "This is your week" : Plans.updateOf()?.link === plan.link ? "Use the new version" : "Start this plan";
    $("plan-start").disabled = mine;
    $("plan-start").onclick = () => (Plans.current ? this.confirmPlan(plan) : this.startPlan(plan));
    $("plan-view-back").onclick = () => this.tab("plans");
    this.show("plan-view");
    Analytics.event("plan-view", { plan: Analytics.plan(plan) });
  },
  // A plan with a match or a class keeps its weekdays (schedule): say so, and the day its week begins
  calendarNote(plan, now = Date.now()) {
    const fixed = plan.days.find((d) => d.activity && FIXED_ACTIVITIES.includes(d.activity.key));
    const first = plan.days.filter((d) => d.kind !== "activity").sort((a, b) => (a.d + 6) % 7 - (b.d + 6) % 7)[0];
    if (!fixed || !first) return "";
    const start = new Date(now).getDay() === first.d ? "today" : `on ${DAY_NAMES[first.d]}`;
    return `This plan keeps its weekdays, because ${fixed.name} is on ${DAY_NAMES[fixed.d]}s. To begin with ${first.name}, start ${start}.`;
  },
  confirmPlan(plan) {
    const newer = Plans.updateOf()?.link === plan.link;
    $("plan-confirm-title").textContent = newer ? `${plan.title} has a new version` : `Switch to ${plan.title}?`;
    $("plan-confirm-text").textContent = newer ? `${this.planChanges(Plans.current, plan)} Your finished workouts and your place in the week stay.`
      : `It replaces ${Plans.current.title} as your week. You can switch back anytime from Plans.`;
    $("plan-confirm-yes").textContent = newer ? "Use the new version" : "Start this plan";
    $("plan-confirm-no").textContent = newer ? "Keep my version" : `Keep ${Plans.current.title}`;
    $("plan-confirm").hidden = false; Back.arm();
    $("plan-confirm-yes").onclick = () => { $("plan-confirm").hidden = true; this.startPlan(plan); };
    $("plan-confirm").onclick = (e) => { if (e.target === $("plan-confirm")) $("plan-confirm").hidden = true; };   // tap outside the sheet
    $("plan-confirm-no").onclick = () => { $("plan-confirm").hidden = true; if (newer) { Plans.keep(); this.planCard(); } };
  },
  // "New: Wall Slides and Dead Bug. Gone: Pullovers."
  planChanges(from, to) {
    const keys = (p) => [...new Set(p.days.flatMap((d) => (d.planned || d.items || []).map((x) => x.key)))], a = keys(from), b = keys(to);
    const list = (label, ks) => (ks.length ? `${label}: ${listText(ks.map((k) => EX[k].name))}.` : "");
    return [list("New", b.filter((k) => !a.includes(k))), list("Gone", a.filter((k) => !b.includes(k)))].filter(Boolean).join(" ") || "Its sets, order or days have changed.";
  },
  startPlan(plan) { log("start plan:", plan.title); Plans.carryTo(plan); Analytics.event("plan-start", { plan: Analytics.plan(plan) }); Plans.use(plan.example ? null : plan); },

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
      ${thumb(key)}
      <div><div class="ex-title">${esc(ex.name)}</div><div class="ex-meta">${esc(muscleList(m.main))} · ${ex.level === "beginner" ? "Beginner" : "Intermediate"}</div></div>
      ${Figure.slot("badge", m, muscleList(m.main))}<span class="chev">›</span></button>`;
  },



  /* ---------- home */
  home() {
    const plan = Plans.current;
    $("week-empty").hidden = !!plan;
    for (const id of ["week-hero", "plan-update", "days", "plan-card"]) $(id).hidden = !plan;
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
    const key = JSON.stringify([plan.link, Swaps.of(plan), log.length, log[log.length - 1]?.at, new Date(now).toDateString()]);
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
      else if (b) { const d = s.done[+b.dataset.done]; this.openDay(d.day, "home", plan, `Done · ${this.when(d.at)}`, true, d.at); }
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
    const update = Plans.offer();
    $("plan-update").innerHTML = update ? `<button class="menu-row" id="pu-open">${MENU_ICONS.ai}<span><b>This plan has a new version</b>
      <small>See what's changed and switch to it</small></span><span class="chev">›</span></button>` : "";
    if (update) $("pu-open").onclick = () => this.confirmPlan(this.programPlan(update));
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
    $("home-sheet").hidden = false; Back.arm();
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
    $("plan-menu").hidden = false; Back.arm();
  },

  /* ---------- create or change a plan with an AI */
  // Your week as you do it, for the AI that changes it: with the exercises you made easier or harder
  linkAsDone(plan) {
    return plan.days.some((d) => d.items.some((i) => i.planned)) ? planLink({ title: parsePlan(plan.link).plan.title, days: plan.days }) : plan.link;
  },
  create(change, link = Plans.current && this.linkAsDone(Plans.current)) {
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
    $("fix-home").onclick = () => { history.replaceState(history.state, "", location.pathname + location.search); Plans.boot(); };
    this.show("fix");
  },

  /* ---------- day */
  // from: the screen its back button returns to (your week, or the plan being previewed)
  // `again`: a session finished this round, opened from This round (doneAt: when it was finished)
  openDay(day, from = "home", plan = Plans.current, when = DAY_NAMES[day.d], again = false, doneAt = null) {
    this.dayFrom = from; this.dayAgain = again; this.dayDoneAt = doneAt;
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
      ${thumb(entry.key, Workout.variantOf(entry.key))}
      <div><div class="ex-title">${esc(ex.name)}</div><div class="ex-meta">${esc(this.amount(entry.dose))} · ${esc(muscleList(m.main))}</div>${this.insteadOf(entry.item)}</div>
      ${Figure.slot("badge", m, muscleList(m.main))}<span class="chev">›</span></button>`;
  },
  // An exercise you made easier or harder says what the plan asked for
  insteadOf(item) { return item?.planned && item.planned.key !== item.key ? `<div class="ex-meta">In place of ${esc(EX[item.planned.key].name)}</div>` : ""; },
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
    // Only phones mirror to a TV; the tip sits where you're about to start, in that phone's own words
    const tv = HomeScreen.ios() ? "turn off Rotation Lock, hold the phone sideways, then Control Center → Screen Mirroring"
      : HomeScreen.android() ? "turn on Auto-rotate, hold the phone sideways, then swipe down from the top and tap Cast (Smart View on a Samsung)" : "";
    if (tv) $("day-body").insertAdjacentHTML("beforeend", `<p class="note tv-tip">Want it bigger? Mirror your phone to a TV: ${tv}.</p>`);
    this.markDone(label);
    $("day-body").onclick = (e) => {
      const f = e.target.closest(".fig-toggle");
      if (f) { Figure.choose(f.dataset.kind); return this.redrawDayMuscles(); }
      const r = e.target.closest(".ex-row"); if (r) { const x = this.rows[+r.dataset.r]; this.preview(x.key, x.dose); }
    };
    this.dayKit();
    Figure.paint($("day-body"));
    this.fitMuscleKey();
  },
  // A session done on another device (or without the app) can be ticked off here, so your week moves
  // on: a quiet line at the end of a day still to come in your week; a marked one can be undone from
  // This round. Walks and other activities are never ticked off (My week).
  markDone(label) {
    const W = Workout, day = W.day;
    if (this.dayFrom !== "home" || W.plan !== Plans.current || day.kind === "activity") return;
    const marked = this.dayAgain && History.all().some((e) => e.marked && e.at === this.dayDoneAt);
    if (this.dayAgain && !marked) return;
    $("day-body").insertAdjacentHTML("beforeend", marked
      ? `<p class="note mark-done">You marked this as done. <button class="link" id="day-unmark">Undo</button></p>`
      : `<p class="note mark-done">Did this on another device? <button class="link" id="day-mark">Mark it as done</button></p>`);
    const home = () => { W.day = null; this.show("home"); };
    if (marked) $("day-unmark").onclick = () => { History.unmark(this.dayDoneAt); home(); };
    else $("day-mark").onclick = () => {
      History.add({ day: label, at: Date.now(), mins: 0, plan: planId(W.plan), i: W.plan.days.indexOf(day), marked: true });
      home();
    };
  },
  // What the day needs, from its own exercises (with the demos chosen for them): "You'll need dumbbells
  // and an adjustable bench" under the title; the warm-up and cool-down headers add what they need on top
  // (the cool-down: "a wall and a cushion"). Redone in place when the day shows
  // again, since a preview may have switched an exercise to a demo with other kit.
  dayKit() {
    const W = Workout, day = W.day, all = W.parts(day), names = (ks) => listText(ks.map((k) => KIT[k].name));
    const kit = (entries, have) => kitFor(entries.map((e) => ({ key: e.key, vi: W.variantOf(e.key) })), have);
    const main = kit(all.main), line = $("day-kit");
    line.hidden = day.kind === "activity";
    line.textContent = [main.need.length ? `You'll need ${names(main.need)}` : "No equipment needed",
      main.optional.length ? `${listText(main.optional.map((k) => (k === "dumbbells" && main.need.includes("dumbbell") ? "a second dumbbell" : KIT[k].name)))} optional` : ""].filter(Boolean).join(" · ");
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

  /* ---------- player: Up next and the exercise */
  // Where you are, said by the screen alone: "Exercise 2 of 6", "Warm-up 3 of 5", "Cool-down 1 of 5"
  where(st) {
    const what = st.group === "warm" ? "Warm-up" : st.group === "cool" ? "Cool-down" : Workout.day?.kind === "stretch" ? "Stretch" : "Exercise";
    return `${what} ${st.n} of ${st.of}`;
  },
  // An exercise's quick facts. A preview shows each beside what it's about (level in the top line,
  // equipment under the target, joints with the safety line).
  facts(key, vi) {
    const v = variant(key, vi), joints = (l) => l.map((j) => JOINTS[j]).join(", ");
    return { level: v.level === "beginner" ? "Beginner" : "Intermediate",
      equip: kitText(key, vi),
      joints: [v.easyOn.length ? `Easy on ${joints(v.easyOn)}` : "", v.loads.length ? `Loads ${joints(v.loads)}` : ""].filter(Boolean).join(" · ") };
  },
  target(d) {
    return d.time ? `<b>${fmt(d.time)}</b>${d.perSide ? " each side" : d.moving ? "" : " hold"}`
      : `<b>${esc(d.reps)}${d.measure === "m" ? " m" : ""}</b> ${esc(d.unit)}`;
  },
  // the whole amount: "3 sets · 10–12 reps each side"
  amountPill(d) { return `<div class="target">${d.sets > 1 ? `${d.sets} sets · ` : ""}${this.target(d)}</div>`; },
  // what you need, with the note where the kit's set-up matters ("A dumbbell and a bench · set flat")
  kitLine(key, vi) {
    const v = variant(key, vi);
    if (!v.kit.length && !v.kitOptional.length) return "";
    return `${esc(kitText(key, vi))}${v.kitNote ? ` · <span class="note">${esc(v.kitNote)}</span>` : ""}`;
  },
  // A description line: the instruction, with its reason quieter; a mistake is named as one, then the fix
  lineHtml(part, l) {
    const [a, b] = lineParts(l);
    if (part === "watch") return `<span class="why">Mistake: ${esc(lowerFirst(a))}.</span> ${esc(upperFirst(b))}`;
    return b ? `${esc(a)}<span class="why">: ${esc(b)}</span>` : esc(a);
  },
  SECTIONS: { setup: "Set up", move: "Movement", watch: "Watch for", feel: "Feel" },
  // The description's sections, one line showing at a time (tap a section to see its lines, tap the
  // line for the next one); the line being spoken is shown as it's said. A preview's Movement opens
  // with what Up next would say: the kit, then the set-up (the coach says them in that order). A lone
  // section on the exercise screen needs no label row (named: false); Up next keeps "Set up" as its heading.
  // passing: the set-up too, but only while a film shows it (changing sides); its tab is there no longer than that.
  sections(st, parts, { named = true, merge = false, passing = false } = {}) {
    const vi = Workout.variantOf(st.key), d = describe(st.key, vi), kit = merge && SAY.kit(st.key, vi);
    const pre = merge ? [...(kit ? [kit.replace(/\.$/, "")] : []), ...d.setup] : [], nKit = kit ? 1 : 0;
    const lists = { setup: d.setup, move: [...pre, ...d.move, ...(d.rep ? [d.rep] : [])], watch: d.watch, feel: d.feel };
    const kind = (p, i) => (p !== "move" ? p : i < pre.length ? "setup" : i >= pre.length + d.move.length ? "rep" : "move");
    const shown = parts.filter((p) => lists[p].length), label = named || shown.length > 1;
    this.lines = Object.fromEntries(shown.map((p) => [p, lists[p].length]));
    if (passing) { this.lines.setup = d.setup.length; shown.unshift("setup"); }
    this.alias = { rep: ["move", pre.length + d.move.length], move: ["move", pre.length], ...(merge ? { kit: ["move", 0], setup: ["move", nKit] } : {}) };
    return `<div class="form">
      ${label ? `<div class="tabs" id="tabs" role="tablist">${shown.map((p) => `<button role="tab" data-sec="${p}"${passing && p === "setup" ? ' data-passing="1" hidden' : ""}>${this.SECTIONS[p]}</button>`).join("")}<span class="dots" id="dots"></span></div>` : ""}
      ${shown.map((p) => `<ul class="cues" data-sec="${p}">${lists[p].map((l, i) => `<li>${this.lineHtml(kind(p, i), l)}</li>`).join("")}</ul>`).join("")}
    </div>`;
  },
  wireSections() {
    if (!this.lines || !Object.keys(this.lines).length) return;
    if ($("tabs")) $("tabs").onclick = (e) => { const b = e.target.closest("button[data-sec]"); if (b) this.pick(b.dataset.sec, 0); };
    for (const ul of $("panel").querySelectorAll(".cues")) ul.onclick = () => this.pick(ul.dataset.sec, this.cueIdx + 1);
    this.pickedAt = 0;
    this.showLine(Object.keys(this.lines)[0], 0, true);
  },
  pick(sec, i) { this.pickedAt = Date.now(); this.showLine(sec, i, true); },
  // The line the coach is saying: a part of the description (a rep line, a preview's set-up), in its section
  showPart(part, i, restart) {
    const [sec, off] = this.alias?.[part] || [part, 0];
    this.showLine(sec, off + i, restart);
  },
  // Up next, as a lesson comes to its Focus: that, in place of the sections, until the next line shows
  showFocus() { $("taught")?.classList.add("focusing"); },
  showLine(sec, i, restart) {
    if (!this.lines?.[sec]) return;
    $("taught")?.classList.remove("focusing");
    const n = this.lines[sec];
    this.sec = sec; this.cueIdx = (i + n) % n;
    for (const b of $("tabs")?.children || []) if (b.dataset.sec) { b.setAttribute("aria-selected", b.dataset.sec === sec); if (b.dataset.passing) b.hidden = b.dataset.sec !== sec; }
    for (const ul of $("panel").querySelectorAll(".cues")) {
      ul.hidden = ul.dataset.sec !== sec;
      [...ul.children].forEach((li, j) => li.classList.toggle("on", ul.dataset.sec === sec && j === this.cueIdx));
    }
    if ($("dots")) $("dots").innerHTML = n > 1 ? Array.from({ length: n }, (_, j) => `<i${j === this.cueIdx ? ' class="on"' : ""}></i>`).join("") : "";
    if (restart) this.restartCues();
  },
  restartCues() { clearInterval(this.cueTimer); this.cueTimer = setInterval(() => this.lines?.[this.sec] && this.showLine(this.sec, this.cueIdx + 1), 9000); },
  stopCues() { clearInterval(this.cueTimer); },
  head(st, v, extra) {
    return `<div class="head"><div class="head-text"><h2 class="name">${esc(v.name)}</h2>${extra}</div>
      ${Figure.slot("badge", v.muscles, muscleList(v.muscles.main))}</div>`;
  },
  buttons(list) {
    return `<div class="controls">${list.filter(Boolean).map(([id, label, primary, aria]) =>
      `<button class="ctl${primary ? " primary" : ""}" id="${id}"${aria ? ` aria-label="${aria}" title="${aria}"` : ""}>${label}</button>`).join("")}</div>`;
  },
  // two short lines, so a hold's five buttons fit an iPhone held sideways
  swapButton() { return Workout.canSwap() ? ["c-swap", "<small>Easier or<br>harder</small>", false, "Make it easier or harder"] : null; },
  prevButton() { return Workout.cur > 0 ? ["c-prev", "‹", false, "Previous"] : null; },

  // Up next: get ready for the next exercise while its demo plays. Its kit, then how to set up.
  next(st) {
    this.stopCues();
    const vi = Workout.variantOf(st.key), v = variant(st.key, vi), kit = this.kitLine(st.key, vi), warm = Workout.inWarmup();
    $("panel").innerHTML = `<div class="panel-body">
      <div class="context next"><span class="what">Up next · ${esc(this.where(st))}</span><span class="starts">Starts in <b id="clock"></b></span></div>
      ${this.head(st, v, `<div class="target-row">${this.amountPill(st.dose)}<span class="muscles">${esc(muscleList(v.muscles.main))}</span></div>`)}
      <i class="grow"></i>
      ${kit ? `<div class="need"><div class="label">You need</div><p>${kit}</p></div>` : ""}
      ${Film.on() ? `<div class="taught" id="taught">${this.sections(st, ["setup", "move", "watch", "feel"])}<div class="focus"><div class="label">Focus</div><p>${esc(describe(st.key, vi).focus)}</p></div></div>`
        : this.sections(st, ["setup"])}
      <i class="grow"></i>
      </div>
      ${this.buttons([this.prevButton(), warm ? ["c-skipwarm", "Skip warm-up"] : ["c-add", "+15s"], this.swapButton(), ["c-done", "I'm ready", true]])}`;
    this.wire();
    this.timer();
  },

  // The exercise: a counted one stays until All sets done; a hold runs its parts on this screen
  work(st) {
    const vi = Workout.variantOf(st.key), v = variant(st.key, vi), d = describe(st.key, vi), z = st.dose;
    const hold = z.time && !st.preview, f = st.preview && this.facts(st.key, vi), warm = Workout.inWarmup();
    const context = st.preview ? `${f.level}`
      : `<span class="what">${esc(this.where(st))}</span>${!hold && z.sets > 1 && z.rest ? `<span class="rest-line"><span class="sep"> · </span>${esc(restText(z.rest))}</span>` : ""}`;
    const amount = hold ? `<div class="hold" id="hold"><span class="clock" id="clock"></span><span class="hold-side"><span class="state" id="hold-state"></span><span class="sub" id="hold-sub"></span></span></div>`
      : `<div class="target-row">${this.amountPill(z)}<span class="muscles">${esc(muscleList(v.muscles.main))}</span></div>`;
    $("panel").innerHTML = `<div class="panel-body">
      <div class="context">${context}</div>
      ${this.head(st, v, amount)}
      <i class="grow"></i>
      <div class="focus"><div class="label">Focus</div><p>${esc(d.focus)}</p></div>
      ${this.sections(st, ["move", "watch", "feel"], { named: false, merge: !!st.preview, passing: hold && Film.on() })}
      <i class="grow"></i>
      <p class="safety">${esc(d.stop)}</p>
      ${f && f.joints ? `<p class="joints">${esc(f.joints)}</p>` : ""}
      </div>
      ${st.preview ? this.buttons([["c-done", "Close", true]])
        : this.buttons([this.prevButton(), warm ? ["c-skipwarm", "Skip warm-up"] : ["c-again", "Again"], hold && ["c-pause", "Pause"], this.swapButton(),
          ["c-done", hold ? "Skip ›" : z.sets > 1 ? "All sets done" : "Done ✓", true]])}`;
    this.wire();
    if (hold) this.part();
  },
  wire() {
    const st = Workout.step(), on = (id, f) => { if ($(id)) $(id).onclick = f; };
    on("c-prev", () => Workout.go(-1));
    on("c-skipwarm", () => Workout.skipWarmup());
    on("c-add", () => Workout.addTime(15));
    on("c-swap", () => this.swapSheet());
    // (in a hold the lesson would talk over its clock: the coach says it, as beside any demo)
    on("c-again", () => { if (Film.on() && !Workout.holding()) return Film.again(); Voice.plan(Narration.again(st)); this.showPart("move", 0, true); });
    // a hold: while you change sides or rest, +15s and I'm ready; while you hold, Pause and Skip
    on("c-pause", () => (Workout.timer.phase === "hold" ? Workout.togglePause() : Workout.addTime(15)));
    const done = st.preview ? () => Workout.exit() : st.type === "next" || st.seq ? () => (Workout.timer.phase === "hold" ? Workout.skipPart() : Workout.ready())
      : () => { Beep.done(); Workout.go(1); };
    // The main button stays in place as its meaning changes, so the second half of a double tap, or a tap just as a
    // count runs out, would skip what has only just come up: for half a moment after a change it doesn't listen
    on("c-done", (e) => { if (!e.isTrusted || performance.now() - this.doneNew > 500) done(); });
    this.doneNew = performance.now();
    this.wireSections();
    Figure.paint($("panel"));
  },
  // A hold's part has begun: what it is, which side and set
  part() {
    const st = Workout.step(), p = Workout.part();
    if (!p || !$("hold-sub")) return;
    $("hold-sub").textContent = [p.side, st.dose.sets > 1 && `Set ${p.set} of ${st.dose.sets}`].filter(Boolean).map((s) => s.replaceAll(" ", "\u00a0")).join(" · ");   // too narrow: it breaks between the two
    this.timer();
  },
  timer() {
    const t = Workout.timer;
    if (!t.phase || !$("clock")) return;
    $("clock").textContent = fmt(Math.ceil(t.left));
    if (t.phase === "next") return;
    const p = Workout.part(), getIn = variant(Workout.step().key, Workout.variantOf(Workout.step().key)).getIn;
    $("hold").classList.toggle("ready", t.phase !== "hold");
    const state = t.paused ? "Paused" : t.phase === "hold" ? (Workout.step().dose.moving ? "Keep going" : "Hold") : t.phase === "swap" ? "Change sides" : t.left > getIn ? "Rest" : "Get in position";
    if ($("hold-state").textContent !== state) $("hold-state").textContent = state;
    this.holdButtons(p);
  },
  // A hold's two buttons follow its part: +15s / I'm ready while you change sides or rest, then Pause / Skip
  holdButtons() {
    const t = Workout.timer, b = $("c-pause"), done = $("c-done");
    if (!b) return;
    const [left, right] = t.phase === "hold" ? [t.paused ? "Resume" : "Pause", "Skip ›"] : ["+15s", "I'm ready"];
    if (b.textContent !== left) b.textContent = left;
    if (done.textContent !== right) { done.textContent = right; this.doneNew = performance.now(); }
  },
  pauseButton() { this.timer(); },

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

  // Easier or harder: what this exercise can become, with the clock paused while you choose
  swapSheet() {
    const W = Workout, st = W.step(), o = Swaps.options(W.plan, W.day, st.item), t = W.timer, wasPaused = t.paused, held = Film.onClock() && Film.pause();
    if (t.phase) { t.paused = true; this.pauseButton(); }
    const same = (dir) => (st.dose.time ? (dir < 0 ? "Shorter hold" : "Longer hold") : st.dose.measure === "m" ? (dir < 0 ? "Shorter walk" : "Longer walk") : dir < 0 ? "Fewer reps" : "More reps");
    const choices = [...o.easier, ...o.harder, ...(o.back ? [o.back] : [])];
    const opt = (c, title, note) => `<button class="menu-opt" data-c="${choices.indexOf(c)}"><span><b>${esc(title)}</b><small>${esc([this.amount(c.dose), note].filter(Boolean).join(" · "))}</small></span></button>`;
    const kit = (c) => { const k = kitText(c.key, W.variantOf(c.key)); return k === "No equipment" ? "" : k; };
    const col = (label, list, dir, load) => `<div><div class="label">${label}</div><div class="menu-opts">
      ${list.map((c) => (c.key === st.key ? opt(c, same(dir)) : opt(c, EX[c.key].name, kit(c)))).join("")}</div>
      ${o.load ? `<p class="note">${load[o.load]}</p>` : list.length ? "" : `<p class="note">Nothing ${label.toLowerCase()} in the app yet</p>`}</div>`;
    $("swap-now").textContent = `Now: ${variant(st.key, W.variantOf(st.key)).name}, ${this.amount(st.dose)}. Your choice is kept for next time.`;
    $("swap-opts").innerHTML = col("Easier", o.easier, -1, { weight: "Or use less weight", band: "Or use a lighter band" })
      + col("Harder", o.harder, 1, { weight: "Or use more weight", band: "Or use a stronger band" });
    $("swap-back").innerHTML = o.back ? `<button class="link" data-c="${choices.indexOf(o.back)}">Back to the plan's ${esc(EX[o.back.key].name)}, ${esc(this.amount(o.back.dose))}</button>` : "";
    const close = (choice) => {
      $("swap-sheet").hidden = true;
      if (t.phase) { t.paused = wasPaused; this.pauseButton(); }
      if (choice) W.swap(choice);
      if (held && Film.still) Film.resume();
    };
    $("swap-keep").onclick = () => close();
    $("swap-sheet").onclick = (e) => {
      const b = e.target.closest("[data-c]");
      if (b) close(choices[+b.dataset.c]); else if (e.target === $("swap-sheet")) close();
    };
    $("swap-sheet").hidden = false;
  },

  // ✕ closes a preview (or a finished workout) at once; mid-workout it asks first, with the clock paused
  exitButton() {
    if (Workout.preview || !$("finished").hidden) return Workout.exit();
    const t = Workout.timer, wasPaused = t.paused, held = Film.onClock() && Film.pause();
    if (t.phase) { t.paused = true; this.pauseButton(); }
    const close = (leave) => {
      $("exit-sheet").hidden = true;
      if (leave) return Workout.exit();
      if (t.phase) { t.paused = wasPaused; this.pauseButton(); }
      if (held) Film.resume();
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

    const beep = await Promise.resolve(Beep.play(880, 0.2)).then(() => "", (e) => e.name);
    note(!beep, `beep plays${beep ? ` (no: ${beep})` : ""}`);

    Video.load();
    for (const until = performance.now() + 10000; !window.YT?.Player && performance.now() < until;) await wait(250);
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
$("day-back").onclick = () => {
  Workout.day = null;
  // a plan you tried a day of, and made an exercise easier or harder in: its preview lists the new one
  if (UI.dayFrom === "plan-view" && UI.viewStale) return UI.planView(UI.viewId);
  UI.show(UI.dayFrom);
};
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
$("vid-prev").onclick = () => Video.choose(Video.idx - 1);
$("vid-next").onclick = () => Video.choose(Video.idx + 1);
$("vid-restart").onclick = () => Video.restart();
$("film-tap").onclick = () => Film.tap();
$("film-again").onclick = () => Film.restart();
$("voice-btn").onclick = () => Sound.set(Sound.mode === "coach" ? "off" : "coach");
$("sound-btn").onclick = () => Sound.set(Sound.mode === "video" ? "coach" : "video");
$("diag-open").onclick = () => {
  $("diag").hidden = !$("diag").hidden; Diagnostics.render();
  if (!$("diag").hidden) $("diag").scrollIntoView({ block: "start" });   // it opens below the last line of the page, out of sight
};
$("diag-clear").onclick = () => { Diag.clear(); Diagnostics.render(); };
$("diag-copy").onclick = () => Diagnostics.copy();
$("diag-check").onclick = () => Diagnostics.phoneCheck();

log("--- page loaded", navigator.userAgent.replace(/^Mozilla\/5.0 /, ""), "standalone:", !!navigator.standalone);
Voice.load();
Plans.boot();
Analytics.event("open", { from: HomeScreen.standalone() ? "home screen" : "browser", plan: Plans.current ? Analytics.plan(Plans.current) : "none" });
Figure.load();
if (QUERY.has("debug")) debugBar();
if (TEST_MODE) document.body.appendChild(Object.assign(document.createElement("script"), { src: "tests/selftest.js" }));
if (REVIEW_MODE) document.body.appendChild(Object.assign(document.createElement("script"), { src: "tests/review.js" }));
