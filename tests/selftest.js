/* Automated self-test. Open index.html?selftest (loaded only in that mode; ?selftest=manual waits for SELFTEST.run()).

   Plays every session end to end on a virtual clock (time jumps straight to the next timer,
   so a 45-minute workout takes well under a second), with the voice clips and YouTube
   replaced by silent stand-ins. It "presses Done" whenever the coach has finished talking,
   then checks what was said on every step. Also: the coach's timing on every plan, played by
   people who tap early or at random; sound-button scenarios and on-screen fit.

   Results: window.SELFTEST.report (short text; also shown on the page) once SELFTEST.done is true.
*/
(() => {
  /* ---------- virtual clock */
  const rawTimeout = window.setTimeout.bind(window);
  let vnow = Date.now(), nextId = 1;
  const timers = new Map();
  Date.now = () => vnow;
  window.setTimeout = (f, ms = 0, ...a) => { const id = nextId++; timers.set(id, { at: vnow + Math.max(0, ms), f, a, every: 0 }); return id; };
  window.setInterval = (f, ms = 0, ...a) => { const id = nextId++; timers.set(id, { at: vnow + Math.max(1, ms), f, a, every: Math.max(1, ms) }); return id; };
  window.clearTimeout = window.clearInterval = (id) => timers.delete(id);
  const macrotask = () => new Promise((r) => { const ch = new MessageChannel(); ch.port1.onmessage = () => r(); ch.port2.postMessage(0); });
  let fired = 0;
  async function step() {                       // run the next due timer, let promises settle
    let id = null, t = null;
    for (const [k, v] of timers) if (!t || v.at < t.at) { id = k; t = v; }
    if (!t) { vnow += 100; await macrotask(); return; }
    vnow = Math.max(vnow, t.at);
    if (t.every) t.at += t.every; else timers.delete(id);
    try { t.f(...t.a); } catch (e) { T.errors.push(e.message); }
    await Promise.resolve(); await Promise.resolve();
    if (++fired % 300 === 0) await macrotask();
  }
  async function until(pred, maxSec) { const end = vnow + maxSec * 1000; while (!pred() && vnow < end) await step(); return pred(); }
  const settle = (sec) => until(() => false, sec);

  /* ---------- silent stand-ins */
  const textById = Object.fromEntries(allPhrases().map((t) => [clipId(t), t]));
  // T.delay: how long a clip takes to start, in ms (a number, or a function of its text): a phone's network.
  // Infinity never starts. T.said lists what was heard: a clip counts from the moment it starts (t), and notes
  // where the workout was when the coach asked for it (step, pi, phase, left, into).
  const T = { said: [], overlaps: [], overVideo: [], beepsOver: [], cuts: [], deviceSpeech: [], errors: [], playingUntil: 0, playingText: "", delay: 0, plays: 0 };
  // when whoever is talking, the coach's clips or a film's own sound (FM), stops, and what they're saying
  const talkUntil = () => Math.max(T.playingUntil, FM.until), talkText = () => (FM.until > T.playingUntil ? FM.text : T.playingText);
  Voice.el.play = function () {
    if (this.src.startsWith("data:")) return Promise.resolve();
    const id = this.src.split("/").pop().replace(".m4a", ""), dur = Voice.manifest[id] || 1, text = textById[id];
    // the clip before this one was still being said: talked over, which is how a clip cut short by the next one shows
    if (Date.now() < talkUntil() - 50) T.overlaps.push(`step ${Workout.cur + 1}: "${text}" over "${talkText()}"`);
    const el = this, n = ++T.plays, delay = typeof T.delay === "function" ? T.delay(text) : T.delay;
    // where the workout was when the coach asked for the clip (a slow start is the network's, not the coach's timing)
    const tm = Workout.timer, asked = { step: Workout.cur, pi: Workout.pi, phase: tm.phase, left: tm.left, into: tm.total - tm.left };
    const begin = () => {
      if (n !== T.plays) return;                  // stopped, or another clip asked for, before it started
      if (!FY.muted && FY.state === 1) T.overVideo.push(`step ${Workout.cur + 1}: "${text}" over the demo's own voice`);
      T.playingUntil = Date.now() + dur * 1000; T.playingText = text;
      T.said.push({ ...asked, step: Workout.cur, text: text || "?" + id, t: Date.now(), dur });
      el.onplaying && el.onplaying();
      setTimeout(() => { if (n === T.plays && T.playingUntil) { T.playingUntil = 0; el.onended && el.onended(); } }, dur * 1000);
    };
    if (!delay) begin(); else if (delay !== Infinity) setTimeout(begin, delay);
    return Promise.resolve();
  };
  // a clip stopped before its end was cut off mid-sentence
  Voice.el.pause = () => { if (Date.now() < T.playingUntil - 50) T.cuts.push(`step ${Workout.cur + 1}: "${T.playingText}"`); T.playingUntil = 0; T.plays++; };
  // each line remembers the step (and part of a hold) it was planned for: a line said after its step moved on shows
  const realPlan = Voice.plan;
  Voice.plan = function (lines) { lines.forEach((l) => l && Object.assign(l, { _step: Workout.cur, _pi: Workout.pi })); return realPlan.call(this, lines); };
  speechSynthesis.speak = (u) => { T.deviceSpeech.push(u.text); setTimeout(() => u.onend && u.onend(), 1500); };
  // a countdown beep while the coach is talking sounds like an interruption (checked by coachTimingCheck)
  Beep.play = (freq) => { if (freq === 660 && Date.now() < talkUntil() - 50) T.beepsOver.push(`step ${Workout.cur + 1}: a 3-2-1 beep over "${talkText()}"`); };
  // the hiss that keeps a TV's sound link open (soundLinkCheck), and any use of Web Audio, which makes iPhones stutter
  Link.el = { src: "", paused: true, play() { this.paused = false; return Promise.resolve(); }, pause() { this.paused = true; } };
  Beep.el.play = () => Promise.resolve();
  T.webAudio = 0;
  for (const name of ["AudioContext", "webkitAudioContext"]) if (window[name]) window[name] = class { constructor() { T.webAudio++; } };
  window.addEventListener("error", (e) => T.errors.push(e.message));

  // YouTube stand-in that behaves like an embedded player in a browser:
  //  - clips take FY.delay ms to start
  //  - FY.policy "block": unMute() is ignored (like iPhones / Firefox) until the user taps the
  //    video's own speaker (FY.userUnmute); after that the iframe may play sound for later clips
  window.YT = { PlayerState: { UNSTARTED: -1, ENDED: 0, PLAYING: 1, PAUSED: 2, BUFFERING: 3, CUED: 5 } };
  //  - FY.stall: that many loads get stuck buffering for good (as a real stream sometimes does)
  const FY = { policy: "allow", delay: 300, state: -1, muted: true, activated: false, timer: null, stall: 0, loads: 0 };
  //  - it keeps time: FY.time() is the second of the video on screen; FY.seeks, every jump { t, at }
  FY.at = FY.t0 = 0; FY.seeks = [];
  FY.time = () => FY.at + (FY.state === 1 ? (Date.now() - FY.t0) / 1000 : 0);
  const rest = (s, at = FY.time()) => { FY.at = at; FY.t0 = Date.now(); FY.state = s; };
  const setState = (s) => { rest(s); Video.onState(s); };
  FY.userUnmute = () => { FY.activated = true; FY.muted = false; };
  FY.reset = (o = {}) => Object.assign(FY, { policy: "allow", delay: 300, muted: true, activated: false, seeks: [] }, o);
  Video.yt = {
    loadVideoById({ startSeconds }) {
      clearTimeout(FY.timer); setState(-1); FY.at = startSeconds || 0; FY.loads++;
      if (FY.stall > 0) { FY.stall--; setState(3); } else FY.timer = setTimeout(() => setState(1), FY.delay);
    },
    mute() { FY.muted = true; },
    unMute() {
      if (!(FY.policy === "allow" || FY.activated)) return;
      // the demo's voice comes in while the coach is still talking: two voices at once (checked by coachTimingCheck)
      if (FY.muted && Date.now() < talkUntil() - 50) T.overVideo.push(`step ${Workout.cur + 1}: the demo's voice came in over "${talkText()}"`);
      FY.muted = false;
    },
    isMuted: () => FY.muted, getPlayerState: () => FY.state,
    playVideo() { if (FY.state !== 1) { clearTimeout(FY.timer); FY.timer = setTimeout(() => setState(1), FY.delay); } },
    pauseVideo() { rest(2); }, stopVideo() { clearTimeout(FY.timer); rest(5); }, setVolume() {},
    getCurrentTime: () => FY.time(),
    seekTo(t) { FY.seeks.push({ t, at: Date.now() }); rest(FY.state, t); if (FY.state === 1) { setState(3); clearTimeout(FY.timer); FY.timer = setTimeout(() => setState(1), 300); } },
  };
  Video.ready = true;

  // Our own films' stand-in: the players, keeping time on the virtual clock. A lesson that's playing with its sound
  // on says its lines (lesson.json) as it reaches them, into the same T.said as the coach's clips, so every check on
  // lines cut off, talked over or missing holds for films too. FM.delay: how long a film takes to arrive (ms);
  // A sentence you pause isn't cut if the film says it again when it goes on (FM.paused).
  // FM.fail: it never does ("all", or a file's name); FM.refuse: the browser won't play it with sound (it pauses it, and refuses to go on)
  const FM = { data: {}, delay: 200, fail: null, refuse: false, until: 0, text: "", line: null, paused: null, talker: null, timer: null };
  FM.reset = (o = {}) => { Film.held.clear(); Object.assign(FM, { delay: 200, fail: null, refuse: false, paused: null }, o); };
  Film.get = (key, name) => new Promise((yes, no) => setTimeout(() => (FM.fail === "all" || FM.fail === name ? no(new Error(`${name}: 404`))
    : yes(name.endsWith(".json") ? FM.data[key] : `film:${key}/${name}`)), FM.delay));
  for (const el of Film.players) {
    const m = { src: "", at: 0, t0: 0, on: false, muted: !Film.lessons.includes(el), frozen: false };
    const time = () => m.at + (m.on && !m.frozen ? (Date.now() - m.t0) / 1000 : 0), key = () => m.src.match(/^film:(\w+)\/lesson/)?.[1];
    // a lesson and a getting-in come to an end (the loop runs on)
    const ends = () => (key() ? FM.data[key()].seconds : FM.data[m.src.match(/^film:(\w+)\/getin/)?.[1]]?.getin);
    // something changed (play, pause, a jump, the sound): a line it stops mid-way was cut; then the next line is due
    const changed = (f) => {
      const t = time(), was = FM.talker === el && Date.now() < FM.until - 50;
      f(t); m.t0 = Date.now();
      clearTimeout(m.end);
      if (m.on && !m.frozen && ends()) m.end = setTimeout(() => { m.at = ends(); m.on = false; el.onended?.(); }, (ends() - m.at) * 1000);
      const heard = m.on && !m.muted && !m.frozen && key();
      if (was && !(heard && Math.abs(m.at - t) < 0.01)) { const cut = `step ${Workout.cur + 1}: "${FM.text}" (film)`; if (Film.still) FM.paused = { cut, line: FM.line }; else T.cuts.push(cut); }
      if (FM.talker === el && !(was && heard && Math.abs(m.at - t) < 0.01)) FM.until = 0;
      if (FM.talker === el || heard) { clearTimeout(FM.timer); FM.talker = el; if (heard) next(); }
    };
    const next = (from = time() - 0.02) => {
      const l = FM.data[key()].lines.find((x) => x.at >= from);
      if (l) FM.timer = setTimeout(() => {
        if (Date.now() < talkUntil() - 50) T.overlaps.push(`step ${Workout.cur + 1}: "${l.text}" (film) over "${talkText()}"`);
        if (!FY.muted && FY.state === 1) T.overVideo.push(`step ${Workout.cur + 1}: "${l.text}" (film) over the demo's own voice`);
        if (FM.paused && l.at >= FM.paused.line.at) { if (l !== FM.paused.line) T.cuts.push(FM.paused.cut); FM.paused = null; }
        FM.until = Date.now() + (l.until - l.at) * 1000; FM.text = l.text; FM.line = l;
        T.said.push({ film: true, clip: l.clip, step: Workout.cur, pi: Workout.pi, phase: Workout.timer.phase, left: Workout.timer.left, text: l.text, t: Date.now(), dur: l.until - l.at });
        next(l.at + 0.01);
      }, (l.at - time()) * 1000);
    };
    el.getAttribute = (n) => (n === "src" ? m.src || null : Element.prototype.getAttribute.call(el, n));
    Object.defineProperties(el, {
      src: { get: () => m.src, set: (v) => changed(() => { m.src = v; m.at = 0; m.on = false; }) },
      currentTime: { get: time, set: (v) => changed(() => { m.at = v; }) },
      muted: { get: () => m.muted, set: (v) => { if (v !== m.muted) changed((t) => { m.at = t; m.muted = v; if (FM.refuse && !v) m.on = false; }); } },
      paused: { get: () => !m.on }, readyState: { get: () => (m.src ? 4 : 0) },
      frozen: { set: (v) => changed((t) => { m.at = t; m.frozen = v; }) },        // it stands still, and says nothing about it
    });
    el.play = () => {
      if (!m.src.startsWith("film:")) return Promise.resolve();
      if (FM.refuse && !m.muted) { changed((t) => { m.at = t; m.on = false; }); return Promise.reject(Object.assign(new Error("no"), { name: "NotAllowedError" })); }
      changed((t) => { m.at = t; m.on = true; }); el.onplaying?.();
      return Promise.resolve();
    };
    el.pause = () => { if (m.on) changed((t) => { m.at = t; m.on = false; }); };
  }
  // the films' own timings, fetched before any test
  const ready = () => Promise.all(Object.keys(EX).filter((k) => EX[k].film).map(async (k) => { FM.data[k] = await fetch(`films/${k}/lesson.json`, { cache: "no-store" }).then((x) => x.json()); }));
  // Films that don't exist yet: with them, f runs as if these exercises had theirs, saying the library's text
  const standIn = (key) => {
    const d = describe(key, 0), z = dose(key), L = lineOf(key, 0), len = (t) => Voice.manifest[clipId(t)];
    const lines = [["next", SAY.nextUp()], ["name", SAY.name(key, 0)], ["works", SAY.works(key, 0)], ...(SAY.kit(key, 0) ? [["kit", SAY.kit(key, 0)]] : []),
      ...["setup", "move"].flatMap((p) => d[p].map((_, i) => [p + i, L(p, i)])), ...(d.rep ? [["rep", L("rep", 0)]] : []), ...d.feel.map((_, i) => ["feel" + i, L("feel", i)]),
      ...(d.watch.length ? [["watch0", L("watch", 0)]] : []), ["remember", SAY.remember()], ["key", SAY.key(key, 0)]];
    let t = 0.4;
    const placed = lines.map(([clip, text]) => { const at = t; t += len(text); const l = { at, until: t, clip, text }; t += /[.!?]$/.test(text) ? 0.5 : 0.1; return l; });
    return { seconds: t + 1, loop: 24, ...(z.time ? { getin: Math.min(EX[key].getIn, EX[key].swap || 20) } : {}), lines: placed,
      getinWords: [{ at: 3, until: 6, title: "In", line: "setup1" }, { at: 8, until: 11, title: "Then", line: "move0" }], loopWords: [{ at: 1, until: 4, title: "Breathe" }] };
  };
  const withFilms = async (keys, f) => {
    const had = keys.map((k) => [k, EX[k].film, FM.data[k]]);    // one of them may have its own by now
    keys.forEach((k) => { EX[k].film = true; FM.data[k] = standIn(k); });
    try { return await f(); } finally { T.onTick = null; Workout.exit(); had.forEach(([k, film, data]) => { delete EX[k].film; delete FM.data[k]; if (film) { EX[k].film = film; FM.data[k] = data; } }); FM.reset(); }
  };
  // The other way round: f runs on the YouTube demos alone, whichever exercises have films by now
  const filmed = () => Object.keys(EX).filter((k) => EX[k].film);
  const withoutFilms = async (f, keys = filmed()) => {    // these exercises with their YouTube demo only
    const had = keys.map((k) => [k, EX[k].film]);
    had.forEach(([k]) => { delete EX[k].film; }); Workout.exit(); Video.key = null;
    try { return await f(); } finally { Workout.exit(); had.forEach(([k, film]) => { if (film) EX[k].film = film; }); Video.key = null; }
  };
  const realTick = Workout.tick;
  Workout.tick = function () { realTick.call(this); if (this.tickId) T.onTick?.(); };
  // Which demo an exercise opens with: YouTube's number vi, or its film (null), as if chosen before
  const demoIs = (key, vi) => { store.set("demos", vi ? { [key]: vi } : {}); store.set("noFilm", vi == null ? {} : { [key]: true }); };
  const taught = (key) => Video.filmFirst(key);    // our own film teaches it

  const openDay = (i) => UI.openDay(Plans.current.days[i]);
  const useSound = (mode) => { Sound.mode = mode; UI.soundButtons(); };

  /* ---------- what each step must say */
  const lineOf = (key, vi) => (part, i) => SAY.line(key, part, i, vi);
  // the walkthrough on an exercise: the movement (and what one rep is), where to feel it, one mistake, the Focus
  function walkthrough(key, vi) {
    const d = describe(key, vi), L = lineOf(key, vi);
    return [...d.move.map((_, i) => L("move", i)), ...(d.rep ? [L("rep", 0)] : []), ...d.feel.map((_, i) => L("feel", i)),
      ...(d.watch.length ? [L("watch", 0)] : []), SAY.remember(), SAY.key(key, vi)];
  }
  function expected(st) {
    const vi = Workout.variantOf(st.key), d = describe(st.key, vi), z = st.dose, L = lineOf(st.key, vi), film = taught(st.key);
    if (film && st.type === "work") return [];   // its lesson has said it all
    if (st.type === "next")   // Up next: what, what it works, the kit, the set-up (and with a film, the walkthrough), how much
      return [...(film ? walkthrough(st.key, vi) : []), SAY.name(st.key, vi), ...(z.sets > 1 ? [SAY.sets(z.sets)] : []), SAY.target(z), SAY.works(st.key, vi),
        ...(SAY.kit(st.key, vi) ? [SAY.kit(st.key, vi)] : []), ...d.setup.map((_, i) => L("setup", i))];
    if (!z.time) return walkthrough(st.key, vi);
    // a hold: Go, Ten seconds left on a long enough hold, Switch sides; the walkthrough as far as the holding
    // time allows (the movement always; the Focus once there's a minute and a half of holding)
    const holds = z.sets * (z.perSide ? 2 : 1), all = walkthrough(st.key, vi);
    return [SAY.go(), ...(z.time >= 30 ? [SAY.tenLeft()] : []), ...(z.perSide ? [SAY.switchSides()] : []), L("move", 0),
      ...(holds * z.time >= 90 ? all.slice(-2) : [])];
  }

  /* ---------- a whole session, tapping the main button like a person would */
  async function runSession(day, opts) {
    const fails = [];
    Object.assign(T, { said: [], overlaps: [], cuts: [], deviceSpeech: [], errors: [] });
    FY.reset(); useSound("coach"); demoIs();
    UI.openDay(day); Workout.start(opts);
    const W = Workout, n = W.steps.length;
    let lastCur = -1, lastPi = -1, stepStart = 0;
    while ($("finished").hidden) {
      await step();
      const st = W.step(), v = variant(st.key, W.variantOf(st.key));
      if (W.cur !== lastCur || W.pi !== lastPi) {
        // a hold gives its own time to get into position (its Up next) and to change sides (swap), never less
        const want = st.type === "next" ? (st.dose.time ? v.getIn : 0) : W.part()?.kind === "swap" ? v.swap : 0;
        if (want && !(W.timer.left > want - 1)) fails.push(`step ${W.cur + 1} ${st.key}${W.part() ? ` ${W.part().kind}` : ""}: ${Math.round(W.timer.left)} s to get in position, not ${want}`);
        if (W.cur !== lastCur) stepStart = Date.now();
        lastCur = W.cur; lastPi = W.pi;
      }
      if ((Date.now() - stepStart) / 1000 > 1500) { fails.push(`step ${W.cur + 1} stuck`); W.go(1); continue; }
      // All sets done once the coach has had its say
      if (st.type === "work" && !st.dose.time && Voice.idle() && Date.now() - Voice.lastEnd > 1500) W.go(1);
    }
    await settle(5);
    W.steps.forEach((st, i) => {
      const said = T.said.filter((s) => s.step === i).map((s) => s.text);
      for (const m of expected(st)) if (!said.includes(m)) fails.push(`step ${i + 1} ${st.type} ${st.key}: missing "${m}"`);
    });
    if (!T.said.some((s) => s.text === SAY.done())) fails.push(`never said "${SAY.done()}"`);
    T.overlaps.forEach((o) => fails.push("overlap " + o));
    T.cuts.forEach((o) => fails.push("cut off " + o));
    T.deviceSpeech.forEach((t) => fails.push(`no recording for "${t}"`));
    T.errors.forEach((e) => fails.push("JS error " + e));
    $("done-close").click();
    return { name: opts.label, steps: n, lines: T.said.length, fails };
  }

  async function runPreviews() {
    const fails = [];
    demoIs();
    for (const key of Object.keys(EX)) {
      T.said = []; T.overlaps = [];
      Workout.startPreview(key);
      await until(() => Voice.idle() && !Film.teaching(), 120);
      const d = describe(key, 0), said = T.said.map((s) => s.text), want = [SAY.name(key, 0), ...(taught(key) ? [SAY.works(key, 0)] : []), ...(SAY.kit(key, 0) ? [SAY.kit(key, 0)] : []), ...d.setup.map((_, i) => SAY.line(key, "setup", i, 0)), ...walkthrough(key, 0)];
      if (JSON.stringify(said) !== JSON.stringify(want)) fails.push(`preview ${key}: said ${said.length}/${want.length} lines or wrong order`);
      T.overlaps.forEach((o) => fails.push(`preview ${key} overlap ${o}`));
      Workout.exit(); await settle(1);
      if (T.playingUntil) fails.push(`preview ${key}: voice kept playing after close`);
    }
    return { name: "Previews", steps: Object.keys(EX).length, lines: 0, fails };
  }

  /* ---------- Coach / Video buttons and the video's own speaker, the way a person uses them */
  async function runSoundScenarios() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    const saidSince = (n) => T.said.slice(n).map((x) => x.text);
    const on = (id) => $(id).classList.contains("on");
    const reset = async (mode, fy) => { Workout.exit(); FY.reset(fy); useSound(mode); Video.blocked = false; T.said = []; await settle(0.5); };
    const voiced = (k) => !!EX[k].videos[0].voice;
    const jumpTo = (key) => { Workout.cur = Workout.steps.findIndex((x) => x.key === key); Workout.render(); };
    check(!voiced("catcow") && voiced("revlungetwist") && voiced("inclinepress") && !voiced("sarow") && voiced("floorpress"),
      "test assumptions about which demos talk no longer hold (update the scenarios)");

    // 1. Every session starts with the coach, even if Video was chosen last time
    await reset("video");
    Workout.startPreview("catcow"); await settle(6);
    check(Sound.mode === "coach", "didn't start in Coach mode");
    check(saidSince(0).includes(SAY.name("catcow")), "coach silent on cat-cow preview");
    check(FY.muted, "video not muted in Coach mode");
    check(on("voice-btn") && !on("sound-btn"), "buttons don't show Coach on / Video off");

    // 2. Talking demo, tap Video: coach stops at once, video unmutes, buttons swap
    await reset("coach");
    Workout.startPreview("revlungetwist"); await settle(3);
    let n = T.said.length;
    $("sound-btn").click(); await settle(8);
    check(Sound.mode === "video" && !FY.muted, "tapping Video didn't unmute the video");
    check(T.said.length === n && !T.playingUntil, "coach kept talking after tapping Video");
    check(!on("voice-btn") && on("sound-btn"), "buttons don't show Video on / Coach off");

    // 3. Tap Coach: video mutes and the coach restarts this exercise right away
    n = T.said.length;
    $("voice-btn").click(); await settle(6);
    check(Sound.mode === "coach" && FY.muted, "tapping Coach didn't mute the video");
    check(saidSince(n).includes(SAY.name("revlungetwist")), "coach didn't restart the exercise when switched back on");

    // 4. Tap Coach again: silence; once more: talks again immediately
    $("voice-btn").click(); n = T.said.length;
    check(!T.playingUntil, "the coach didn't stop at once when switched off");
    await settle(20);
    check(Sound.mode === "off" && T.said.length === n, "coach still talking after switching it off");
    check(!on("voice-btn") && !on("sound-btn"), "a button still shows on in Off mode");
    $("voice-btn").click(); await settle(6);
    check(saidSince(n).length > 0, "coach didn't talk after switching back on");

    // 5. Unmuting a talking demo with its own speaker counts as choosing Video
    n = T.said.length;
    FY.userUnmute(); await settle(4);
    check(Sound.mode === "video", "unmuting on the video didn't switch the app to Video");
    check(!T.playingUntil && T.said.length === n, "coach talked over a video unmuted from its own controls");

    // 6. Video mode on a silent demo: the coach speaks, the video stays muted
    await reset("coach");
    openDay(0); Workout.start({ warm: false, cool: false, label: "t" }); await settle(2);
    $("sound-btn").click(); await settle(2);
    n = T.said.length;
    jumpTo("sarow"); await settle(8);
    check(FY.muted, "silent demo was unmuted in Video mode");
    check(saidSince(n).includes(SAY.name("sarow")), "coach silent on a demo with no voice in Video mode");
    check(on("voice-btn") && $("sound-btn").classList.contains("idle"), "buttons don't show the coach filling in");
    jumpTo("floorpress"); await settle(4);
    check(!FY.muted && Sound.mode === "video", "Video mode didn't resume on the next demo with a voice");

    // 7. Phone blocks video sound: the app says so, never mutes on its own, coach stays quiet
    await reset("coach", { policy: "block" });
    openDay(0); Workout.start({ warm: false, cool: false, label: "t" }); await settle(2);
    $("sound-btn").click(); n = T.said.length; await settle(6);
    check(!$("video-hint").hidden, "no hint when the phone blocked the video's sound");
    check(Sound.mode === "video" && T.said.length === n, "coach talked in Video mode while video sound was blocked");
    FY.userUnmute(); await settle(2);
    check($("video-hint").hidden, "hint stayed after the user unmuted the video");
    jumpTo("floorpress"); await settle(3);
    check(!FY.muted && Sound.mode === "video", "video sound didn't carry over to the next exercise");

    // 8. Slow-starting clip in Video mode: the app must not mute it
    await reset("coach", { delay: 7000 });
    Workout.startPreview("armcircles"); $("sound-btn").click(); await settle(12);
    check(!FY.muted, "slow-loading clip got muted by the app");
    check(FY.state === 1, "slow clip never started");

    // 9. Coach switched on during a hold: no intro or "Go", only what's still ahead
    await reset("off");
    openDay(1); Workout.start({ warm: false, cool: false, label: "t" });
    jumpTo("planktaps");
    await until(() => Workout.timer.phase === "hold" && Workout.timer.total - Workout.timer.left > 20, 120);
    n = T.said.length; $("voice-btn").click(); await settle(25);
    const late = saidSince(n);
    check(!late.includes(SAY.name("planktaps")) && !late.includes(SAY.go()), "intro/Go replayed when coach switched on mid-hold");
    check(late.includes(SAY.tenLeft()), "coach switched on mid-hold missed 'Ten seconds left'");

    // 10. Switching to a different variant (pigeon → figure-4): screen and coach follow, choice is remembered
    await reset("coach"); demoIs();
    Workout.startPreview("pigeon"); await settle(2);
    n = T.said.length; $("vid-next").click();
    check(!T.playingUntil, "the coach kept talking over a switch to a different variant");
    await settle(30);
    const fig = variant("pigeon", 1), pig = variant("pigeon", 0);
    check($("panel").querySelector(".name").textContent === fig.name, "name didn't switch to the figure-4 variant");
    const shownMove = [...$("panel").querySelectorAll('.cues[data-sec="move"] li')].map((li) => li.textContent).join("|");
    const figD = describe("pigeon", 1);   // a preview's Movement opens with the set-up lines
    check(shownMove === [...figD.setup, ...figD.move].map((l) => lineParts(l).filter(Boolean).join(": ")).join("|"), "the movement on screen didn't switch to the figure-4 variant");
    const after = saidSince(n), figLines = walkthrough("pigeon", 1);
    check(after.includes(SAY.name("pigeon", 1)) && after.includes(figLines[0]), "coach didn't coach the figure-4 variant");
    check(!walkthrough("pigeon", 0).some((t) => !figLines.includes(t) && t !== SAY.remember() && after.includes(t)), "coach still read pigeon-only lines after switching to figure-4");
    Workout.exit(); await settle(0.5);
    Workout.startPreview("pigeon"); await settle(1);
    check(Video.idx === 1 && $("panel").querySelector(".name").textContent === fig.name, "the chosen variant wasn't remembered");
    demoIs();

    await reset("coach");
    return { name: "Sound buttons & video sound", steps: 10, lines: 0, fails };
  }

  /* ---------- the coaching panel fits the current window size: nothing overlaps, nothing needs
     scrolling, no line of text is cut short, and the buttons sit at the bottom of the screen */
  function panelProblems(label) {
    const out = [], body = $("panel").querySelector(".panel-body"), controls = $("panel").querySelector(".controls");
    if (body.scrollHeight > body.clientHeight + 1) out.push(`${label}: doesn't fit (needs scrolling)`);
    const kids = [...body.children].filter((k) => k.offsetParent && k.getBoundingClientRect().height > 0);
    for (let a = 0; a < kids.length - 1; a++) {
      const r1 = kids[a].getBoundingClientRect(), r2 = kids[a + 1].getBoundingClientRect();
      if (r1.bottom > r2.top + 0.5) out.push(`${label}: ${kids[a].className || kids[a].tagName} overlaps ${kids[a + 1].className || kids[a + 1].tagName}`);
    }
    for (const el of $("panel").querySelectorAll(".context, .context .what, .context .rest-line, .context .starts"))
      if (el.offsetParent && el.scrollWidth > el.clientWidth + 1) out.push(`${label}: "${el.textContent}" is cut short`);
    const what = $("panel").querySelector(".context.next .what");
    if (what && !$("clock").textContent) $("clock").textContent = "1:28";      // no clock runs here: its width counts
    if (what && what.getBoundingClientRect().height > 1.9 * parseFloat(getComputedStyle(what).fontSize)) out.push(`${label}: "${what.textContent}" takes two lines`);
    // the amount stays whole beside the figure (a carry's long one ran under it on an upright phone)
    const pill = $("panel").querySelector(".target-row .target"), row = pill?.closest(".target-row");
    if (pill?.offsetParent && pill.getBoundingClientRect().right > row.getBoundingClientRect().right + 1) out.push(`${label}: the amount "${pill.textContent}" runs past its row`);
    if (controls.scrollWidth > controls.clientWidth + 1) out.push(`${label}: the buttons don't fit side by side`);
    if ($("player").getBoundingClientRect().bottom - controls.getBoundingClientRect().bottom > 40) out.push(`${label}: buttons aren't at the bottom of the screen`);
    return out;
  }
  function layoutCheck() {
    const fails = [];
    openDay(0); Workout.start({ warm: false, cool: true, label: "layout" });
    // one screen of an exercise, after another step (so ‹ shows), with every line of every section in turn
    const screen = (st, label) => {
      Workout.steps = [{ ...st, type: "next" }, st]; Workout.cur = 1; Workout.preview = !!st.preview; Workout.render();
      const name = $("panel").querySelector(".name");
      if (name.getBoundingClientRect().height > 2.5 * parseFloat(getComputedStyle(name).lineHeight || getComputedStyle(name).fontSize)) fails.push(`${label}: name wraps to 3+ lines`);
      const one = [...$("panel").querySelectorAll(".cues li")].filter((li) => getComputedStyle(li).display !== "none").length <= 1;
      for (const [sec, n] of Object.entries(UI.lines)) for (let i = 0; i < (one ? n : 1); i++) { UI.showLine(sec, i); fails.push(...panelProblems(`${label} ${sec}${one ? ` ${i + 1}` : ""}`)); }
      if (!Object.keys(UI.lines).length) fails.push(...panelProblems(label));
    };
    // every demo, and our own film (null)
    for (const key of Object.keys(EX)) for (const vi of [...(EX[key].film ? [null] : []), ...EX[key].videos.keys()]) {
      demoIs(key, vi); Video.key = null;
      const d = dose(key), at = `${key}${vi == null ? " (film)" : vi ? ` (variant ${vi + 1})` : ""}`, st = { type: "work", key, section: "main", group: "main", n: 3, of: 6, sets: d.sets, dose: d, after: 90, item: { key } };
      screen({ ...st, type: "next" }, `up next ${at}`);
      Workout.steps.unshift({ ...st, type: "next" }); Workout.cur = 1;
      screen(st, at);
      // the Easier or harder sheet, which every one of these but a stretch day's offers
      if (!vi && !WARMUP.includes(key) && EX[key].type !== "stretch") {
        $("c-swap").click();
        const sheet = $("swap-sheet").firstElementChild;
        if (sheet.getBoundingClientRect().top < 0 || sheet.scrollHeight > sheet.clientHeight + 1) fails.push(`${at}: the Easier or harder sheet doesn't fit`);
        $("swap-keep").click();
      }
      if (d.time && d.perSide) { Workout.nextPart(); fails.push(...panelProblems(`${at} changing sides`)); }
      screen({ ...st, group: "warm", section: "warm", sets: 1, dose: { ...d, sets: 1 } }, `${at} in the warm-up`);
      if (WARMUP.includes(key)) screen({ ...st, type: "next", group: "warm", section: "warm", n: 5, of: 5, sets: 1, dose: { ...d, sets: 1 } }, `up next ${at} in the warm-up`);
      screen({ ...st, preview: true }, `preview ${at}`);
    }
    Workout.preview = false;
    demoIs();
    Workout.exit();
    // the day card's muscle key stays within the height of the figures beside it
    for (const p of PROGRAMS) parsePlan(p.link).plan.days.filter((d) => d.kind !== "activity").forEach((day) => {
      UI.openDay(day);
      const card = $("day-body").querySelector(".day-muscles"), key = card.querySelector(".muscle-groups").getBoundingClientRect(), fig = card.querySelector(".fig.full").getBoundingClientRect();
      if (key.bottom > fig.bottom + 1) fails.push(`${p.id} ${day.name}: the day card's muscle names run past the figures`);
    });
    return { name: `Layout ${innerWidth}×${innerHeight}`, steps: 0, lines: 0, fails: [...new Set(fails)] };
  }

  /* ---------- wording: every line must read well AND sound natural when spoken; the new-standard
     description keeps its form (design/follow-along.md, Evidence): Focus, set-up, movement and feel
     say what to do, a mistake appears only under "Watch for", with its fix */
  function wordingCheck() {
    const fails = [];
    for (const [key, ex] of Object.entries(EX)) ex.videos.forEach((_, vi) => {
      const v = variant(key, vi), d = describe(key, vi), where = `${key}${vi ? ` (demo ${vi + 1})` : ""}`;
      const lines = ["setup", "move", "feel", "watch"].flatMap((p) => d[p].map((l, i) => [`${p} ${i + 1}`, l])).concat(d.rep ? [["rep", d.rep]] : []);
      const texts = [["name", v.name], ["focus", d.focus], ["unit", ex.unit], ["stop", d.stop], ["kit note", v.kitNote],
        ...lines.flatMap(([f, l]) => lineParts(l).map((t, j) => [j ? `${f} (${f.startsWith("watch") ? "fix" : "reason"})` : f, t]))];
      for (const [field, t] of texts) {
        if (!t) continue;
        if (/[()]/.test(t)) fails.push(`${where} ${field}: bracketed aside (sounds odd when spoken): "${t}"`);
        if (/^(setup|move|feel|rep)/.test(field) && !/\(/.test(field) && /^[A-Z][\w'’ -]{0,24}:/.test(t)) fails.push(`${where} ${field}: starts with a label; give the instruction plainly: "${t}"`);
        if (/\b[A-Z]{2,}\b/.test(t.replace(/\b(Y-T-W)\b/g, ""))) fails.push(`${where} ${field}: ALL-CAPS word: "${t}"`);
        if (/[.:]$/.test(t.trim()) && field !== "stop") fails.push(`${where} ${field}: ends with "${t.trim().slice(-1)}" (the screen and the coach add it)`);
      }
      for (const [field, t] of [["focus", d.focus], ...lines.filter(([f]) => !f.startsWith("watch")).map(([f, l]) => [f, lineParts(l)[0]])])
        if (/^(don't|do not|never|avoid|no)\b/i.test(t)) fails.push(`${where} ${field}: says what not to do; say what to do (a mistake goes under watch): "${t}"`);
      for (const [f, l] of lines.filter(([f]) => f.startsWith("watch"))) if (!Array.isArray(l) || !l[1]) fails.push(`${where} ${f}: a mistake needs its fix: [mistake, fix]`);
      if (!d.setup.length || !d.move?.length) fails.push(`${where}: no set-up or movement`);
    });
    return { name: "Wording", steps: 0, lines: 0, fails };
  }

  /* ---------- the demo stamp (design/follow-along.md, section 7): a demo someone compared with its text
     (tests/e2e/demo-text.mjs) keeps that text and trim until someone compares it again. Demos not yet
     compared are counted, not failed. */
  async function demoStampCheck() {
    const fails = [], stamps = await fetch("tests/demo-stamps.json", { cache: "no-store" }).then((r) => r.json());
    const demos = Object.keys(EX).flatMap((key) => EX[key].videos.map((v, vi) => ({ key, vi, at: `${key}/${v.id}` })));
    let compared = 0;
    for (const { key, vi, at } of demos) {
      if (!stamps[at]) continue;
      if (stamps[at].stamp === demoStamp(key, vi)) compared++;
      else fails.push(`${key}${vi ? ` (demo ${vi + 1})` : ""}: its text or trim changed since it was compared with the demo on ${stamps[at].compared}; compare again: node tests/e2e/demo-text.mjs ${key}, then --stamp`);
    }
    for (const at of Object.keys(stamps)) if (!demos.some((d) => d.at === at)) fails.push(`tests/demo-stamps.json has ${at}, which is no longer a demo`);
    return { name: `Demo stamps: ${compared} of ${demos.length} demos compared with their text, ${demos.length - compared - fails.length} not yet`, steps: 0, lines: 0, fails };
  }

  /* ---------- the muscle map: every exercise names its muscles, and both figures have every muscle */
  async function muscleCheck() {
    const fails = [], figures = {};
    for (const kind of ["male", "female"]) figures[kind] = await fetch(`figures/${kind}.json`).then((r) => r.json());
    for (const [kind, F] of Object.entries(figures)) {
      const names = new Set([...F.f.parts, ...F.b.parts].map((p) => p[0]));
      for (const m of Object.keys(MUSCLES)) if (!names.has(m)) fails.push(`${kind} figure has no "${m}"`);
    }
    for (const key of Object.keys(EX)) EX[key].videos.forEach((_, vi) => {
      const m = variant(key, vi).muscles, where = `${key}${vi ? ` (demo ${vi + 1})` : ""}`;
      if (!m?.main?.length) return fails.push(`${where}: no main muscles`);
      for (const n of [...m.main, ...m.help]) if (!MUSCLES[n]) fails.push(`${where}: unknown muscle "${n}"`);
      if (m.main.some((n) => m.help.includes(n))) fails.push(`${where}: a muscle is both main and helping`);
    });
    return { name: "Muscle map", steps: 0, lines: 0, fails };
  }

  /* ---------- what the AI knows about each exercise: movement, level, joints, easier/harder */
  function detailsCheck() {
    const fails = [], LEVELS = ["beginner", "intermediate"];
    for (const [key, ex] of Object.entries(EX)) {
      if (!TYPES[ex.type]) fails.push(`${key}: unknown type "${ex.type}"`);
      ex.videos.forEach((_, vi) => {
        const v = variant(key, vi), where = `${key}${vi ? ` (demo ${vi + 1})` : ""}`;
        if (!LEVELS.includes(v.level)) fails.push(`${where}: level must be beginner or intermediate`);
        for (const j of [...(v.easyOn || []), ...(v.loads || [])]) if (!JOINTS[j]) fails.push(`${where}: unknown joint "${j}"`);
        if (!Array.isArray(v.easyOn) || !Array.isArray(v.loads)) fails.push(`${where}: easyOn and loads must be lists`);
        // kit from the one list, so a day can add it up
        if (!Array.isArray(v.kit) || [...v.kit, ...v.kitOptional].some((k) => !KIT[k])) fails.push(`${where}: kit must list things from KIT`);
        else if (v.kit.some((k) => v.kitOptional.includes(k))) fails.push(`${where}: kit is both needed and optional`);
        // a hold's time to get into position, and to change sides
        const secs = (x) => Number.isInteger(x) && x >= 3 && x <= 60;
        if (ex.time && !secs(v.getIn)) fails.push(`${where}: a hold needs getIn (seconds to get into position)`);
        if (ex.time && ex.perSide && !secs(v.swap)) fails.push(`${where}: a hold done each side needs swap (seconds to change sides)`);
        if (!ex.time && (v.getIn || v.swap)) fails.push(`${where}: getIn and swap are for holds only`);
        else if (v.easyOn.some((j) => v.loads.includes(j))) fails.push(`${where}: a joint is both easy on and loaded`);
      });
      for (const [dir, back] of [["easier", "harder"], ["harder", "easier"]]) for (const other of ex[dir] || []) {
        if (!EX[other]) fails.push(`${key}.${dir}: no exercise "${other}"`);
        else if (WARMUP.includes(other) || WARMUP.includes(key)) fails.push(`${key}.${dir}: warm-ups aren't a progression`);
        else if (!(EX[other][back] || []).includes(key)) fails.push(`${key}.${dir} has ${other}, but ${other}.${back} doesn't have ${key}`);
      }
    }
    // the warm-up and cool-down never send anyone back up once they're down (docs/decisions.md, Day
    // screen): the warm-up runs floor → standing, the cool-down standing → kneeling → floor → lying.
    // A new member needs its position stated here (all fours and sitting count as floor).
    const HEIGHT = { lying: 0, floor: 1, kneeling: 2, standing: 3 };
    const POSITION = { catcow: "floor", threadneedle: "floor", hip9090: "floor", armcircles: "standing", revlungetwist: "standing",
      crossbody: "standing", calfstretch: "standing", couch: "kneeling", pigeon: "floor", lyinghamstring: "lying" };
    for (const [name, list, up] of [["warm-up", WARMUP, true], ["cool-down", COOLDOWN, false]]) {
      for (const k of list) if (!POSITION[k]) fails.push(`${name}: say where ${k} is done (standing, kneeling, floor or lying) in the self-test's POSITION`);
      list.forEach((k, i) => {
        const a = HEIGHT[POSITION[list[i - 1]]], b = HEIGHT[POSITION[k]];
        if (i && a !== undefined && b !== undefined && (up ? b < a : b > a))
          fails.push(`${name}: ${k} (${POSITION[k]}) after ${list[i - 1]} (${POSITION[list[i - 1]]}) sends people ${up ? "back down" : "back up"}`);
      });
    }
    return { name: "Exercise details", steps: 0, lines: 0, fails };
  }

  /* ---------- Exercises tab and exercise pages */
  async function exercisesCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    for (const k of Object.keys(EX)) {
      if (!gearOf(k).length) fails.push(`${k}: its kit falls in no kind of GEAR`);
      if (!areasOf(k).length) fails.push(`${k}: main muscles fall in no body area`);
    }
    const F = UI.exFilter, keep = { ...F };
    UI.tab("exercises");
    check(!$("exercises").hidden && !$("tabbar").hidden, "Exercises tab didn't open with the tab bar");
    check(UI.exerciseMatches().length === Object.keys(EX).length, "with no filters, not every exercise is listed");
    Object.assign(F, { q: "", gear: "bodyweight", area: null });
    check(UI.exerciseMatches().every((k) => gearOf(k).includes("bodyweight")), "Bodyweight shows exercises that need kit");
    Object.assign(F, { gear: "dumbbells" });
    const dbs = UI.exerciseMatches();
    check(dbs.includes("gobletsquat") && dbs.includes("bwsquat") && !dbs.includes("legpress"), "Dumbbells should show dumbbell and bodyweight exercises, not machines");
    Object.assign(F, { gear: "gym" });
    check(UI.exerciseMatches().length === Object.keys(EX).length, "Gym should show every exercise");
    Object.assign(F, { gear: null, q: "squat" });
    check(UI.exerciseMatches().includes("bbsquat") && !UI.exerciseMatches().includes("sarow"), "search for 'squat' is wrong");
    Object.assign(F, keep); UI.exerciseList();
    UI.tab("exercises");
    $("ex-results").querySelector('[data-ex="rdl"]').click(); await settle(1);
    check(!$("player").hidden && Workout.preview && Workout.step().key === "rdl", "tapping an exercise didn't play its preview");
    Workout.exit(); await settle(0.5);
    check(!$("exercises").hidden, "closing the preview didn't return to Exercises");
    UI.show("home");
    return { name: "Exercises tab", steps: 0, lines: 0, fails };
  }

  /* ---------- the player's extras and the files the page needs */
  async function extrasCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    // Skip warm-up: offered during the warm-up only, and lands on the first main exercise
    openDay(0); Workout.start({ warm: true, cool: false, label: "skip" }); await settle(1);
    check(!!$("c-skipwarm"), "no Skip warm-up during the warm-up");
    check(!$("c-prev"), "the first step offers ‹ with nothing to go back to");
    // ✕ mid-workout asks first (clock paused); Keep going carries on
    $("exit-btn").click();
    check(!$("exit-sheet").hidden && !$("player").hidden, "✕ didn't ask before leaving the workout");
    $("exit-keep").click();
    check($("exit-sheet").hidden && !$("player").hidden, "Keep going didn't return to the workout");
    $("c-skipwarm")?.click(); await settle(1);
    check(Workout.step().type === "next" && Workout.step().section === "main" && !$("c-skipwarm"), "Skip warm-up didn't land on Up next for the first main exercise");
    check(!!$("c-prev"), "no ‹ once there's a step to go back to");
    // the phone's Back: asks first, as ✕ does; again, it keeps going; from the day screen it's the screen's own way back
    check(Back.go() && !$("exit-sheet").hidden && !$("player").hidden, "Back in a workout didn't ask before leaving");
    check(Back.go() && $("exit-sheet").hidden && !$("player").hidden, "Back on the leave question didn't keep the workout going");
    $("exit-btn").click(); $("exit-leave").click(); await settle(0.5);
    check($("player").hidden && $("exit-sheet").hidden, "Leave workout didn't leave");
    check(UI.screen === "day" && Back.go() && UI.TABS.includes(UI.screen), `Back from a day's screen didn't go to a tab (${UI.screen})`);
    check(!Back.go(), "Back on a tab should leave the app, but found something to do");
    // the TV tip speaks the phone's own language, and only on a phone
    const hsWas = { ...HomeScreen }, tip = (ios, android) => { Object.assign(HomeScreen, { ios: () => ios, android: () => android }); openDay(0); return document.querySelector(".tv-tip")?.textContent || ""; };
    check(/Screen Mirroring/.test(tip(true, false)), "no Screen Mirroring tip on an iPhone");
    check(/Cast/.test(tip(false, true)) && !/Control Center/.test(tip(false, true)), "an Android phone gets the iPhone's way to mirror to a TV");
    check(!tip(false, false), "a computer is told how to mirror a phone");
    Object.assign(HomeScreen, hsWas);
    Workout.startPreview("catcow"); await settle(1);
    check(!$("c-skipwarm"), "a preview offers Skip warm-up");
    Workout.exit(); await settle(0.5);
    demoIs("catcow", 0);      // its YouTube demo, not its lesson
    // a demo stuck loading is loaded again, and plays without asking for a tap
    FY.stall = 1; FY.loads = 0; Workout.startPreview("catcow"); await settle(6);
    check(FY.state === 1 && FY.loads === 2 && $("video-hint").hidden, `a demo stuck loading wasn't loaded again (state ${FY.state}, ${FY.loads} loads)`);
    Workout.exit(); await settle(0.5);
    // stuck a second time, it's loaded once more, and the "Tap the video" goes when it plays
    FY.stall = 2; FY.loads = 0; Workout.startPreview("catcow"); await settle(11);
    check(FY.state === 1 && FY.loads === 3 && $("video-hint").hidden, `a demo stuck loading twice was left stuck (state ${FY.state}, ${FY.loads} loads)`);
    Workout.exit(); await settle(0.5);
    // a demo whose start was held back (autoplay) is nudged to play, not loaded again
    FY.loads = 0; Workout.startPreview("catcow"); clearTimeout(FY.timer); FY.state = -1; await settle(6);
    check(FY.state === 1 && FY.loads === 1, `a demo whose start was held back wasn't nudged to play (state ${FY.state}, ${FY.loads} loads)`);
    Workout.exit(); await settle(0.5); demoIs();
    // an exercise with a lesson shows the lesson's own picture in every list, and YouTube's once you chose a YouTube demo over it
    const bare = Object.keys(EX).filter((k) => !EX[k].film);
    check(!bare.length, `no film of our own for ${bare.join(", ")}: every exercise has one (docs/decisions.md, Our own lessons); ask the owner before putting one out without`);
    const filmed = Object.keys(EX).filter((k) => EX[k].film), pic = (html) => html.match(/<img src="([^"]+)"/)[1];
    for (const k of filmed) {
      const rows = [UI.libraryRow(k), UI.exRow({ key: k, dose: dose(k, {}) })].map(pic); UI.rows.pop();
      check(rows.every((src) => src.startsWith(`films/${k}/thumb.jpg`)), `${k}: a list shows ${rows.join(" and ")}, not its lesson's picture`);
      const im = new Image(); im.src = rows[0]; await im.decode().catch(() => {});
      check(im.naturalWidth === 288 && im.naturalHeight === 288, `films/${k}/thumb.jpg is missing or the wrong size (tools/film_thumbs.py makes it)`);
      const first = new Image(); first.src = `films/${k}/first.jpg`; await first.decode().catch(() => {});
      check(first.naturalWidth === 904 && first.naturalHeight === 832, `films/${k}/first.jpg is missing or the wrong size (tools/film_thumbs.py makes it)`);
    }
    const noFilm = store.get("noFilm", {}); store.set("noFilm", { [filmed[0]]: true });
    check(/ytimg/.test(pic(UI.libraryRow(filmed[0]))), "a list shows the lesson's picture for someone who chose a YouTube demo over it");
    store.set("noFilm", noFilm);
    // switches and the figure swap change the day screen in place: its rows (and their thumbnails) stay loaded
    openDay(0);
    const row = $("day-body").querySelector(".ex-row img");
    $("wu-toggle").click();
    check($("wu-toggle-list").hidden && $("wu-toggle").getAttribute("aria-pressed") === "false" && !Workout.warm, "the warm-up switch didn't hide the warm-up");
    $("wu-toggle").click();
    const kind = Figure.kind;
    $("day-body").querySelector(".fig-toggle").click();
    check($("day-body").contains(row) && Figure.kind !== kind, "switching the warm-up or the figure rebuilt the day's rows");
    $("day-body").querySelector(".fig-toggle").click();
    // coming back to Plans keeps its cards (and their photos) as they were
    UI.tab("plans"); const tile = $("plans-list").querySelector(".plan-tile"); UI.tab("home"); UI.tab("plans");
    check($("plans-list").contains(tile), "Plans rebuilt its cards on coming back to the tab");
    UI.show("home");
    // pasting the link back from a chat: a whole address, a Markdown link, or just the plan part
    const L = "v1/t:Pasted/mon:Day:sarow.3x10";
    for (const text of [`https://x.io/workout/#${L}`, `[https://x.io/#${L}](https://x.io/#${L})`, ` ${L} `, `Here you go: https://x.io/#${L}.`.replace(/\.$/, "")])
      check(planInText(text) === L, `pasting "${text}" didn't find the plan`);
    check(planInText("hello there") === null, "pasting text with no plan found one");
    // the paste box waits until you've been to a chat (or ask for it)
    store.set("leftForChat", 0); UI.create(false);
    check($("paste-card").hidden && !!$("show-paste"), "Create asks for a plan link before you've been to a chat");
    UI.leftForChat(); UI.create(false);
    check(!$("paste-card").hidden && /Back from your chat/.test($("paste-title").textContent), "coming back from a chat doesn't ask for the link");
    $("plan-paste").value = `https://x.io/workout/#${L}`; $("plan-paste-form").requestSubmit();
    check(store.get("leftForChat", 0) === 0, "opening the chat's plan didn't stop Create asking for it");
    check(Plans.current?.title === "Pasted" && !$("home").hidden, "pasting a plan link on Create didn't open the plan");
    Plans.use(null);
    // where you are, on every screen, without the coach's voice: which exercise (2 of 6), how much of it, and
    // whether you're getting ready, working, holding or changing sides; the demo in view, of the exercise named
    for (const day of Plans.current.days.filter((d) => d.kind === "workout").slice(0, 2)) {
      UI.openDay(day); Workout.start({ warm: false, cool: true, label: "where" });
      for (let i = 0; i < Workout.steps.length; i++) {
        const st = Workout.steps[i], z = st.dose, at = `${day.name} step ${i + 1} ${st.type} ${st.key}`;
        Workout.cur = i; Workout.render();
        const text = (sel) => $("panel").querySelector(sel)?.textContent.trim() || "";
        check(Video.key === st.key, `${at}: the demo showing isn't this exercise's`);
        check(text(".name") === variant(st.key, Workout.variantOf(st.key)).name, `${at}: the name isn't shown`);
        if (st.type === "next") {
          check(text(".context .what") === `Up next · ${UI.where(st)}` && /^Starts in \d+:\d\d$/.test(text(".context .starts")), `${at}: the top line reads "${text(".context")}"`);
          check(text(".target") === `${z.sets > 1 ? `${z.sets} sets · ` : ""}${UI.target(z).replace(/<\/?b>/g, "")}`, `${at}: the amount reads "${text(".target")}"`);
          check($("c-done").textContent === "I'm ready", `${at}: no I'm ready`);
        } else if (!z.time) {
          const rest = z.sets > 1 ? ` · ${restText(z.rest)}` : "";
          check(text(".context") === `${UI.where(st)}${rest}`, `${at}: the top line reads "${text(".context")}", not "${UI.where(st)}${rest}"`);
          check(text(".target").startsWith(z.sets > 1 ? `${z.sets} sets · ` : z.reps), `${at}: the amount reads "${text(".target")}"`);
          check($("c-done").textContent === (z.sets > 1 ? "All sets done" : "Done ✓"), `${at}: the main button reads "${$("c-done").textContent}"`);
        } else {
          // a hold: every part says what it is, which side and which set
          for (const [pi, p] of Workout.step().seq.entries()) {
            if (pi) Workout.nextPart();
            const state = text("#hold-state"), sub = text("#hold-sub").replaceAll("\u00a0", " ");
            const want = { hold: ["planktaps", "lowjacks"].includes(st.key) ? "Keep going" : "Hold", swap: "Change sides", rest: Workout.timer.left > variant(st.key).getIn ? "Rest" : "Get in position" }[p.kind];
            check(state === want && sub === [p.side, z.sets > 1 && `Set ${p.set} of ${z.sets}`].filter(Boolean).join(" · "), `${at} part ${pi + 1}: says "${state}" / "${sub}"`);
          }
        }
      }
      Workout.exit(); await settle(0.3);
    }
    // every plan photo and icon is there
    const files = [...new Set([...PROGRAMS, ...Object.values(OWN_PHOTOS).map((photo) => ({ photo }))].map(photoUrl)),
      "icons/icon.svg", "icons/icon-180.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "manifest.webmanifest", "vendor/umami.js"];
    for (const f of files) { const r = await fetch(f, { method: "HEAD" }).catch(() => null); check(r?.ok, `missing ${f}`); }
    // every exercise has its sources recorded
    const sources = await fetch("docs/sources.md").then((r) => (r.ok ? r.text() : "")).catch(() => "");
    for (const key of Object.keys(EX)) check(sources.includes(`## \`${key}\``), `docs/sources.md has no section for ${key}`);
    return { name: "Player extras and files", steps: files.length, lines: 0, fails };
  }

  /* ---------- Plans tab: every ready-made plan is valid, browsing never changes your week */
  async function plansCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    for (const p of PROGRAMS) {
      const r = parsePlan(p.link);
      check(!r.problems.length && !r.fixes.length && r.plan?.link === p.link, `${p.id}: plan link isn't clean (${[...r.problems, ...r.fixes].join("; ")})`);
      // the card names the kit its exercises need, bar what a home has anyway (a wall, a chair, a towel…): a plan "for bands" can't ask for a bench
      const cardSays = { dumbbells: /dumbbell|\bgym\b/i, bands: /band/i, gym: /\bgym\b/i, bench: /bench|\bgym\b/i };
      for (const d of parsePlan(p.link).plan.days) for (const e of d.items || []) for (const k of variant(e.key).kit) {
        const kind = /bench$/.test(k) ? "bench" : KIT[k].gear;
        check(!kind || cardSays[kind].test(p.gear), `${p.id}: ${d.name}'s ${EX[e.key].name} needs ${KIT[k].name}, but the card says "${p.gear}"`);
      }
      check(p.versions.split(" ").at(-1) === planId(p), `${p.id}: its link changed: add ${planId(p)} to the end of its versions, so phones following the old one are offered the new`);
      check(p.goals.every((g) => GOALS[g]) && ["beginner", "intermediate"].includes(p.level), `${p.id}: goals or level missing`);
      check(p.photo?.img && p.photo.by && p.photo.page, `${p.id}: no card photo (with its photographer, for the README credits)`);
    }
    for (const k of [...Object.keys(GEAR), "stretch"]) {
      check(OWN_PHOTOS[k]?.img && OWN_PHOTOS[k].by && OWN_PHOTOS[k].page, `no photo for your own plans that use ${k}`);
    }
    const mine = Plans.current, recentWas = Plans.recent;
    Plans.none();
    check(!$("plans").hidden && !$("tabbar").hidden, "with no plan, the app didn't start on Plans");
    UI.show("home"); check(!$("week-empty").hidden, "My week with no plan doesn't say so");
    UI.tab("plans");
    check($("plans-list").querySelectorAll('.plan-tile[data-id]:not([data-id^="own-"])').length === PROGRAMS.length, "Plans doesn't list every plan");
    check(!!$("plans-list").querySelector(".create-tile"), "no create-your-own card at the end of Plans");
    UI.goal = "lose"; UI.plans();
    check([...$("plans-list").querySelectorAll(".plan-tile[data-id]")].every((b) => PROGRAMS.find((p) => p.id === b.dataset.id).goals.includes("lose")), "goal filter shows other goals");
    UI.goal = null; UI.plans();
    Plans.use(null);                                           // a week to compare against
    $("pc-open").click();
    check(!$("plan-menu").hidden && ["pm-change", "pm-share", "pm-switch"].every((id) => $(id)), "My week's plan row doesn't open the change/share/switch sheet");
    $("pm-switch").click();
    check(!$("plans").hidden && $("plan-menu").hidden, "the sheet's Switch plan didn't open Plans");
    // Analytics: events name a plan only by a ready-made id or "own", and nothing personal leaves
    const sent = [], was = { on: Analytics.on, umami: window.umami };
    Object.assign(Analytics, { on: true }); window.umami = { track: (name, data) => sent.push([name, data]) };
    UI.planView("gym-first"); $("plan-view-back").click();
    const aiPlan = parsePlan("v1/t:Sams-Knee-Plan/mon:Legs:boxsquat.3x10").plan;
    UI.startPlan(aiPlan); Plans.use(null);
    check(sent.some(([n, d]) => n === "plan-view" && d.plan === "gym-first"), "viewing a plan isn't counted");
    check(sent.some(([n, d]) => n === "plan-start" && d.plan === "own"), "starting an AI plan isn't counted as \"own\"");
    check(!JSON.stringify(sent).match(/Knee|#v1|v1\//), "an event carries a plan's title or contents");
    const out = Analytics.scrub({ title: "Sam's Knee Plan · Workout Coach", referrer: "https://chatgpt.com/?q=my+knees+hurt", url: "/workout/" });
    check(out.title === "Workout Coach" && out.referrer === "https://chatgpt.com", "the page title or the full referring address would be sent");
    Object.assign(Analytics, { on: was.on }); window.umami = was.umami;
    // Home Screen: a row for phones in a browser, its sheet (pictures, or Chrome's Install), gone after Got it
    const hs = { ...HomeScreen }, seen = store.get("homeSeen", false);
    const phone = (ios, standalone) => Object.assign(HomeScreen, { ios: () => ios, android: () => !ios, standalone: () => standalone });
    store.set("homeSeen", false); phone(true, false); UI.planCard();
    check(!!$("pc-home"), "no Add to Home Screen row on an iPhone in Safari");
    $("pc-home")?.click();
    check(!$("home-sheet").hidden && $("home-how").children.length === 3 && $("home-install").hidden, "the Home Screen sheet doesn't show three pictures on an iPhone");
    $("home-done").click();
    check($("home-sheet").hidden && !$("pc-home"), "Got it didn't put the Home Screen row away");
    store.set("homeSeen", false); phone(false, false);
    HomeScreen.prompt = { prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) };
    UI.planCard(); $("pc-home")?.click();
    check(!$("home-install").hidden && $("home-how").hidden, "Android with Chrome's install prompt doesn't offer Install");
    $("home-done").click(); HomeScreen.prompt = null;
    phone(true, true); UI.planCard();
    check(!$("pc-home"), "the Home Screen app offers to add itself");
    Object.assign(HomeScreen, hs); store.set("homeSeen", seen); UI.planCard();
    check(Plans.link().includes("#v1/"), "the example plan's link doesn't carry the plan (a Home Screen icon or a share would open no plan)");
    const before = Plans.current.link;
    UI.tab("plans"); UI.planView("gym-first");
    check(Plans.current.link === before, "opening a plan's preview changed your week");
    $("plan-view-back").click();
    check(!$("plans").hidden && Plans.current.link === before, "backing out of a preview changed your week");
    UI.planView("gym-first"); $("plan-start").click();
    check(!$("plan-confirm").hidden, "starting a plan over your week didn't ask first");
    $("plan-confirm-no").click();
    check(Plans.current.link === before && $("plan-confirm").hidden, "Keep didn't keep your week");
    $("plan-start").click(); $("plan-confirm-yes").click();
    check(Plans.current.title === "Gym First Steps" && !$("home").hidden, "Start this plan didn't make it your week");
    UI.planView("gym-first");
    check($("plan-start").disabled, "your own week's preview still offers to start it");
    $("plan-view-body").querySelector("[data-day]").click();
    check(!$("day").hidden && Workout.day?.name === "Legs and Push", "tapping a day in a plan didn't open that day");
    $("day-body").querySelector(".ex-row[data-r]").click(); await settle(1);
    check(!$("player").hidden && Workout.step().preview, "tapping an exercise on a plan's day didn't play its preview");
    Workout.exit(); await settle(0.5);
    check(!$("day").hidden, "closing the preview didn't return to the day");
    $("day-back").click();
    check(!$("plan-view").hidden, "back from a plan's day didn't return to the plan");
    // a plan you made with AI gets the same card, under Your plans, with a photo that fits its kit
    Plans.use(parsePlan(USER_PLAN).plan); UI.tab("plans");
    const own = $("plans-list").querySelector('.plan-tile[data-id^="own-"]');
    check(own?.querySelector(".mine") && /\/photos\/[\w-]+\.jpg$/.test(own.querySelector(".plan-photo")?.src), "your own plan has no card (with a photo) under Your plans");
    own?.click();
    check(!$("plan-view").hidden && $("plan-start").disabled, "your own plan's card doesn't open its preview");
    // an older copy of a ready-made plan (the owner's phone still had this one, with its pullovers, 2026-12-30): My week
    // offers the new version, Plans lists it once, and switching keeps your workouts, your place and your choices
    const ids = PROGRAMS.flatMap((p) => p.versions.split(" ")), kept = store.get("keptPlan", null), log = History.mem;
    check(new Set(ids).size === ids.length, "two plans share a version");
    const old = parsePlan("v1/t:Build-Muscle-Dumbbells/mon:Upper-A:inclinepress.3x8-10,sarow.3x10-12,seatedohp.3x10-12,csrow.3x10-12,hammercurl.3x10-12,triceps.3x10-12/tue:Lower-A:gobletsquat.3x8-10,rdl.3x8-10,splitsquat.3x8,calfraise.3x12-15,planktaps.3x30s/thu:Upper-B:floorpress.3x8-10,csrow.3x10-12,pullover.3x12,facepull.3x15-20,hammercurl.2x12,triceps.2x12/fri:Lower-B:sumodl.3x10-12,dbrevlunge.3x10,stepup.3x10,slbridge.3x12,suitcase.3x40").plan, latest = PROGRAMS.find((p) => p.id === "muscle-db"), day = (plan, name) => plan.days.findIndex((d) => d.name === name);
    const follow = () => { store.set("keptPlan", null); Swaps.mem = { [planId(old)]: { rdl: { key: "rdl", reps: "10–12" }, pullover: { key: "pullover", reps: "10" } } }; Plans.use(old);
      History.mem = [{ day: "Lower A", at: Date.now() - 864e5, mins: 40, plan: planId(old), i: day(old, "Lower A") }]; };
    follow();
    check(Plans.current.title === latest.title && !!$("pu-open"), "My week doesn't offer an old copy its new version");
    UI.tab("plans");
    const same = [...$("plans-list").querySelectorAll(".plan-tile")].filter((t) => t.textContent.includes(latest.title));
    check(same.length === 1 && same[0].dataset.id === "muscle-db" && /updated/.test(same[0].querySelector(".mine")?.textContent), "Plans lists the old copy too, or doesn't say yours is updated");
    UI.tab("home"); $("pu-open")?.click();
    check(!$("plan-confirm").hidden && /New: .*Dead Bug.*Gone: .*Pullover/.test($("plan-confirm-text").textContent), `the new version's sheet says "${$("plan-confirm-text").textContent}"`);
    $("plan-confirm-no").click();
    check($("plan-confirm").hidden && Plans.current.link === old.link && !$("pu-open"), "Keep my version didn't keep it, or My week still offers the new one");
    follow(); $("pu-open").click(); $("plan-confirm-yes").click();
    check(Plans.current.link === latest.link && !$("home").hidden && !$("pu-open"), "Use the new version didn't make it your week");
    const upper = () => schedule(Plans.current, History.all()).upcoming.find((u) => u.day.kind !== "activity")?.day.name;
    check(upper() === "Upper B" && schedule(Plans.current, History.all()).done.length === 1, `after the new version the next workout is ${upper()}, not Upper B, or the finished one is gone`);
    check(Swaps.of(Plans.current).rdl?.reps === "10–12" && !Swaps.of(Plans.current).pullover, "your easier or harder choices didn't come along");
    // by way of another plan, from Plans, it's the same
    follow(); Plans.recent = () => [{ link: old.link, title: old.title }]; Plans.use(null); UI.tab("plans");
    check(!$("plans-list").querySelector('[data-id^="own-"]'), "an old copy is listed under Your plans");
    UI.planView("muscle-db"); $("plan-start").click(); $("plan-confirm-yes").click(); Plans.recent = recentWas;
    check(Plans.current.link === latest.link && upper() === "Upper B", "starting the plan again from Plans lost your place in it");
    Swaps.mem = {}; History.mem = log; store.set("keptPlan", kept);
    if (mine) Plans.use(mine.example ? null : mine); else Plans.use(null);
    return { name: "Plans tab", steps: PROGRAMS.length, lines: 0, fails: fails.filter(Boolean) };
  }

  /* ---------- before you start (the kit), getting into a hold, and a sentence never cut off */
  async function followAlongCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    const names = (text) => text.split(/, | and /).filter(Boolean), kitNamed = (name) => Object.keys(KIT).find((k) => KIT[k].name === name);
    // the day's "You'll need" line: every exercise's kit (or kit that does its job), and nothing else;
    // the cool-down's header adds what it needs on top
    demoIs();
    for (const p of PROGRAMS) for (const day of parsePlan(p.link).plan.days.filter((d) => d.kind !== "activity")) {
      UI.openDay(day);
      const at = `${p.id} ${day.name}`, line = $("day-kit").textContent, parts = Workout.parts(day);
      const m = line.match(/^(?:You'll need (.+?)|No equipment needed)(?: · (.+) optional)?$/);
      if (!m) { check(false, `${at}: the kit line reads "${line}"`); continue; }
      check(!/\ba dumbbell\b.*· dumbbells optional/.test(line), `${at}: a dumbbell is both needed and optional: "${line}"`);
      const listed = names(m[1] || "").map(kitNamed), has = (k) => listed.includes(k) || (KIT[k].by || []).some((b) => listed.includes(b));
      check(!listed.includes(undefined), `${at}: the kit line names something that isn't in KIT: "${line}"`);
      for (const e of parts.main) for (const k of variant(e.key).kit) check(has(k), `${at}: the kit line leaves out ${KIT[k].name} (${e.key}): "${line}"`);
      for (const k of listed) check(parts.main.some((e) => variant(e.key).kit.includes(k)), `${at}: the kit line lists ${KIT[k]?.name}, which no exercise needs`);
      if (parts.cool.length) {
        const sub = $("cd-toggle-sub")?.textContent || "";
        for (const e of parts.cool) for (const k of variant(e.key).kit) check(has(k) || sub.includes(KIT[k].name) || (KIT[k].by || []).some((b) => sub.includes(KIT[b].name)),
          `${at}: the cool-down's header doesn't say it needs ${KIT[k].name}: "${sub}"`);
      }
    }
    // a hold: Up next's +15s gives more time to get in (the hold stays as long), I'm ready starts it at
    // once; Skip › moves on to changing sides, which offers +15s and I'm ready in turn
    useSound("coach"); Object.assign(T, { said: [], overlaps: [], cuts: [] });
    openDay(0); Workout.start({ warm: false, cool: true, label: "hold" });
    const holdAt = Workout.steps.findIndex((st) => st.type === "next" && st.dose.time && st.dose.perSide);
    Workout.cur = holdAt; Workout.render(); await settle(0.5);
    const t = () => Workout.timer, before = t().left, hold = Workout.steps[holdAt].dose.time;
    check(t().phase === "next" && $("c-add")?.textContent === "+15s" && $("c-done").textContent === "I'm ready", "Up next for a hold doesn't offer +15s and I'm ready");
    $("c-add").click();
    check(t().left > before + 14.5, "+15s in Up next didn't add 15 s");
    $("c-done").click();
    check(Workout.cur === holdAt + 1 && t().phase === "hold" && Math.abs(t().left - hold) < 0.5 && $("c-pause").textContent === "Pause" && $("c-done").textContent === "Skip ›", "I'm ready didn't start the hold at once");
    $("c-done").click();
    check(t().phase === "swap" && $("hold-state").textContent === "Change sides" && $("c-pause").textContent === "+15s" && $("c-done").textContent === "I'm ready", "Skip › during a hold didn't move on to changing sides, with +15s and I'm ready");
    const swapLeft = t().left; $("c-pause").click();
    check(t().left > swapLeft + 14.5, "+15s while changing sides didn't add 15 s");
    $("c-done").click();
    check(t().phase === "hold" && Workout.part().side === "Second side", "I'm ready while changing sides didn't start the second side");
    // a call, or another app: the phone stops the page, and the hold is still there when you're back
    const heldFor = t().left; vnow += 90000; await settle(1);
    check(t().phase === "hold" && Workout.part().side === "Second side" && t().left > heldFor - 2, `a hold ran on while the phone had stopped the app (${heldFor.toFixed(0)} s left, then ${t().left.toFixed(0)})`);
    Workout.exit(); await settle(0.5);
    // All sets done during "Remember," lets the Focus finish, and Up next's first line waits for it
    Object.assign(T, { said: [], overlaps: [], cuts: [] });
    openDay(0); demoIs(Workout.build(Workout.day, false, true)[0].key, 0);     // a film's voice would say the lines, not the coach
    Workout.start({ warm: false, cool: true, label: "cut" });
    await until(() => Workout.step().type === "work", 120);
    const first = Workout.step(), vi = Workout.variantOf(first.key);
    check(await until(() => T.playingUntil && T.said.at(-1)?.text === SAY.remember(), 400), "never got to the Focus on the first exercise");
    Workout.go(1);
    await settle(15);
    const said = T.said.map((x) => x.text), r = said.lastIndexOf(SAY.remember());
    check(said[r + 1] === SAY.key(first.key, vi), `All sets done during "Remember," cut off the Focus (then said "${said[r + 1]}")`);
    check(said[r + 2] === SAY.nextUp(), `Up next's first line wasn't said after the Focus (said "${said[r + 2]}")`);
    // a hold reached while a sentence is still being said still fits its "Go"
    Voice.sayNow([SAY.remember(), SAY.key(first.key, vi)]); await settle(0.3);
    const holdNow = Workout.steps.findIndex((st) => st.type === "work" && st.dose.time);
    const n = T.said.length; Workout.cur = holdNow; Workout.render();
    await settle(8);
    check(T.said.slice(n).some((x) => x.text === SAY.go()), "a hold reached mid-sentence lost its \"Go\"");
    check(!T.cuts.length && !T.overlaps.length, `a sentence was cut off or talked over: ${[...T.cuts, ...T.overlaps].join("; ")}`);
    // leaving the workout stops the coach at once
    Voice.sayNow([SAY.key(first.key, vi)]); await settle(0.2);
    Workout.exit();
    check(!T.playingUntil, "leaving the workout didn't stop the coach at once");
    await settle(0.5);
    return { name: "Kit, holds and whole sentences", steps: 0, lines: 0, fails };
  }

  /* ---------- easier or harder, on the spot (someone couldn't do their Incline Push-Ups, 2026-12-27) */
  async function swapCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    Swaps.mem = {}; demoIs(); useSound("coach");
    // everything on offer, for every exercise at every amount, has a recording and keeps to the library
    const phrases = new Set(allPhrases());
    for (const key of Object.keys(EX).filter((k) => !WARMUP.includes(k) && EX[k].type !== "stretch")) for (const d of doseOptions(key)) {
      const item = { key, sets: d.sets, ...(d.time ? { time: d.time } : { reps: d.reps }) }, o = Swaps.options(null, { items: [item] }, item);
      for (const c of [...o.easier, ...o.harder]) if (!phrases.has(SAY.target(c.dose))) fails.push(`${key} ${d.time || d.reps}: no recording for ${c.key} "${SAY.target(c.dose)}"`);
      const num = (x) => x.time || parseInt(x.reps, 10);
      for (const c of o.easier) if (c.key === key && num(c.dose) >= num(d)) fails.push(`${key}: "easier" goes from ${num(d)} to ${num(c.dose)}`);
      for (const c of o.harder) if (c.key === key && num(c.dose) <= num(d)) fails.push(`${key}: "harder" goes from ${num(d)} to ${num(c.dose)}`);
      if (!o.easier.length && !o.harder.length) fails.push(`${key} ${num(d)}: nothing easier or harder on offer`);
    }
    // the case that started it: Incline Push-Up → Wall Push-Up mid-exercise, then harder again at once
    const link = PROGRAMS.find((p) => p.id === "lose").link, pick = (text) => [...$("swap-sheet").querySelectorAll("[data-c]")].find((b) => b.textContent.includes(text));
    Plans.use(parsePlan(link).plan);
    openDay(0); Workout.start({ warm: true, cool: true, label: "swap" });
    check(!$("c-swap"), "the warm-up offers easier or harder");
    const at = Workout.steps.findIndex((s) => s.key === "inclinepushup"), n = Workout.steps.length;
    Workout.cur = at + 1; Workout.render(); await settle(2);
    $("c-swap").click();
    check(!$("swap-sheet").hidden && pick("Wall Push-Up") && pick("Push-Up") && pick("Fewer reps") && pick("More reps"), `the sheet offers "${$("swap-opts").textContent}"`);
    pick("Wall Push-Up").click();
    check($("swap-sheet").hidden && Workout.cur === at && Workout.step().type === "next" && Workout.step().key === "wallpushup" && Workout.steps[at + 1].key === "wallpushup" && Workout.steps.length === n,
      "choosing Wall Push-Up didn't go to its own Up next");
    check($("panel").textContent.includes("Wall Push-Up") && Video.key === "wallpushup", "the screen or the video still shows the old exercise");
    // kept for next time on every screen, in this plan only, and the link is as it was
    const again = Swaps.apply(parsePlan(link).plan), other = Swaps.apply(parsePlan(PROGRAMS.find((p) => p.id === "start").link).plan);
    check(again.days.filter((d) => d.kind === "workout").every((d) => !d.items.some((i) => i.key === "inclinepushup")), "the plan's other days still have Incline Push-Up");
    check(!other.days.some((d) => d.items.some((i) => i.key === "wallpushup")), "a choice in one plan changed another");
    check(Plans.current.link === link && planId(again) === planId(parsePlan(link).plan), "a choice changed the plan's link");
    const ai = parsePlan(UI.linkAsDone(Plans.current));
    check(!ai.problems.length && !ai.fixes.length && ai.plan.days[0].items[1].key === "wallpushup", "the AI that changes the plan doesn't get the exercise you do");
    Workout.exit();
    check($("day-body").textContent.includes("In place of Incline Push-Up"), "the day doesn't say what Wall Push-Up is in place of");
    UI.planView("lose"); check($("plan-view-body").textContent.includes("Wall Push-Up"), "the plan's preview doesn't show the exercise you do");
    // harder, straight away: back to the plan's own exercise leaves nothing stored, and beyond it works too
    openDay(0); Workout.start({ warm: false, cool: false, label: "swap" }); Workout.go(2);
    $("c-swap").click(); pick("Incline Push-Up").click();
    check(Workout.step().key === "inclinepushup" && Workout.step().dose.reps === "10–12" && !Object.keys(Swaps.mem).length, "harder didn't go back to the plan's own exercise and amount");
    $("c-swap").click(); [...$("swap-sheet").querySelectorAll("[data-c] b")].find((b) => b.textContent === "Push-Up").click();
    check(Workout.step().key === "pushup", "harder didn't go on past the plan's exercise");
    // a new amount changes in place, without losing the exercise you're in
    Workout.go(1); $("c-swap").click(); pick("Fewer reps").click();
    check(Workout.step().type === "work" && $("panel").textContent.includes("6–8") && Workout.steps[Workout.cur - 1].dose.reps === "6–8", "fewer reps didn't change the amount in place");
    Workout.exit();
    // a hold under way: shorter, from where it is
    Swaps.mem = {}; Plans.use(parsePlan("v1/t:Hold/mon:Core:planktaps.2x45s,deadbug.2x8").plan);
    openDay(0); Workout.start({ warm: false, cool: false, label: "hold" }); Workout.go(1); await settle(10);
    const left = Workout.timer.left;
    $("c-swap").click(); await settle(5);
    check(Math.abs(Workout.timer.left - left) < 0.6, "the hold's clock ran on while the choices were open");
    check(!pick("Dead Bug"), "offers an exercise the day already has");
    pick("Shorter hold").click();
    check(Workout.timer.phase === "hold" && Math.abs(Workout.timer.left - (left - 10)) < 0.6 && !Workout.timer.paused && Workout.part().dur === 35, "a shorter hold didn't carry on from where it was");
    Workout.exit();
    Swaps.mem = {}; Plans.use(null); await settle(0.5);
    return { name: "Easier or harder", steps: 0, lines: 0, fails };
  }

  /* ---------- a slow or stalled connection never costs a sentence (the owner heard the coach cut off, 2026-12-02) */
  async function slowClipsCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    try {
      // every clip a second and a half late (a poor connection): a whole session still says every line it should,
      // Up next's set-up lines included, since its count waits for the coach
      T.delay = 1500;
      const slow = await runSession(Plans.current.days[0], { warm: true, cool: true, label: "slow" });
      slow.fails.forEach((f) => fails.push(`every clip 1.5 s late: ${f}`));
      // one clip in five stalls for six seconds: it's said whole when it comes, never cut short by the next
      let n = 0; T.delay = () => (++n % 5 ? 200 : 6000);
      Object.assign(T, { said: [], overlaps: [], cuts: [] }); useSound("coach");
      openDay(0); demoIs(Workout.build(Workout.day, true, false)[0].key, 0);      // the coach's own walkthrough, not a lesson's
      Workout.start({ warm: true, cool: false, label: "stalls" });
      check(await until(() => Workout.step().type === "work", 300), "stalled clips: Up next never ended");
      const up = Workout.steps[0], said = T.said.map((x) => x.text);
      for (const m of expected(up)) check(said.includes(m), `stalled clips: Up next ended without "${m}"`);
      check(await until(() => Voice.idle(), 400), "stalled clips: the coach never finished the first exercise");
      check(!T.cuts.length && !T.overlaps.length, `a stalled clip was cut off or talked over: ${[...T.cuts, ...T.overlaps].slice(0, 3).join("; ")}`);
      // a clip that never starts: the coach moves on to the next line instead of waiting for good, and it stays silent
      const dead = SAY.line(up.key, "move", 0, Workout.variantOf(up.key)); T.delay = (text) => (text === dead ? Infinity : 0);
      Object.assign(T, { said: [], overlaps: [], cuts: [] });
      Workout.cur = 1; Workout.render();
      check(await until(() => Voice.idle(), 400), "a clip that never started stalled the coach for good");
      const after = T.said.map((x) => x.text);
      check(!after.includes(dead) && after.includes(SAY.key(up.key, Workout.variantOf(up.key))), "a clip that never started: the lines after it weren't said");
      check(!T.cuts.length && !T.overlaps.length, `after a clip that never started, a line was cut off or talked over: ${[...T.cuts, ...T.overlaps].slice(0, 3).join("; ")}`);
      Workout.exit(); await settle(0.5);
    } finally { T.delay = 0; demoIs(); }
    return { name: "Slow and stalled voice clips", steps: 0, lines: 0, fails };
  }

  /* ---------- the coach's timing on every ready-made plan, played the way people do (2026-12-09: the owner still
     heard the coach cut off or speak at the wrong moment). Two people: one who lets every count run and finishes
     each set in a realistic time, and one in a hurry (I'm ready after 6 s, All sets done after 45 s, Skip › halfway
     through a hold). Every clip is checked against the moment it's said: "Go" as a hold starts, "Ten seconds left"
     with ten seconds left, "Ten seconds. Get ready." ten seconds before a hold, "Switch sides" while changing sides,
     "Rest" while resting; none of those is dropped, and nothing is cut off or talked over. */
  const realisticSec = (z) => {
    const reps = Math.max(...String(z.reps || "10").match(/\d+/g).map(Number)), sides = /each (side|leg|direction|arm)/.test(z.unit || "") ? 2 : 1;
    return z.sets * (z.measure === "m" ? reps : reps * sides * 3) + (z.sets - 1) * (z.rest || 60);
  };
  // a person who taps at random (seeded): I'm ready, +15s, ‹, Again, All sets done, Pause and Resume, Skip ›
  const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  function fidget(random, dt) {
    const W = Workout, st = W.step(), ph = W.timer.phase, press = (id) => $(id) && !$(id).disabled && ($(id).click(), true);
    const maybe = (perSec) => random() < dt / perSec;
    if (W.timer.paused) { if (maybe(8)) press("c-pause"); return; }
    if (maybe(400) && W.cur > 0) return press("c-prev");
    if (st.type === "next") return maybe(20) ? press("c-done") : maybe(40) && press("c-add");
    if (ph === "hold") return maybe(60) ? press("c-done") : maybe(80) ? press("c-pause") : maybe(120) && press("c-again");
    if (ph) return maybe(10) ? press("c-done") : maybe(40) && press("c-pause");
    return maybe(60) ? press("c-done") : maybe(90) && press("c-again");
  }
  async function timedSession(day, opts, hurry, mode = "coach") {
    const fails = [], parts = [], W = Workout;   // parts: each step, or part of a hold, as it began
    Object.assign(T, { said: [], overlaps: [], overVideo: [], beepsOver: [], cuts: [], deviceSpeech: [], errors: [] });
    FY.reset(); useSound("coach"); demoIs();
    UI.openDay(day); W.start(opts);
    if (mode !== "coach") Sound.set(mode);
    let lastCur = -1, lastPi = -2, t0 = Date.now(), tap = null, last = Date.now();
    const random = typeof hurry === "number" ? rng(hurry) : null;
    // a new step or part of a hold: noted the moment it begins (a tap begins one too)
    const notice = () => {
      if (W.cur === lastCur && W.pi === lastPi) return;
      const st = W.step(), p = W.part(), now = Date.now();
      parts.push({ t: now, cur: W.cur, pi: W.pi, kind: st.type === "next" ? "next" : p ? p.kind : "work", dur: st.type === "next" ? W.timer.total : p ? p.dur : 0 });
      t0 = now; lastCur = W.cur; lastPi = W.pi;
      tap = random ? null : st.type === "next" ? (hurry ? 6 : null) : !st.dose.time ? (hurry ? 45 : realisticSec(st.dose)) : p?.kind === "hold" && hurry ? p.dur / 2 : null;
    };
    while ($("finished").hidden) {
      await step();
      notice();
      const st = W.step(), now = Date.now();
      if (random) { fidget(random, (now - last) / 1000); last = now; if (!$("finished").hidden) break; notice(); }
      if (tap != null && (now - t0) / 1000 >= tap) { tap = null; if (st.type === "next") W.ready(); else if (W.part()) W.skipPart(); else W.go(1); notice(); }
      if ((now - t0) / 1000 > 1500) { fails.push(`step ${W.cur + 1} stuck`); W.go(1); }
    }
    parts.push({ t: Date.now(), kind: "end" });
    await settle(5);
    const name = (i) => `step ${i + 1} ${W.steps[i]?.type} ${W.steps[i]?.key}`, n = (x) => (x == null ? "?" : x.toFixed(1));
    for (const s of mode === "coach" ? T.said : []) {
      const where = `${name(s.step)}, ${s.phase || "exercise"} at ${n(s.into)} s with ${n(s.left)} s left`;
      // "Go." as the hold starts, or as soon as a sentence still being finished allows
      const before = T.said[T.said.indexOf(s) - 1], free = Math.max(0, before ? (before.t + before.dur * 1000 - s.t) / 1000 + s.into : 0);
      if (s.text === SAY.go() && !(s.phase === "hold" && s.into <= Math.max(1.5, free + 1))) fails.push(`"Go." out of time: ${where}`);
      if (s.text === SAY.tenLeft() && !(s.phase === "hold" && s.left >= 8 && s.left <= 11)) fails.push(`"Ten seconds left." out of time: ${where}`);
      if (s.text === SAY.tenToGo() && !(["next", "rest"].includes(s.phase) && s.left >= 8 && s.left <= 11)) fails.push(`"Ten seconds. Get ready." out of time: ${where}`);
      if (s.text === SAY.switchSides() && s.phase !== "swap") fails.push(`"Switch sides." out of time: ${where}`);
      if (/^Rest \w+ (seconds|minutes?)\.$/.test(s.text) && s.phase !== "rest") fails.push(`"${s.text}" out of time: ${where}`);
    }
    if (!random && mode === "coach") parts.forEach((e, i) => {    // (in Video mode a demo with a voice speaks for itself)
      const end = parts[i + 1]?.t ?? Infinity, ran = (end - e.t) / 1000 >= e.dur - 0.5, at = `${name(e.cur)}${e.kind !== "work" && e.kind !== "next" ? ` ${e.kind}` : ""}`;
      const said = (test, from = e.t, to = end) => T.said.some((s) => s.t >= from && s.t < to && (typeof test === "string" ? s.text === test : test.test(s.text)));
      if (e.kind === "hold" && !said(SAY.go())) fails.push(`no "Go." as the hold started: ${at}`);
      if (e.kind === "hold" && e.dur >= 30 && ran && !said(SAY.tenLeft())) fails.push(`no "Ten seconds left.": ${at}`);
      if (e.kind === "swap" && !said(SAY.switchSides())) fails.push(`no "Switch sides." while changing sides (${e.dur} s): ${at}`);
      if (e.kind === "rest" && !said(/^Rest /)) fails.push(`no "Rest" while resting (${e.dur} s): ${at}`);
      if (e.kind === "next" && W.steps[e.cur].dose.time && ran && e.dur >= 12 && !said(SAY.tenToGo())) fails.push(`no "Ten seconds. Get ready." before the hold (a ${Math.round(e.dur)} s count): ${at}`);
      if (e.kind === "next" && !hurry) { const heard = T.said.filter((s) => s.step === e.cur).map((s) => s.text); for (const m of expected(W.steps[e.cur])) if (!heard.includes(m)) fails.push(`${at}: Up next ended without "${m.slice(0, 50)}"`); }
    });
    T.overlaps.forEach((o) => fails.push("talked over " + o));
    T.overVideo.forEach((o) => fails.push("two voices " + o));
    T.beepsOver.forEach((o) => fails.push(o));
    T.cuts.forEach((o) => fails.push("cut off " + o));
    T.deviceSpeech.forEach((t) => fails.push(`no recording for "${t}"`));
    T.errors.forEach((e) => fails.push("JS error " + e));
    $("done-close").click();
    return fails.map((f) => `${opts.label}${random ? ` (tapping at random, seed ${hurry})` : hurry ? " (in a hurry)" : ""}${mode !== "coach" ? ` (${mode})` : ""}: ${f}`);
  }
  async function coachTimingCheck({ only, delay = 0, mode = "coach", people = [false, true, 1, 2] } = {}) {
    T.delay = delay;
    const fails = [];
    let sessions = 0;
    for (const p of PROGRAMS) {
      if (only && !only.includes(p.id)) continue;
      for (const day of parsePlan(p.link).plan.days) {
        const label = `${p.id} ${day.name}`, runs = day.kind === "activity"
          ? [[{ warm: true, cool: false, label: `${label} warm-up` }], [{ warm: false, cool: true, label: `${label} cool-down` }]]
          : [[{ warm: true, cool: true, label }]];
        for (const [opts] of runs) for (const person of people) { fails.push(...await timedSession(day, opts, person, mode)); sessions++; }
      }
    }
    T.delay = 0;
    return { name: `Coach timing, every plan${mode !== "coach" ? ` (${mode} mode)` : ""}`, steps: sessions, lines: 0, fails };
  }
  // Again during a hold keeps the hold's clock; a clip the device pauses carries on from where it stopped
  async function coachTapsCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    if (!Plans.current) Plans.use(null);                    // the example plan
    Object.assign(T, { said: [], overlaps: [], cuts: [] }); FY.reset(); useSound("coach");
    openDay(0); Workout.start({ warm: false, cool: true, label: "taps" });
    const h = Workout.steps.findIndex((st) => st.type === "work" && st.dose.time >= 60);
    Workout.cur = h; Workout.render();
    await until(() => Workout.timer.phase === "hold" && Workout.timer.left < 45, 300);
    $("c-again").click();
    const k = Workout.steps[h].key, vi = Workout.variantOf(k);
    await until(() => Workout.timer.phase !== "hold", 60);
    const heard = T.said.map((x) => x.text);
    check(heard.includes(SAY.line(k, "move", 0, vi)), "Again during a hold didn't say the movement");
    check(heard.includes(SAY.tenLeft()), "Again during a hold lost its \"Ten seconds left.\"");
    // the device pauses a clip mid-sentence (another sound, an interruption): it's played on, not dropped
    Voice.sayNow([SAY.key(k, vi)]); await settle(0.3);
    const text = T.playingText, n = T.said.length; T.plays++; T.playingUntil = 0; Voice.el.onpause();
    await settle(1);
    check(T.said.slice(n).some((x) => x.text === text), "a clip the device paused wasn't played on");
    // a clip that stalls part-way is in the phone's log; one that only started late isn't (it's how to tell the phone from the TV)
    const el = Voice.el, noted = () => Diag.lines.filter((l) => l.includes("voice hesitated")).length;
    const play = async (stall) => {
      await until(() => Voice.idle(), 60); Voice.sayNow([SAY.line(k, "move", 0, vi)]);   // long enough to stall in
      Object.defineProperty(el, "currentTime", { configurable: true, get: () => at }); let at = 0;
      await settle(0.6); at = 0.1; el.ontimeupdate(); await settle(0.25); at = 0.35; el.ontimeupdate(); await settle(0.25 + stall); at = 0.6; el.ontimeupdate();
      delete el.currentTime; await until(() => Voice.idle(), 60);
    };
    const before = noted(); await play(0); check(noted() === before, "a clip that only started late was logged as a stutter");
    await play(0.6); check(noted() === before + 1, "a clip that stalled part-way wasn't logged");
    // a demo looping doesn't fill the phone's log, which has to hold a whole workout
    const lines = () => Diag.lines.filter((l) => l.includes(" video ")).length, had = lines();
    for (let n = 0; n < 50; n++) for (const s of [0, 1, 3, 1]) Video.onState(s);
    check(lines() <= had + 1, `a looping demo fills the phone's log (${lines() - had} lines for 50 loops)`);
    check(!T.cuts.length && !T.overlaps.length, `cut off or talked over: ${[...T.cuts, ...T.overlaps].join("; ")}`);
    Workout.exit(); await settle(0.5);
    return { name: "Again in a hold, a paused clip", steps: 0, lines: 0, fails };
  }

  /* ---------- our own films: the lesson in Up next, the loop beside the exercise, and what happens when a person,
     a slow network or the browser gets in the way (docs/decisions.md, Our own lessons) */
  async function lessonsCheck() {
    const films = filmed(), K = "rdl", plain = Object.keys(EX).find((k) => k !== K && EX[k].reps && EX[k].rest && !EX[k].videos[0].voice);    // what comes next: a silent demo, no film for now
    return withoutFilms(() => filmsCheck(films, K, plain), [plain]);
  }
  async function filmsCheck(films, K, plain) {
    const fails = [], W = Workout, check = (ok, msg) => { if (!ok) fails.push(msg); };
    // the films say what the library says now, in order, in recorded clips
    for (const key of films) {
      const f = FM.data[key], at = `${key}'s film`, from = f.lines.findIndex((l) => !Film.OPENING.includes(l.clip)), d = describe(key, 0);
      const want = [SAY.works(key, 0), ...(SAY.kit(key, 0) ? [SAY.kit(key, 0)] : []), ...d.setup.map((_, i) => SAY.line(key, "setup", i, 0)), ...walkthrough(key, 0)];
      const said = f.lines.slice(from).map((l) => l.text);
      want.forEach((t, i) => check(said[i] === t, `${at} says "${said[i]}", the library "${t}": make the film again`));
      check(said.length === want.length, `${at} says ${said.length} lines, not ${want.length}`);
      f.lines.forEach((l, i) => check(l.until > l.at && l.until <= f.seconds && !(f.lines[i + 1]?.at < l.until - 0.05), `${at}: "${l.text}" runs into the next line or past the end`));
      for (const list of ["words", "getinWords", "loopWords"]) (f[list] || []).forEach((w, i, all) => check(w.title && w.until > w.at && !(all[i + 1]?.at < w.until), `${at}: ${list} ${i + 1} has no title, or runs into the next`));
      for (const w of [...(f.words || []), ...(f.getinWords || []), ...(f.loopWords || [])]) check(/^[^a-z]/.test(w.title) && (!w.sub || /^[^A-Z]/.test(w.sub)), `${at}: "${w.title}" and "${w.sub}": a title starts with a capital, the quieter line that goes on from it doesn't`);
      for (const w of [...(f.getinWords || []), ...(f.loopWords || [])]) check(!w.line || f.lines.some((l) => l.clip === w.line), `${at}: the loop's or the getting-in's "${w.title}" names a line the film doesn't have (${w.line})`);
      // the files are there, and as long as the app will take them to be
      for (const [name, sec] of [["lesson.mp4", f.seconds], ["loop.mp4", f.loop], ...(EX[key].time ? [["getin.mp4", f.getin]] : [])]) {
        const long = await new Promise((yes) => { const v = document.createElement("video"); v.preload = "metadata"; v.muted = true; v.onloadedmetadata = () => yes(v.duration); v.onerror = () => yes(0); v.src = `films/${key}/${name}`; });
        check(Math.abs(long - sec) < 0.2, `${at}: films/${key}/${name} is ${long ? `${long.toFixed(1)} s long, lesson.json says ${sec}` : "missing, or can't be played"}`);
      }
      // it opens with the whole move while the coach says the name and what it works, then goes straight to the set-up;
      // how much is the plan's to say, and the coach says it at the end
      const before = f.lines.findIndex((l) => l.clip === "works"), then = f.lines[before + 1];
      check(f.lines.slice(0, before + 1).map((l) => l.clip).join() === "next,name,works" && !f.lines.some((l) => /^(sets|target|rest)$/.test(l.clip)), `${at}: it opens with ${f.lines.slice(0, before + 1).map((l) => l.clip).join(", ")}, not next, name, works`);
      check(f.lines[before].at <= 4 && then.at <= 8, `${at}: the first thing to do is said ${then.at} s in`);
      // a loop that keeps to one side of an exercise done a side at a time says there's another
      if (!EX[key].time && /each (side|leg|arm)/.test(EX[key].unit || "")) check((f.loopWords || []).some((w) => /other|switch/i.test(`${w.title} ${w.sub}`)), `${at}: the loop shows one side and never says to do the other (loopWords)`);
    }
    const f = FM.data[K], script = [SAY.works(K, 0), ...(SAY.kit(K, 0) ? [SAY.kit(K, 0)] : []), ...describe(K, 0).setup.map((_, i) => SAY.line(K, "setup", i, 0)), ...walkthrough(K, 0)];
    const texts = () => T.said.map((x) => x.text), times = (t) => texts().filter((x) => x === t).length;
    const panel = () => $("panel").querySelector('.tabs [aria-selected="true"]')?.dataset.sec;
    const filmOn = () => !$("film").hidden && FY.state !== 1, looping = () => filmOn() && !Film.loop.paused && Film.loop.classList.contains("now");
    const says = (clip, sec = 200) => until(() => FM.text === f.lines.find((l) => l.clip === clip).text && Date.now() < FM.until, sec);
    // no line lost, cut, said twice or talked over
    const whole = (name, { twice = false, cut = false } = {}) => {
      for (const t of script.filter((t) => t !== SAY.remember())) check(twice ? times(t) : times(t) === 1, `${name}: "${t.slice(0, 45)}" said ${times(t)} times`);
      check(cut || !T.cuts.length, `${name}: cut off ${T.cuts.join("; ")}`);
      check(!T.overlaps.length && !T.overVideo.length && !T.beepsOver.length, `${name}: ${[...T.overlaps, ...T.overVideo, ...T.beepsOver].join("; ")}`);
    };
    const open = async (o = {}, plan = `${K}.4x6-8,${plain}.3x10`, mode = "coach") => {
      W.exit(); await settle(1);
      demoIs(); FY.reset(); FM.reset(o); useSound("coach");
      Object.assign(T, { said: [], cuts: [], overlaps: [], overVideo: [], beepsOver: [], errors: [], delay: 0 });
      UI.openDay(parsePlan(`v1/t:T/mon:A:${plan}`).plan.days[0]); W.start({ warm: false, cool: false, label: "film" });
      if (mode !== "coach") Sound.set(mode);
    };

    // 1. left alone: the coach says the name, the film the rest, and the coach this plan's amount, last; then the loop,
    // and a quiet coach
    let name = "a lesson left alone";
    await open();
    check(W.timer.left > Film.length(), `${name}: the count starts at ${Math.round(W.timer.left)} s, too short for the lesson`);
    await settle(1);
    check(filmOn() && Film.el.classList.contains("now") && $("vid-count").textContent.includes("Lesson"), `${name}: the film isn't on screen`);
    check(Film.el.currentTime < 1.5, `${name}: the picture opens ${Film.el.currentTime.toFixed(1)} s in, not with the whole move`);
    await says("works"); check(panel() === "setup" && $("panel").querySelector(".cues:not([hidden]) li").classList.contains("on"), `${name}: the panel is past the first set-up line before the film gets to it`);
    for (const [clip, sec] of [["setup1", "setup"], ["move2", "move"], ["watch0", "watch"], ["feel0", "feel"]].sort((a, b) => f.lines.findIndex((l) => l.clip === a[0]) - f.lines.findIndex((l) => l.clip === b[0]))) {
      check(await says(clip) && W.step().type === "next", `${name}: ${clip} wasn't said in Up next`);
      await settle(0.1); check(panel() === sec, `${name}: the panel shows ${panel()} while the film says ${clip}`);
    }
    const taught = () => [".form", ".focus"].filter((c) => getComputedStyle($("taught").querySelector(c)).visibility === "visible").join();
    check(taught() === ".form", `${name}: the panel shows ${taught()} before the Focus`);
    await says("key"); await settle(0.1); check(taught() === ".focus" && $("taught").querySelector(".focus p").textContent === describe(K, 0).focus, `${name}: the panel shows ${taught()} while the film says the Focus`);
    await until(() => !Film.run, 60); await settle(0.3); check(taught() === ".form" && panel() === "setup", `${name}: after the lesson the panel shows ${taught()}`);
    await until(() => W.step().type === "work", 60); await settle(200);
    whole(name);
    check(times(SAY.sets(4)) === 1 && times(SAY.target({ ...W.step().dose })) === 1 && !T.said.some((x) => x.film && /^(name|next)$/.test(x.clip)), `${name}: the amount isn't this plan's, said once by the coach`);
    check(texts().indexOf(SAY.sets(4)) > texts().indexOf(SAY.key(K, 0)), `${name}: the amount wasn't said last, just before you start`);
    check(T.said.every((x) => x.step === 0), `${name}: the coach spoke again on the exercise screen: ${T.said.filter((x) => x.step).map((x) => x.text).join(" ")}`);
    check(looping() && $("film-again").hidden, `${name}: the loop isn't playing on the exercise screen, or Watch again is still there`);

    // 2. I'm ready mid-sentence: the sentence ends, the loop starts, and the coach says the rest, once
    name = "I'm ready mid-lesson";
    await open(); await says("move1"); await settle(0.5); $("c-done").click();
    check(W.step().type === "work" && !Film.el.paused, `${name}: the sentence stopped`);
    await until(() => looping(), 15); check(Date.now() >= FM.until - 100 && looping(), `${name}: no loop once the sentence was over`);
    await settle(200); whole(name);
    const amountFirst = () => { const at = texts().indexOf(SAY.target(W.step().dose)), then = T.said.findIndex((x) => x.step === 1 && !x.film && x.text !== SAY.sets(4)); return times(SAY.sets(4)) === 1 && times(SAY.target(W.step().dose)) === 1 && at === then; };
    check(amountFirst(), `${name}: the amount wasn't said, once, before the rest`);
    // and in the coach's opening, before the film has said a word
    name = "I'm ready in the opening";
    await open(); await settle(2); $("c-done").click(); await settle(200);
    check(!T.said.some((x) => x.film) && looping() && walkthrough(K, 0).every((t) => times(t) === 1) && amountFirst() && !T.cuts.length, `${name}: the walkthrough wasn't the coach's, over the loop`);
    // and straight on past the exercise: the sentence ends unseen, then the next exercise is introduced
    name = "two taps mid-lesson";
    await open(); await says("setup1"); await settle(0.5); $("c-done").click(); $("c-done").click();
    check(W.step().key === plain && $("film").hidden, `${name}: the film is still on screen`);
    await until(() => W.step().type === "work", 200); whole2(name);
    check(expected(W.steps[2]).every((t) => times(t) === 1), `${name}: the next exercise's Up next lost a line`);
    // and into another exercise with a lesson: its own lesson follows, whole
    const other = Object.keys(EX).find((k) => EX[k].film && k !== K), g = FM.data[other];
    name = "two taps into the next lesson";
    await open({}, `${K}.4x6-8,${other}.3x10`); await says("setup1"); await settle(0.5); $("c-done").click(); $("c-done").click();
    check(W.step().key === other, `${name}: not on the next exercise`);
    await until(() => W.step().type === "work", 300); await settle(1); whole2(name);
    check(filmOn() && looping() && Film.key === other, `${name}: no loop of ${other} (${Film.key})`);
    for (const l of g.lines.filter((l) => !["next", "sets", "target", "rest", "remember"].includes(l.clip))) check(times(l.text) === 1, `${name}: "${l.text.slice(0, 45)}" said ${times(l.text)} times`);

    // 3. Again replays it from the movement; ‹ starts it afresh
    name = "Again";
    await open(); await until(() => W.step().type === "work", 200); await settle(3); T.said = [];
    $("c-again").click(); await until(() => !Film.teaching(), 120); await settle(1);
    check(JSON.stringify(texts()) === JSON.stringify(walkthrough(K, 0)) && looping(), `${name}: said ${texts().length} lines, not the ${walkthrough(K, 0).length} of the walkthrough, or no loop after`);
    $("c-again").click(); await says("move0"); await settle(0.5); $("c-done").click(); await until(() => W.step().type === "work", 200); whole2(name);
    name = "‹ back to Up next";
    await open(); await says("move2"); W.ready(); await settle(1); $("c-prev").click(); T.said = [];
    await until(() => W.step().type === "work", 200); whole(name);

    // 4. paused by a tap on the picture, or by a question on screen: clock and film wait, and go on from the sentence's start
    for (const [what, stop, go] of [["a tap on the picture", () => $("film-tap").click(), () => $("film-tap").click()], ["✕, Keep going", () => $("exit-btn").click(), () => $("exit-keep").click()],
      ["Easier or harder, Keep it", () => $("c-swap").click(), () => $("swap-keep").click()]]) {
      name = `paused by ${what}`;
      await open(); await says("move1"); await settle(1); stop();
      const left = W.timer.left, n = T.said.length; await settle(20);
      check(W.timer.left === left && T.said.length === n && Film.el.paused, `${name}: something went on`);
      T.cuts = []; go(); await settle(2);
      check(T.said.at(-1).clip === "move1" && T.said.length === n + 1, `${name}: it didn't go on from the start of the sentence`);
      await until(() => W.step().type === "work", 200); await settle(100);
      check(texts().filter((t) => t === f.lines.find((l) => l.clip === "move1").text).length === 2 && script.every((t) => times(t) >= 1) && T.said.every((x) => x.step === 0) && !T.cuts.length, `${name}: the rest wasn't said once`);
    }
    name = "a new amount mid-lesson";
    await open(); W.plan = { link: `v1/t:T/mon:A:${K}.4x6-8`, days: [W.day] }; await says("move1"); $("c-swap").click(); T.cuts = [];
    [...$("swap-sheet").querySelectorAll("[data-c]")].find((b) => b.textContent.includes("More reps")).click(); await settle(1);
    check($("panel").textContent.includes("8–10") && T.said.filter((x) => x.clip === "setup0").length === 1 && !Film.el.paused, `${name}: the lesson started again, or the amount didn't change`);
    const oneAmount = () => { const said = texts().filter((t) => /reps/.test(t) && !script.includes(t)); return said.length === 1 && said[0] === SAY.target(W.step().dose); };
    await until(() => W.step().type === "work", 200); await settle(100); check(oneAmount(), `${name}: the coach said the old one, or not the new`);
    Swaps.mem = {};
    name = "a new amount as the old one is being said";
    await open(); await until(() => Voice.playing && Voice.line.amount, 200); W.plan = { link: `v1/t:T/mon:A:${K}.4x6-8`, days: [W.day] }; T.cuts = [];
    $("c-swap").click(); [...$("swap-sheet").querySelectorAll("[data-c]")].find((b) => b.textContent.includes("More reps")).click();
    await until(() => W.step().type === "work", 100); await settle(100); whole2(name);
    check(oneAmount(), `${name}: said "${T.said.slice(-4).map((x) => x.text).join(" ")}"`);
    Swaps.mem = {};
    // after the lesson: the loop runs on, and the coach says the new amount and nothing else
    const more = (label) => { W.plan = { link: `v1/t:T/mon:A:${K}.4x6-8`, days: [W.day] }; $("c-swap").click(); [...$("swap-sheet").querySelectorAll("[data-c]")].find((b) => b.textContent.includes(label)).click(); };
    for (const mode of ["coach", "off"]) {
      name = `a new amount after the lesson, ${mode}`; await open({}, undefined, mode); await until(() => !Film.run && (mode === "off" || (W.told && Voice.idle())), 200); await settle(1); $("c-add").click(); T.said = []; T.cuts = [];
      const at = Film.loop.currentTime; more("More reps"); await settle(0.5); check(looping() && !Film.run && Film.loop.currentTime >= at && $("panel").textContent.includes("8–10"), `${name}: the loop didn't run on, or the amount didn't change`);
      await settle(8); check(texts().join() === (mode === "coach" ? SAY.target(W.step().dose) : "") && W.step().type === "next", `${name}: said "${texts().join(" ")}"`);
      if (mode === "coach") { T.said = []; more("More reps"); more("Fewer reps"); await settle(8); check(texts().at(-1) === SAY.target(W.step().dose) && texts().length <= 2 && !T.cuts.length, `${name}, twice: said "${texts().join(" ")}"`); }
      T.said = []; await until(() => W.step().type === "work", 100); await settle(100); check(!T.said.length && looping(), `${name}: then said "${texts().join(" ")}"`); Swaps.mem = {};
    }
    name = "leaving"; W.exit(); check(Film.el.paused && Date.now() >= FM.until && Film.loop.paused, "leaving the workout didn't stop the film");

    // 5. sound off: it teaches in silence, for as long; the coach, switched on later, says what wasn't heard
    name = "sound off";
    await open({}, undefined, "off"); let shown = new Set(), n = T.said.length;
    while (W.step().type === "next") { await step(); if (Film.run?.open) shown.add(panel()); }
    check(T.said.length === n && ["setup", "move", "watch", "feel"].every((s) => shown.has(s)), `${name}: it spoke, or the panel didn't follow the film (${[...shown]})`);
    check((Date.now() - W.startedAt) / 1000 > Film.length(), `${name}: Up next didn't last as long as the lesson`);
    await settle(2); T.said = []; $("voice-btn").click(); await settle(200);
    check(walkthrough(K, 0).every((t) => times(t) === 1), `${name}, then on: the coach didn't go through the exercise`);
    name = "coach off and on mid-lesson";
    await open(); await says("setup1"); $("voice-btn").click(); check(Film.el.muted && !Film.el.paused, `${name}: the film isn't muted and playing on`);
    await settle(8); T.cuts = []; $("voice-btn").click();
    await until(() => W.step().type === "work", 200); await settle(200); whole3(name);

    // 6. YouTube's demo behind ‹ ›: the sentence ends, the coach says the rest; the choice is kept, and the film comes back
    name = "to the YouTube demo";
    await open(); await says("setup0"); $("vid-next").click(); await settle(1);
    check($("film").hidden && FY.state === 1 && !store.get("noFilm")[K] === false, `${name}: it isn't playing`);
    await until(() => W.step().type === "work", 200); await settle(200); whole(name);
    W.exit(); await settle(1); W.startPreview(K); await settle(1); check(FY.state === 1 && $("film").hidden, `${name}: the choice wasn't kept`);
    T.said = []; $("vid-prev").click(); await until(() => Voice.idle() && !Film.teaching(), 200);
    check(filmOn() && script.every((t) => times(t) === 1), "back to the film in a preview: no lesson");
    check(looping() && !$("film-again").hidden, "a preview's lesson isn't followed by the loop and Watch again");
    T.said = []; $("film-again").click(); await until(() => !Film.teaching(), 200); check(script.every((t) => times(t) === 1), "Watch again didn't play the lesson again");

    // 7. a film that can't be had, comes too late, breaks off or stands still: YouTube's demo and the coach, nothing lost
    for (const [what, o, during] of [["no films", { fail: "all" }], ["no loop", { fail: "loop.mp4" }], ["no timings", { fail: "lesson.json" }], ["a very slow network", { delay: 60000 }],
      ["a film that breaks off", {}, () => Film.el.onerror()], ["a film that stands still", {}, () => { Film.el.frozen = true; }]]) {
      name = what;
      await open(o);
      if (during) { await says("move0"); during(); }
      await until(() => W.step().type === "work", 300); if (during) Film.lessons.forEach((el) => { el.frozen = false; });
      await settle(200);
      check($("film").hidden && FY.state === 1, `${name}: the YouTube demo isn't on`);
      whole(name, { twice: !!during, cut: !!during });
    }
    // until it's there its first frame is on screen, as a picture; then the film itself
    name = "a film a little late"; await open({ delay: 6000 }); await settle(1);
    const first = $("film").querySelector("img"), playing = () => !!$("film").querySelector("video.now");
    check(filmOn() && !playing() && first.src.includes(`films/${K}/first.jpg`) && getComputedStyle(first).opacity === "1", `${name}: nothing to see meanwhile`);
    await until(playing, 20); check(playing(), `${name}: the picture stays`);
    await until(() => W.step().type === "work", 200); check(filmOn(), `${name}: given up on`); whole(name);
    // slow clips: the film waits for the coach to finish its opening
    name = "slow clips"; await open(); T.delay = 2500; W.render(); T.said = []; T.cuts = []; await until(() => W.step().type === "work", 300); T.delay = 0; whole(name);
    // the browser refuses its sound: it plays on without, and a tap on the picture brings it
    name = "sound refused"; await open({ refuse: true }); await settle(15);
    check(!Film.el.paused && Film.el.muted && !$("video-hint").hidden, `${name}: no silent film, or no hint`);
    FM.refuse = false; $("film-tap").click(); await settle(12); check(T.said.some((x) => x.film) && $("video-hint").hidden, `${name}: a tap didn't bring it`);

    // the loop stands still: it asks for a tap, a tap plays it (never pauses it), and the hint goes once the picture moves
    name = "a loop that stands still"; await open(); await until(() => W.step().type === "work" && looping() && !Film.run, 300); await settle(2);
    const hinted = () => !$("video-hint").hidden;
    Film.loop.frozen = true; await settle(8); check(hinted(), `${name}: it doesn't ask for a tap`);
    Film.loop.frozen = false; await settle(2); check(!hinted() && filmOn(), `${name}: the hint stays although it plays again`);
    Film.loop.frozen = true; await settle(8); $("film-tap").click(); Film.loop.frozen = false; await settle(2);
    check(!hinted() && !Film.still && !Film.loop.paused, `${name}: a tap paused it, or left the hint`);

    // 8. words over the picture, when the film leaves them to the app
    name = "words";
    const had = f.words; f.words = [{ at: 10, until: 14, title: "One", sub: "two" }, { at: 14, until: 18, title: "Three", bad: true }];
    try {
      await open({}, undefined, "off"); await until(() => Film.run?.open && Film.el.currentTime > 11, 20);
      check($("film-words").classList.contains("on") && $("film-words").textContent === "Onetwo", `${name}: not shown ("${$("film-words").textContent}")`);
      await until(() => Film.el.currentTime > 14.1, 20); check($("film-words").textContent === "Three" && $("film-words").classList.contains("bad"), `${name}: the mistake isn't marked`);
      await until(() => Film.el.currentTime > 18.1, 20); check(!$("film-words").classList.contains("on"), `${name}: still there after their time`);
    } finally { if (had) f.words = had; else delete f.words; }
    // 9. in the loop the panel shows the line its words stand for; between them it turns its own pages; a line you tap stays
    name = "the loop's words";
    const hadLoop = f.loopWords; f.loopWords = [{ at: 2, until: 5, title: "One", line: "move1" }, { at: 6, until: 9, title: "Two", line: "watch0" }, { at: 11, until: 14, title: "Three" }];
    try {
      for (const mode of ["off", "coach"]) {
        await open({}, undefined, mode); await until(() => W.step().type === "work" && looping() && !Film.run, 300);
        const at = (t) => { if (Film.loop.currentTime > t) Film.loop.currentTime = 0; return until(() => Film.loop.currentTime > t, 60); }, line = () => `${panel()}${[...$("panel").querySelectorAll(".cues:not([hidden]) li")].findIndex((li) => li.classList.contains("on"))}`;
        await at(1); await at(3); check(line() === "move1", `${name}, ${mode}: "One" stands beside ${line()}, not move1`);
        await at(8); check(line() === "watch0", `${name}, ${mode}: "Two" stands beside ${line()}, not watch0`);
        await at(12); check(line() === "watch0", `${name}, ${mode}: a word with no line of its own moved the panel to ${line()}`);
        Film.loop.currentTime = 2.5; await settle(0.3); W.render(); check(line() === "move1", `${name}, ${mode}: the exercise opens beside ${line()}, not the word already showing`);
        await at(1); $("panel").querySelector('[data-sec="feel"]').click(); await at(3); check(line() === "feel0", `${name}, ${mode}: the panel left the line you tapped for ${line()}`);
      }
      // skipping the lesson: the coach goes through it, and the words don't take the panel from it
      await open(); await settle(2); $("c-done").click(); await until(() => looping() && Voice.playing && Voice.line.show, 60);
      while (Voice.queue.some((l) => l.show) || Voice.playing) { await step(); const s = Voice.playing && Voice.line.show; if (s && s[0] === "move") check(panel() === "move", `${name}: the panel shows ${panel()} while the coach says a movement line`); }
    } finally { if (hadLoop) f.loopWords = hadLoop; else delete f.loopWords; }
    T.errors.forEach((e) => fails.push("JS error " + e));
    W.exit(); await settle(1); demoIs(); FM.reset();
    return { name: `Our own lessons (${films.length})`, steps: 0, lines: 0, fails };

    function whole2(name) { check(!T.cuts.length && !T.overlaps.length && !T.overVideo.length, `${name}: ${[...T.cuts, ...T.overlaps, ...T.overVideo].join("; ")}`); }
    // everything on the exercise's walkthrough heard at least once whole
    function whole3(name) { whole2(name); for (const t of walkthrough(K, 0)) check(times(t) >= 1, `${name}: never said "${t.slice(0, 45)}"`); }
  }

  /* ---------- a film of a hold, and of an exercise done one side at a time: with stand-ins until theirs exist. The
     picture is checked at every tick of every scenario: before a hold it gets in, by the clock; in the hold it's the
     loop, left alone; and it shows the side you're on */
  async function holdLessonsCheck() {
    return withFilms(["couch", "sarow", "doorway"], async () => {
      const fails = [], W = Workout, K = "couch", f = FM.data[K], check = (ok, msg) => { if (!ok) fails.push(msg); };
      const texts = () => T.said.map((x) => x.text), times = (t) => texts().filter((x) => x === t).length;
      const onScreen = () => (Film.on() ? Film.players.find((v) => v.classList.contains("now")) : null);
      const shows = () => { const el = onScreen(); return el === Film.getin ? "getin" : el === Film.loop ? "loop" : el ? "lesson" : null; };
      const mirrored = () => !!onScreen()?.classList.contains("mirror"), moving = () => !!onScreen() && !onScreen().paused;
      const script = (k = K) => [SAY.works(k, 0), SAY.kit(k, 0), ...describe(k, 0).setup.map((_, i) => SAY.line(k, "setup", i, 0)), ...walkthrough(k, 0)];
      const says = (clip, k = K) => until(() => FM.text === FM.data[k].lines.find((l) => l.clip === clip).text && Date.now() < FM.until, 200);
      const phase = (kind, set = 1, side = null) => until(() => { const p = W.part(); return p?.kind === kind && p.set === set && (!side || p.side === side); }, 900);
      const inHold = (sec) => until(() => W.timer.phase === "hold" && W.timer.total - W.timer.left >= sec, 200);
      const clean = () => { const bad = [...T.errors, ...T.cuts, ...T.overlaps, ...T.overVideo, ...T.beepsOver]; check(!bad.length, `${name}: ${bad.slice(0, 4).join("; ")}`); };
      const once = (list, what) => list.filter((t) => t !== SAY.remember()).forEach((t) => check(times(t) === 1, `${name}: ${what} "${t.slice(0, 45)}" said ${times(t)} times`));

      // the picture against the clock, a second after anything last changed it
      let last = "", since = 0;
      T.onTick = () => {
        const t = W.timer, st = W.step(), now = `${W.cur}/${W.pi}/${t.phase}/${t.paused}/${!!Film.run}/${Film.on()}/${!!Film.film?.loop}/${Math.round((t.left || 0) + Date.now() / 1000)}`;
        if (now !== last) { last = now; since = Date.now(); }
        if (!Film.on() || !Film.film.loop || Film.run || t.paused || Date.now() - since < 1000) return;
        const left = W.toHold(), n = FM.data[st.key].getin, at = `${name}: ${st.key} ${t.phase || st.type} ${W.part()?.side || ""} with ${t.left?.toFixed(1)} s left`;
        const want = left > 1.3 && left <= n - 0.3 ? "getin" : left > n + 0.3 || left == null ? "loop" : null;
        if (want) check(shows() === want, `${at}: the picture is the ${shows()}, not the ${want}`);
        if (want === "getin") check(Math.abs(Film.getin.currentTime - (n - left)) < 1.3, `${at}: ${Film.getin.currentTime.toFixed(1)} s into getting in, not ${(n - left).toFixed(1)}`);
        const waits = want === "loop" && left > 1;           // the side it was on, until getting in is due
        if (want) check(moving() && (waits || mirrored() === !!W.part()?.second), `${at}: it's ${moving() ? "on the wrong side" : "standing still"}`);
      };
      let name;
      const open = async (o = {}, plan = `${K}.2x60s,sarow.3x10`, mode = "coach") => {
        W.exit(); await settle(1);
        demoIs(); FY.reset(); FM.reset(o); useSound("coach"); last = "";
        Object.assign(T, { said: [], cuts: [], overlaps: [], overVideo: [], beepsOver: [], errors: [], delay: 0 });
        UI.openDay(parsePlan(`v1/t:T/mon:A:${plan}`).plan.days[0]); W.start({ warm: false, cool: false, label: "film" });
        if (mode !== "coach") Sound.set(mode);
      };
      const clock = /^(Go\.|Ten seconds left\.|Ten seconds\. Get ready\.|Switch sides\.|First side\.|Second side\.|Rest |Set )/;

      // 1. left alone, two sets of two sides
      name = "a hold left alone"; await open();
      await says("key"); const taughtAt = FM.until;
      check(await until(() => W.timer.phase === "hold", 90), `${name}: no hold`);
      check(Date.now() - taughtAt >= EX[K].getIn * 1000 - 500, `${name}: ${Math.round((Date.now() - taughtAt) / 1000)} s to get into position after the lesson, not ${EX[K].getIn}`);
      check(texts().indexOf(SAY.side("First side")) > texts().indexOf(SAY.key(K, 0)) && times(SAY.tenToGo()) === 1, `${name}: the first side, or the warning, wasn't said after the lesson`);
      check(f.getin - Film.getin.currentTime < 1.2, `${name}: at "Go." it was still ${(f.getin - Film.getin.currentTime).toFixed(1)} s from being in position`);
      for (const [set, side] of [[1, "First side"], [1, "Second side"], [2, "First side"], [2, "Second side"]]) {
        await phase("hold", set, side); await inHold(50);
        check($("film-again").hidden, `${name}: Watch again is still there in the hold`);
        check(W.part().set === set && W.part().side === side && shows() === "loop" && Film.loop.currentTime > 47 && mirrored() === (side === "Second side"), `${name}: set ${set}, ${side}: the ${shows()}, ${Film.loop.currentTime.toFixed(0)} s in${mirrored() ? ", mirrored" : ""}`);
      }
      await until(() => W.step().key === "sarow", 60); check(W.step().type === "next" && !mirrored(), `${name}: the next exercise starts on the other side`);
      once(script(), "the lesson's"); clean();
      check(T.said.filter((x) => x.step === 1).every((x) => clock.test(x.text)), `${name}: the coach spoke in the holds: ${T.said.filter((x) => x.step === 1 && !clock.test(x.text)).map((x) => x.text).join(" ")}`);
      // the words follow the picture to its other side
      name = "words on the second side"; await open({}, `${K}.1x60s`, "off"); await phase("hold", 1, "First side"); await inHold(3);
      check($("film-words").textContent === "Breathe" && !$("film-words").classList.contains("mirror"), `${name}: not shown on the first`);
      await phase("hold", 1, "Second side"); await inHold(3); check($("film-words").classList.contains("on") && $("film-words").classList.contains("mirror"), `${name}: they stayed where the picture now is`);
      Film.loop.classList.remove("now"); Film.getin.classList.add("now"); Film.follow(); check(!$("film-words").classList.contains("on"), `${name}: its words stand over the picture before it`);
      Film.appear(Film.loop); check($("film-words").classList.contains("on"), `${name}: its words didn't come with its picture`);

      // getting in, the panel shows the line its words stand for; the set-up is on the exercise's screen only while a film shows it
      name = "the getting-in's words";
      const line = () => { const li = $("panel").querySelector(".cues:not([hidden]) li.on"); return li ? li.parentNode.dataset.sec + [...li.parentNode.children].indexOf(li) : null; };
      const setupTab = () => { const b = $("panel").querySelector('.tabs [data-sec="setup"]'); return !!b && !b.hidden; };
      const getsIn = (t) => until(() => shows() === "getin" && Film.getin.currentTime >= t, 200);
      for (const mode of ["coach", "off"]) {
        await open({}, `${K}.1x60s`, mode); await getsIn(4); check(line() === "setup1", `${name}, ${mode}: Up next's "In" stands beside ${line()}, not setup1`);
        await getsIn(9); check(line() === "move0", `${name}, ${mode}: Up next's "Then" stands beside ${line()}, not move0`);
        await phase("hold", 1, "First side"); await inHold(10); check(!setupTab() && !/setup/.test(line()), `${name}, ${mode}: the set-up is on the hold's screen (${line()})`);
        await phase("swap"); await getsIn(4); check(line() === "setup1" && setupTab(), `${name}, ${mode}: changing sides, "In" stands beside ${line()}, not setup1`);
        await getsIn(9); check(line() === "move0" && !setupTab(), `${name}, ${mode}: changing sides, "Then" stands beside ${line()}, not move0, or the set-up's tab stayed`);
        await open({}, `${K}.1x60s`, mode); await phase("swap"); await getsIn(4); $("c-done").click(); await settle(1);
        for (let n = 0; n < 40; n++) { await settle(1); check(!/setup/.test(line()) && !setupTab(), `${name}, ${mode}: I'm ready while changing sides left the set-up in the hold (${line()})`); }
        clean();
      }

      // 2. I'm ready early
      name = "I'm ready mid-lesson"; await open(); await says("move1"); await settle(0.5); $("c-done").click();
      check(W.timer.phase === "hold" && !Film.el.paused, `${name}: no hold, or the sentence stopped`);
      await until(() => !Film.run, 15); await settle(0.5); check(shows() === "loop", `${name}: no loop after the sentence`);
      await until(() => W.step().key === "sarow", 600); once(walkthrough(K, 0), "the"); check(times(SAY.go()) === 4, `${name}: "Go." ${times(SAY.go())} times`); clean();
      name = "I'm ready in the opening"; await open(); await settle(2); $("c-done").click(); await until(() => W.step().key === "sarow", 600); once(walkthrough(K, 0), "the"); clean();
      name = "I'm ready while it gets in"; await open(); await until(() => !Film.run && W.timer.left < 12, 200); check(shows() === "getin", `${name}: it isn't`);
      $("c-done").click(); await settle(0.5); check(shows() === "loop" && moving(), `${name}: not straight to the hold`);
      const n0 = f.getin; f.getin = 15; await phase("swap"); await settle(2); check(shows() === "loop" && !mirrored(), `${name}: it's on the other side before it has got there`); f.getin = n0;
      await settle(1); check(shows() === "getin" && mirrored(), `${name}: changing sides isn't shown on the second side`); $("c-done").click(); await settle(0.5); check(shows() === "loop" && mirrored(), `${name}: the second side's hold isn't mirrored`); clean();

      // 3. +15s: more time, and the picture gets in later
      name = "+15s"; await open(); await until(() => !Film.run && W.timer.left < 12, 200); $("c-add").click(); await settle(1.2); check(shows() === "loop", `${name}: it didn't wait`);
      await phase("hold"); await phase("swap"); await settle(10); $("c-pause").click(); const more = W.timer.left; await settle(1.5); check(more > 23 && shows() === "loop" && mirrored(), `${name}: changing sides has ${more.toFixed(0)} s, with the ${shows()} on screen`);
      await phase("hold", 1, "Second side"); check(f.getin - Film.getin.currentTime < 1.2, `${name}: not in position at "Go."`); await until(() => W.step().key === "sarow", 600); clean();

      // 4. paused, from either side: the clock and the picture stop together, and go on together
      for (const [when, wait] of [["in a hold", () => inHold(20)], ["changing sides", async () => { await phase("swap"); await settle(6); }]]) for (const [what, stop, go] of [["a tap on the picture", "film-tap", "film-tap"], ["✕, Keep going", "exit-btn", "exit-keep"],
        ["Easier or harder, Keep it", "c-swap", "swap-keep"], ...(when === "in a hold" ? [["Pause", "c-pause", "c-pause"], ["Pause, then the picture", "c-pause", "film-tap"]] : [])]) {
        name = `${what} ${when}`; await open(); await wait(); $(stop).click(); await settle(0.1);
        const left = W.timer.left, el = onScreen(), t = el.currentTime; await settle(10);
        check(W.timer.left === left && el.paused && el.currentTime === t && $("hold-state").textContent === "Paused", `${name}: something went on`);
        $(go).click(); await settle(3); check(W.timer.left < left - 2 && !onScreen().paused && !Film.still && $("hold-state").textContent !== "Paused", `${name}: it didn't go on`);
      }
      name = "Skip while paused"; await open(); await inHold(20); $("c-pause").click(); await settle(1); $("c-done").click(); await settle(2); check(W.timer.phase === "swap" && !Film.still && moving(), `${name}: the picture stayed paused`);

      // paused before the film has come: it waits too, then shows
      for (const early of [true, false]) for (const wait of [2, 8]) {
        name = `Easier or harder ${early ? "in a hold" : "in Up next"}, the film still on its way, ${wait} s`; await open({ delay: 5000 }); if (early) $("c-done").click(); await settle(1);
        $("c-swap").click(); await settle(wait); check(Film.players.every((v) => v.paused), `${name}: a film started behind the sheet`);
        $("swap-keep").click(); await settle(7); check(!$("film").hidden && !Film.still && moving(), `${name}: no film afterwards`); await until(() => W.step().key === "sarow", 900); clean();
      }

      // 5. Again in a hold: the coach says it, the picture stays in the hold
      name = "Again in a hold"; await open(); await inHold(5); T.said = []; $("c-again").click(); await settle(1); check(shows() === "loop" && !Film.run, `${name}: the lesson took over`);
      await phase("swap"); once([...describe(K, 0).move.map((_, i) => SAY.line(K, "move", i, 0)), SAY.key(K, 0), SAY.tenLeft()], "the"); clean();
      name = "‹ back to the lesson"; $("c-prev").click(); await settle(1); T.said = []; await until(() => W.timer.phase === "hold", 200); once(script().slice(1), "the"); clean();
      name = "Watch again while getting in"; await open(); await until(() => !Film.run && W.timer.left < 9, 200); T.said = []; $("film-again").click(); await until(() => W.timer.phase === "hold", 200);
      once([...script(), SAY.side("First side"), SAY.tenToGo()], "the"); clean();

      // 6. sound off: the same picture, in silence; switched on later, the coach says what wasn't heard
      name = "sound off"; await open({}, undefined, "off"); let n = T.said.length; await until(() => !Film.run && Film.getting, 200); check(W.timer.left > 10, `${name}: ${W.timer.left} s to get in`);
      await phase("hold", 1, "Second side"); await inHold(5); check(T.said.length === n && shows() === "loop", `${name}: it spoke, or no loop`);
      $("voice-btn").click(); await until(() => W.step().key === "sarow", 600); once([...walkthrough(K, 0).slice(-1), SAY.side("First side")], "the"); clean();   // what's ahead on the hold's clock
      name = "coach off and on mid-lesson"; await open(); await says("setup1"); $("voice-btn").click(); await settle(8); $("voice-btn").click(); T.cuts = [];
      await until(() => W.timer.phase === "hold", 200); once([SAY.side("First side"), SAY.tenToGo(), SAY.key(K, 0)], "the"); await until(() => W.step().key === "sarow", 600); clean();
      name = "video mode"; await open({}, undefined, "video"); await until(() => W.step().key === "sarow", 900); once(script(), "the"); clean();

      // 7. a film missing, late or broken: YouTube's demo and the coach, nothing lost
      for (const [what, o, during] of [["no films", { fail: "all" }], ["no getting-in", { fail: "getin.mp4" }], ["no loop", { fail: "loop.mp4" }], ["a very slow network", { delay: 60000 }], ["a lesson that breaks off", {}, () => Film.el.onerror()]]) {
        name = what; await open(o); if (during) { await says("move0"); during(); T.cuts = []; }
        await until(() => W.timer.phase === "hold", 300); check($("film").hidden && FY.state === 1, `${name}: the YouTube demo isn't on`);
        await until(() => W.step().key === "sarow", 600); (during ? [SAY.key(K, 0)] : script()).forEach((t) => check(times(t) === 1, `${name}: "${t.slice(0, 45)}" said ${times(t)} times`));
        check(texts().filter((t) => t === SAY.side("First side")).length === 2, `${name}: the first side said ${times(SAY.side("First side"))} times`); clean();   // before the first hold, and in the rest
      }
      name = "a hold film that breaks in the hold"; await open(); await inHold(10); Film.loop.onerror(); await settle(1); check($("film").hidden && FY.state === 1 && W.timer.phase === "hold", `${name}: no YouTube demo`); await until(() => W.step().key === "sarow", 600); clean();
      name = "to YouTube's demo and back in a hold"; await open(); await inHold(10); $("vid-next").click(); await settle(3); check($("film").hidden && FY.state === 1, `${name}: not on`);
      await phase("hold", 1, "Second side"); await settle(3); $("vid-prev").click(); await settle(1); check(shows() === "loop" && mirrored(), `${name}: the ${shows()}, ${mirrored() ? "" : "not "}mirrored`); await until(() => W.step().key === "sarow", 600); clean();

      // 8. Easier or harder part-way
      const pick = (label) => { W.plan = { link: `v1/t:T/mon:A:${K}.2x60s`, days: [W.day] }; $("c-swap").click(); [...$("swap-sheet").querySelectorAll("[data-c]")].find((b) => b.textContent.includes(label)).click(); };
      name = "a longer hold mid-lesson"; await open(); await says("move1"); pick("Longer hold"); T.cuts = []; await settle(1); check(!Film.el.paused && T.said.filter((x) => x.clip === "setup0").length === 1, `${name}: the lesson started again`);
      await until(() => W.timer.phase === "hold", 200); check(W.timer.total === 70, `${name}: it's ${W.timer.total} s`); clean(); Swaps.mem = {};
      for (const [when, wait, said] of [["with time to say it", () => until(() => !Film.run && W.timer.left < 19, 200), 1], ["just before the hold", () => until(() => !Film.run && W.timer.left < 7, 200), 0]]) {
        name = `a longer hold after the lesson, ${when}`; await open(); await wait(); await settle(1); T.cuts = []; const left = W.timer.left, n = T.said.length; pick("Longer hold"); await settle(0.5);
        check(!Film.run && shows() === "getin" && moving() && W.timer.left <= left && $("panel").textContent.includes("1:10"), `${name}: the ${shows()}, ${W.timer.left} s left of ${left}`);
        await until(() => W.timer.phase === "hold", 100); const since = texts().slice(n).filter((t) => t !== SAY.go()); check(W.timer.total === 70 && since.filter((t) => t === SAY.target(W.step().dose)).length === said && since.length === said * 2, `${name}: said "${since.join(" ")}"`); clean(); Swaps.mem = {};
      }
      name = "a shorter hold in the hold"; await open(); await phase("hold", 1, "Second side"); await inHold(10); pick("Shorter hold"); await settle(2); check(shows() === "loop" && mirrored() && moving() && W.timer.total === 50, `${name}: the picture lost its place`); await until(() => W.step().key === "sarow", 600); Swaps.mem = {};

      // 9. leaving
      for (const [what, wait] of [["mid-lesson", () => says("move1")], ["while it gets in", () => until(() => Film.getting, 200)], ["in a hold", () => inHold(5)]]) {
        name = `leaving ${what}`; await open(); await wait(); W.exit(); await settle(0.5);
        check(Film.players.every((v) => v.paused) && Date.now() >= FM.until && $("film").hidden, `${name}: something still plays`);
      }

      // 10. a hold with no sides, and a preview (no clock: the lesson, then the hold)
      name = "a hold with no sides"; await open({}, "doorway.2x60s,sarow.3x10"); await until(() => W.step().key === "sarow", 900); once(script("doorway"), "the"); check(!texts().some((t) => /side\.$/.test(t) && T.said.find((x) => x.text === t).step < 2), `${name}: a side was named`); clean();
      name = "a hold's preview"; W.exit(); await settle(1); T.said = []; W.startPreview(K); await until(() => Voice.idle() && !Film.teaching(), 200); await settle(3); check(shows() === "loop" && !mirrored() && times(SAY.key(K, 0)) === 1, `${name}: the ${shows()}`);

      // 11. one side at a time, counted: one step, one side on screen throughout, and the lesson says to switch
      name = "the row"; await open({}, "sarow.3x10,couch.1x60s"); await until(() => W.step().type === "work", 200); await settle(150);
      once(script("sarow"), "the"); check(shows() === "loop" && moving() && !mirrored() && W.step().key === "sarow" && T.said.every((x) => x.step === 0), `${name}: the ${shows()}, or the coach spoke again`); clean();
      name = "the row, I'm ready mid-lesson"; await open({}, "sarow.3x10"); await says("setup2", "sarow"); $("c-done").click(); await settle(200); once(walkthrough("sarow", 0), "the"); clean();

      // 12. and people: patient, in a hurry, and tapping at random
      const day = parsePlan("v1/t:T/mon:A:sarow.3x10,couch.2x60s,doorway.2x60s").plan.days[0];
      for (const person of [false, true, 1, 2, 3, 4, 5, 6]) for (const mode of person === false ? ["coach", "video"] : ["coach"]) { name = "people"; last = ""; FM.reset(); fails.push(...await timedSession(day, { warm: false, cool: false, label: "hold films" }, person, mode)); }
      T.errors.forEach((e) => fails.push("JS error " + e));
      W.exit(); await settle(1); demoIs();
      return { name: "Our own lessons, holds and one side at a time (stand-ins)", steps: 0, lines: 0, fails: [...new Set(fails)] };
    });
  }

  /* ---------- picture and coach together: on a demo with `sync` marks, what's on screen is what's being said */
  // the marked demos, counted exercises or timed ones
  const markedDemos = (timed) => Object.keys(EX).filter((key) => !!EX[key].time === timed).flatMap((key) => EX[key].videos.map((v, vi) => ({ key, vi, v, s: v.sync }))).filter((x) => x.s);
  async function followCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    const marked = markedDemos(false);
    const inside = (t, [from, to], slack = 0) => t >= from - slack && t <= to + slack;
    for (const { key, vi, v, s } of marked) {
      const d = describe(key, vi), count = { move: d.move.length, rep: d.rep ? 1 : 0 }, trim = [v.start || 0, (v.end || Infinity) - 0.5];
      for (const span of [s.setup, s.reps]) check(!span || (span[1] - span[0] >= 8 && inside(span[0], trim) && inside(span[1], trim)), `${key}: a marked part is too short (YouTube's title shows at every loop) or outside the demo's trim`);
      for (const part of Object.keys(count)) {
        const at = s.at[part] || [];
        check(at.length === count[part], `${key}: marks for ${at.length} of ${count[part]} ${part} lines`);
        at.forEach((ms, i) => check(ms.length && ms.every((t) => inside(t, s.reps)), `${key}: a moment of ${part} line ${i + 1} is outside the reps`));
      }
    }
    // Up next for a demo: a warm-up move in the warm-up, as it's always done, any other as a main exercise
    const open = (key, amount) => {
      const warm = WARMUP.includes(key);
      UI.openDay(parsePlan(`v1/t:T/mon:A:${warm ? "rdl" : key}.${amount}`).plan.days[0]);
      Workout.start({ warm, cool: false, label: "follow" });
      const at = Workout.steps.findIndex((x) => x.key === key); if (at) Workout.go(at);
    };
    // a session on each: at every tick, the picture is in the part the line belongs to (half a second to get there)
    for (const { key, vi, s } of marked) {
      const d = describe(key, vi);
      demoIs(key, vi); FY.reset(); useSound("coach"); T.said = []; T.cuts = [];
      open(key, "3x10");
      const L = lineOf(key, vi), of = {};
      for (const [part, n] of [["setup", describe(key, vi).setup.length], ["move", describe(key, vi).move.length], ["rep", 1]]) for (let i = 0; i < n; i++) if (part !== "rep" || describe(key, vi).rep) of[L(part, i)] = [part, i];
      const wrong = new Set();
      const watch = async (sec) => {
        for (const until = Date.now() + sec * 1000; Date.now() < until;) {
          await step();
          const now = T.said.at(-1), talking = Date.now() < T.playingUntil, [part, i] = (talking && of[now.text]) || [], into = now ? (Date.now() - now.t) / 1000 : 0, t = FY.time();
          if (part && into > 1.3 && !inside(t, (part === "setup" && s.setup) || s.reps, 0.6)) wrong.add(`${key}: at ${t.toFixed(1)} s during "${now.text.slice(0, 40)}"`);
          // half a second in, the picture is half a second past one of the line's moments
          if (part && part !== "setup" && s.at[part]?.[i] && into > 0.5 && into < 0.8 && !s.at[part][i].some((m) => inside(t - into, [m - 0.7, m + 0.7]))) wrong.add(`${key}: "${now.text.slice(0, 40)}" is said at ${(t - into).toFixed(1)} s, not at one of its moments`);
          const quiet = Voice.idle() ? (Date.now() - Voice.lastEnd) / 1000 : 0;
          if (Workout.step()?.type === "work" && quiet > 2 && !inside(t, s.reps, 0.6)) wrong.add(`${key}: at ${t.toFixed(1)} s with the coach quiet, not in its reps`);
        }
      };
      const next = Workout.step();
      if (s.at.setup) {                                         // Up next to the end of its count: the set-up lines' own moments
        check(s.at.setup.length === d.setup.length && s.at.setup.every((t) => t == null || inside(t, s.setup)), `${key}: set-up marks don't fit its lines or its set-up`);
        const heard = {};
        for (const end = Date.now() + 90000; Workout.step() === next && Date.now() < end;) {
          await watch(0.2);
          const now = T.said.at(-1), i = now && Date.now() < T.playingUntil && of[now.text]?.[0] === "setup" ? of[now.text][1] : null;
          if (i != null && heard[i] == null && Date.now() - now.t > 600) heard[i] = FY.time() - (Date.now() - now.t) / 1000;
        }
        s.at.setup.forEach((t, i) => check(t == null || Math.abs(heard[i] - t) < 0.8, `${key}: set-up line ${i + 1} is said at ${heard[i]?.toFixed(1)} s, not ${t}`));
        const close = FY.seeks.find((j, n) => n && j.at - FY.seeks[n - 1].at < 5000);
        check(!close, `${key}: in Up next, jumped to ${close?.t} s within 5 s of the last jump`);
        Workout.exit(); await settle(0.5); T.said = []; FY.reset();
        open(key, "3x10");
      }
      const upNext = Workout.step();
      await until(() => Workout.step() !== upNext || T.said.some((x) => x.text === L("setup", 0)), 60);
      await watch(1.5);
      const started = Date.now();
      Workout.ready();                                          // I'm ready, part-way through a set-up sentence
      if (s.setup) check(T.playingUntil && inside(FY.time(), s.setup, 0.6), `${key}: I'm ready took the picture off the set-up sentence being finished`);
      await watch(260);
      check(walkthrough(key, vi).every((m) => T.said.some((x) => x.text === m)), `${key}: a line was never said`);
      const jumps = FY.seeks.filter((j) => j.at > started + 1000), close = jumps.find((j, n) => n && j.at - jumps[n - 1].at < 5000);
      check(!close, `${key}: jumped to ${close?.t} s within 5 s of the last jump (YouTube's title covers the picture after each)`);
      wrong.forEach((w) => fails.push(w));
      // it breaks off part-way (YouTube's error 5): it's loaded again, each time, not given up on
      for (let n = 0; n < 2; n++) { const was = FY.loads; Video.onError(5); await settle(12); await until(() => FY.state === 1, 1); check(FY.loads > was && FY.state === 1 && $("video-fallback").hidden, `${key}: a demo that broke off wasn't loaded again`); }
      // paused by you: the picture is left alone, and nothing starts it again
      FY.seeks = []; Video.yt.pauseVideo(); $("c-again")?.click(); await settle(30);
      check(FY.state === 2 && !FY.seeks.length, `${key}: a demo you paused was moved or started again`);
      // its own voice: it plays whole, never moved by a line
      Video.yt.playVideo(); await settle(1);
      if (Video.talks()) {
        $("sound-btn").click(); FY.seeks = []; await settle(25);
        check(!FY.seeks.length || FY.seeks.every((x) => x.t === (Video.current().start || 0)), `${key}: a demo telling its own story was moved`);
      }
      Workout.exit(); await settle(0.5);
    }
    // the set-up's jump comes at any point of the reps' loop, depending on how much is said before it (sets, amount,
    // kit): never within 5 s of that loop, and every set-up line is still said before Up next ends
    for (const { key, vi, s } of marked.filter((x) => x.s.setup)) for (const amount of ["1x8", "2x10", "3x12", "4x15"]) for (const late of [0, 2500, 5000]) {
      demoIs(key, vi); FY.reset({ delay: 300 + late }); useSound("coach"); T.said = [];
      open(key, amount);
      const next = Workout.step(), L = lineOf(key, vi);
      await until(() => Workout.step() !== next, 120);
      const close = FY.seeks.find((j, n) => n && j.at - FY.seeks[n - 1].at < 5000);
      check(!close, `${key} ${amount}: in Up next, jumped to ${close?.t} s within 5 s of the last jump`);
      check(describe(key, vi).setup.every((_, i) => T.said.some((x) => x.text === L("setup", i) && x.step === Workout.cur - 1)), `${key} ${amount}: Up next ended before its set-up was said`);
      Workout.exit(); await settle(0.5);
    }
    // a trimmed demo without marks keeps to its trim, also after ⟲ (YouTube then forgets endSeconds)
    // (one that has marks plays here without them: every short one may have some)
    const plain = Object.keys(EX).find((k) => { const v = EX[k].videos[0]; return v.end && !EX[k].time && v.end - (v.start || 0) < 16; }), clip = EX[plain].videos[0], marks = clip.sync;
    delete clip.sync;
    try {
      demoIs(plain, 0); FY.reset(); useSound("coach"); Workout.startPreview(plain); await settle(4); Video.restart(); FY.seeks = [];
      let most = 0; for (let i = 0; i < 160; i++) { await step(); most = Math.max(most, FY.time()); }
      check(most < clip.end + 0.6 && FY.seeks.length >= 2, `a trimmed demo played on to ${most.toFixed(1)} s`);
    } finally { if (marks) clip.sync = marks; }
    Workout.exit(); await settle(0.5); demoIs();
    return { name: `Picture and coach together (${marked.length} demos)`, steps: 0, lines: 0, fails };
  }
  // The same on a hold, which runs on a clock: the picture gets in as you do, reaches the hold with "Go." and stays in
  // it, while the coach says every line of the hold at the very moment it would without marks
  async function followHoldsCheck() {
    const fails = [], check = (ok, msg) => { if (!ok && !fails.includes(msg)) fails.push(msg); }, marked = markedDemos(true), W = Workout;
    const inside = (t, [from, to], slack = 0.6) => t >= from - slack && t <= to + slack;
    const open = (key, vi, amount, o = {}) => {
      demoIs(key, vi); FY.reset(o); useSound("coach"); Object.assign(T, { said: [], cuts: [], overlaps: [] });
      UI.openDay(parsePlan(`v1/t:T/mon:A:${key}.${amount}`).plan.days[0]); W.start({ warm: false, cool: false, label: "holds" });
    };
    const apart = (what) => { const j = FY.seeks.find((x, n) => n && x.at - FY.seeks[n - 1].at < 5000); check(!j, `${what}: jumped to ${j?.t} s within 5 s of the last jump`); };
    // The whole exercise, each count left to run (or I'm ready `tap` seconds into it). What was said once holding: which
    // part of the exercise, how far into it. watch(t, hold, into): at every tick, the picture's second
    const play = async (tap, watch = () => {}) => {
      let timer = null, began = 0;
      while ($("finished").hidden && W.cur < 2) {
        await step();
        if (W.timer !== timer) { timer = W.timer; began = Date.now(); }
        const into = (Date.now() - began) / 1000;
        if (tap != null && timer.phase !== "hold" && into >= tap) { W.ready(); continue; }
        watch(FY.time(), timer.phase === "hold", into);
      }
      const said = T.said.filter((x) => x.step === 1).map((x) => `${x.text} (part ${x.pi + 1}, ${x.phase} at ${Math.round(x.into * 4) / 4} s)`);
      await settle(1); W.exit(); await settle(0.5);
      return said;
    };
    for (const { key, vi, v, s } of marked) {
      const name = `${key} ${vi + 1}`, d = describe(key, vi), start = (s.setup || s.reps)[0], L = lineOf(key, vi), trim = [v.start || 0, (v.end || Infinity) - 0.5];
      for (const span of [s.setup, s.reps]) check(!span || (span[1] - span[0] >= 8 && inside(span[0], trim, 0) && inside(span[1], trim, 0)), `${name}: a marked part is too short or outside the demo's trim`);
      check(!s.at?.move && !s.at?.rep, `${name}: a hold's lines keep to its clock: no moments for them`);
      check(!s.setup || (s.go != null && s.at.setup.length === d.setup.length && s.at.setup.every((t) => t == null || inside(t, s.setup, 0)) && s.setup[0] < s.reps[0] && s.setup[1] >= s.reps[0]), `${name}: its set-up needs a moment (or null) per line and a \`go\`, and to run on into the hold`);
      check(s.go == null || (s.go - start >= 1 && s.go - start <= 10 && s.reps[1] - s.go >= 5), `${name}: \`go\` isn't 1 to 10 s after the getting-in starts, or is too near the hold's end`);
      for (const amount of ["1x15s", "2x30s", "2x60s"]) for (const late of [0, 2500]) {
        const what = `${name} ${amount}`, heard = {};
        open(key, vi, amount, { delay: 300 + late });
        const cameIn = {};                                     // the holds the picture has settled in
        const said = await play(null, (t, hold, into) => {
          const now = T.said.at(-1), i = now && Date.now() < T.playingUntil ? d.setup.findIndex((_, n) => now.text === L("setup", n)) : -1;
          if (i >= 0 && Date.now() - now.t > 600) { heard[i] ??= t - (Date.now() - now.t) / 1000; if (Date.now() - now.t > 1300) check(inside(t, s.setup || s.reps), `${what}: at ${t.toFixed(1)} s during set-up line ${i + 1}`); }
          if (!hold) return;
          // "Go.": the picture is coming out of the getting-in (up to 5 s further on, when one jump did for two)
          if (s.go != null && into < 0.3) check(inside(t, [s.go - 0.5, s.go + 5.5]), `${what}: at ${t.toFixed(1)} s as the hold starts, not coming up to it from ${s.go} s`);
          if (inside(t, s.reps, 0)) cameIn[W.pi] = true;
          if (into > 1) check(inside(t, s.reps) || (!cameIn[W.pi] && s.go != null && t >= s.go - 0.5 && t < s.reps[0]), `${what}: at ${t.toFixed(1)} s, ${into.toFixed(0)} s into the hold`);
        });
        s.at?.setup?.forEach((t, i) => check(t == null || Math.abs(heard[i] - t) < 0.8, `${what}: set-up line ${i + 1} is said at ${heard[i]?.toFixed(1)} s, not ${t}`));
        apart(what);
        check(!T.cuts.length && !T.overlaps.length, `${what}: cut off or talked over: ${[...T.cuts, ...T.overlaps][0]}`);
        check(EX[key].time < 30 || amount === "1x15s" || said.filter((x) => x.startsWith(SAY.tenLeft())).length === W.steps[1].seq?.filter((p) => p.kind === "hold").length, `${what}: "Ten seconds left." is missing from a hold`);
        delete v.sync;
        try { open(key, vi, amount, { delay: 300 + late }); const plain = await play(null); const n = said.findIndex((x, i) => x !== plain[i]); check(n < 0 && said.length === plain.length, `${what}: the hold's lines waited for the picture: "${said[n]}", without marks "${plain[n]}"`); } finally { v.sync = s; }
      }
      // I'm ready at any point: the picture is in the hold, or on its way there, within seconds, and never jumps twice in a row
      for (const tap of [1, 6, 14, 19, 25]) {
        open(key, vi, "2x30s");
        await play(tap, (t, hold, into) => { if (hold && into > 8) check(inside(t, [Math.min(s.reps[0], s.go ?? s.reps[0]), s.reps[1]]), `${name}, I'm ready after ${tap} s: at ${t.toFixed(1)} s, ${into.toFixed(0)} s into the hold`); });
        apart(`${name}, I'm ready after ${tap} s`);
        check(!T.cuts.length, `${name}, I'm ready after ${tap} s: cut off ${T.cuts[0]}`);
      }
      // paused by you, it's left alone; a demo telling its own story plays whole; a preview says it all and ends in the hold
      open(key, vi, "1x60s"); await until(() => W.timer.phase === "hold", 120); await settle(5);
      Video.yt.pauseVideo(); FY.seeks = []; await settle(40); check(FY.state === 2 && !FY.seeks.length, `${name}: a demo you paused was moved`); W.exit(); await settle(0.5);
      open(key, vi, "1x60s");
      if (Video.talks()) { Sound.set("video"); FY.seeks = []; await settle(90); check(FY.seeks.every((x) => x.t === (v.start || 0)), `${name}: a demo telling its own story was moved`); }
      W.exit(); await settle(0.5);
      FY.reset(); useSound("coach"); T.said = []; W.startPreview(key);
      await until(() => Voice.idle(), 200); await settle(3);
      check(walkthrough(key, vi).every((m) => T.said.some((x) => x.text === m)), `${name}: its preview left a line out`);
      check(inside(FY.time(), s.reps), `${name}: its preview ends at ${FY.time().toFixed(1)} s, not in the hold`); apart(`${name}, preview`);
      W.exit(); await settle(0.5);
    }
    demoIs();
    return { name: `Picture and coach together, holds (${marked.length} demos)`, steps: 0, lines: 0, fails };
  }

  /* ---------- the sound link to a TV: open for the whole session, never after it or behind another app; no Web Audio */
  async function soundLinkCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    let hidden = false;
    Object.defineProperty(document, "hidden", { configurable: true, get: () => hidden });
    const look = async (h) => { hidden = h; document.dispatchEvent(new Event("visibilitychange")); await settle(0.5); };
    try {
      check(Link.el.paused, "the sound link is open before a session starts");
      useSound("coach"); openDay(0); Workout.start({ warm: true, cool: false, label: "link" }); await settle(1);
      check(!Link.el.paused && Link.el.loop && Link.el.src.startsWith("data:audio/wav"), "the sound link didn't open with the session");
      Link.el.paused = true;
      check(await until(() => !Link.el.paused, 60), "the device stopped the sound link and the coach's next line didn't open it again");
      await look(true); check(Link.el.paused, "the sound link stayed open behind another app");
      await settle(30); check(Link.el.paused, "a line said while the app was hidden opened the sound link");
      await look(false); check(!Link.el.paused, "the sound link didn't open again on coming back");
      Workout.exit(); check(Link.el.paused, "the sound link stayed open after leaving");
      await look(true); await look(false); check(Link.el.paused, "coming back to the app opened the sound link with no session");
      openDay(0); Workout.start({ warm: false, cool: false, label: "link" }); await settle(1); Workout.finish();
      check(!Link.el.paused, "the sound link closed before the coach's last line"); await settle(12);
      check(Link.el.paused, "the sound link stayed open after the workout finished");
      check(!T.webAudio, `Web Audio was used ${T.webAudio} times: it makes iPhones play every sound on the smallest buffer`);
      // beeps are whole sound files made on the device
      const bytes = atob(wavUrl(0.14, (t) => 0.18 * Math.sin(2 * Math.PI * 660 * t)).split(",")[1]);
      check(bytes.startsWith("RIFF") && bytes.length === 44 + 2 * Math.round(0.14 * 24000), "a beep isn't a whole WAV file");
      Workout.exit(); await settle(0.5);
    } finally { delete document.hidden; }
    return { name: "Sound link to the TV", steps: 0, lines: 0, fails };
  }

  /* ---------- plan links, the AI message, and a recording for everything a plan can ask for */
  function planCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    const ex = parsePlan(EXAMPLE_PLAN.link);
    check(!ex.problems.length && !ex.fixes.length, `example plan link has problems: ${[...ex.problems, ...ex.fixes].join("; ")}`);
    check(ex.plan?.link === EXAMPLE_PLAN.link, "example plan link doesn't come back unchanged");
    check(ex.plan?.days.map((d) => d.kind).join() === "workout,workout,workout,activity,workout,workout,activity", "example plan's days aren't Mon–Sun with Thursday and Sunday activities");
    // forgiving: spaces, case, near-miss names, odd numbers
    const loose = parsePlan(`${SITE}#V1/t:My Plan/Monday:Leg Day: Box-Squat.3x9–11, sarow.9x25, planktaps.3x33, rdl.3x10s/wed:walk.32m`);
    check(!loose.problems.length, `forgiving link reported problems: ${loose.problems.join("; ")}`);
    const mon = loose.plan?.days[0], items = mon?.items || [];
    check(loose.plan?.title === "My Plan" && mon?.name === "Leg Day", "titles with spaces weren't read");
    check(items[0]?.key === "boxsquat" && items[0]?.reps === "8–10", "near-miss name or odd range wasn't fixed");
    check(items[1]?.sets === 5 && items[1]?.reps === "20", "too many sets/reps weren't brought into range");
    check(items[2]?.time === 35, "a hold wasn't rounded to 5 seconds");
    check(items[3]?.reps === EX.rdl.reps, "seconds on a rep exercise didn't fall back to its reps");
    check(loose.plan?.days[1]?.kind === "activity" && loose.plan.days[1].activity.mins === 30, "activity minutes weren't read");
    // what can't be fixed is reported
    const bad = parsePlan("v1/t:X/mon:A:bulgariansplitsquat.3x8,sarow.3x10/tue:B:walk.30m,sarow.3x10/fun:C:sarow/mon:D:rdl");
    check(bad.problems.length === 4, `expected 4 problems, got ${bad.problems.length}: ${bad.problems.join("; ")}`);
    check(bad.plan?.days.length === 2, "the usable days of a link with problems weren't kept");
    check(parsePlan("").plan === null && parsePlan("").problems.length === 1, "an empty link wasn't reported");
    check(parsePlan("v2/t:X/mon:A:sarow").problems.some((p) => /newer version/.test(p)), "a newer link version wasn't reported");
    // the warm-up and cool-down never repeat a move the day already has
    for (const p of PROGRAMS) for (const day of parsePlan(p.link).plan.days) {
      const parts = Workout.parts(day), own = new Set(day.items.map((i) => i.key));
      check(![...parts.warm, ...parts.cool].some((e) => own.has(e.key)), `${p.id} ${day.name}: the warm-up or cool-down repeats one of the day's own moves`);
    }
    // the AI message lists every exercise, and its example link is valid
    const prompt = coachPrompt(), exampleLink = prompt.match(/^Example: (\S+)/m)?.[1];
    for (const k of Object.keys(EX)) if (!WARMUP.includes(k)) check(new RegExp(`^${k}: `, "m").test(prompt), `the AI message doesn't list ${k}`);
    // each chat's link carries the message exactly (the copy-and-paste ones carry none)
    for (const cur of [null, EXAMPLE_PLAN.link]) for (const ai of AI_CHATS) {
      const text = coachPrompt(cur), link = chatLink(ai, text);
      if (ai.paste) { check(link === ai.url, `${ai.name}: copy-and-paste, but the link carries the message`); continue; }
      const q = link.slice(ai.url.length), back = decodeURIComponent(ai.plus ? q.replace(/\+/g, " ") : q);
      check(back === text && !/[#&]/.test(q), `${ai.name}: the link doesn't carry the message exactly`);
      check(link.length < 16000, `${ai.name}: a ${link.length}-character link is longer than chats' servers reliably accept`);
    }
    const exP = parsePlan(exampleLink || "");
    check(exampleLink && !exP.problems.length && !exP.fixes.length, `the AI message's example link isn't valid: ${[...exP.problems, ...exP.fixes].join("; ")}`);
    check(coachPrompt(EXAMPLE_PLAN.link).includes(EXAMPLE_PLAN.link), "the change-my-plan message doesn't include the plan");
    // every phrase any plan can make the coach say is recorded
    const missing = allPhrases().filter((t) => !Voice.manifest[clipId(t)]);
    missing.slice(0, 5).forEach((t) => fails.push(`no recording for "${t}"`));
    if (missing.length > 5) fails.push(`…and ${missing.length - 5} more phrases with no recording`);
    return { name: "Plan links & AI message", steps: 0, lines: 0, fails };
  }
  // A plan that isn't the example: other amounts, every newer exercise, a stretch day and an activity day
  const USER_PLAN = "v1/t:Test-Plan/mon:Full-Body:sarow.4x6-8,planktaps.2x20s,suitcase.2x60,boxsquat.5x15-20,couch.1x15s/tue:Batch-1-A:bwsquat.3x10,gobletsquat.2x8-10,splitsquat.2x8,inclinepushup.2x10,pushup.2x8,bandpulldown.2x12-15"
    + "/wed:Walk:walk.30m/thu:Batch-1-B:bandrow.2x12,glutebridge.2x12,deadbug.2x8,birddog.2x8,sideplank.2x30s,wallslide.2x10"
    + "/fri:Batch-2:legpress.2x10,latpulldown.2x10-12,cablerow.2x10,chestpress.2x10,bbsquat.2x6-8,deadlift.2x5,benchpress.2x6-8,ohp.2x6-8,bbrow.2x8-10"
    + "/sat:Stretch:pigeon.2x30s,hamstring.1x15s";

  // My week: the days follow when you train (schedule in plan.js), and the screen says where you are
  function weekCheck() {
    const fails = [], check = (ok, msg) => { if (!ok) fails.push(msg); };
    const at = (d, h = 18) => new Date(2026, 10, d, h).getTime();       // November 2026: the 16th is a Monday
    const names = (s) => s.upcoming.map((u) => `${DAY_NAMES[new Date(u.date).getDay()].slice(0, 3)} ${u.day.name}`).join(", ");
    const ready = (pid) => parsePlan(PROGRAMS.find((p) => p.id === pid).link).plan;
    const start = ready("start"), id = planId(start), L = (...e) => e.map(([i, d]) => ({ plan: id, i, at: at(d) }));
    check(names(schedule(start, [], at(17, 9))) === "Tue Full Body A, Thu Full Body B, Sat Full Body C, Sun Walk", "a plan started on a Tuesday doesn't start that day, spaced as the plan is");
    check(names(schedule(start, [], at(16, 9))) === "Mon Full Body A, Wed Full Body B, Fri Full Body C, Sat Walk", "a plan started on a Monday isn't its written week");
    check(names(schedule(start, L([0, 17]), at(18, 9))).startsWith("Thu Full Body B"), "the next session isn't spaced from the last one as the plan spaces them");
    check(names(schedule(start, L([0, 17]), at(17, 21))).startsWith("Thu Full Body B"), "a session done today is still offered today");
    check(names(schedule(start, L([0, 17]), at(20, 9))).startsWith("Fri Full Body B, Sun Full Body C"), "a missed session didn't wait (due today, the rest moved along)");
    const away = schedule(start, L([0, 7]), at(17, 9));
    check(away.back && names(away).startsWith("Tue Full Body B"), "after a week away it doesn't pick up where you left off");
    check(schedule(start, L([0, 17], [1, 19], [2, 21]), at(22, 9)).done.length === 3, "a finished round isn't kept until the next one starts");
    check(schedule(start, L([0, 17], [1, 19], [2, 21], [0, 24]), at(25, 9)).done.length === 1, "a new round didn't start with its first session");
    check(schedule(start, [{ ...L([0, 17])[0], plan: "other" }], at(18, 9)).done.length === 0, "another plan's session counted in this one");
    const lose = ready("lose");
    check(names(schedule(lose, [{ plan: planId(lose), i: 0, at: at(16) }], at(19, 9))).startsWith("Thu Strength B, Fri Brisk Walk, Sat Strength C"), "walks didn't keep their place after the session before them");
    const own = examplePlan(), fixed = schedule(own, [{ plan: planId(own), i: 0, at: at(16) }], at(17, 9));
    check(fixed.fixed && names(fixed).startsWith("Tue Lower Body A, Wed Active Recovery, Thu Football Match"), "a plan with a match day didn't keep its weekdays");
    check(fixed.done.length === 1 && fixed.size === 5, "a fixed plan's round isn't the calendar week");

    // the screen
    const draw = (log) => { History.mem = log; UI.show("home"); return $("days"); };
    const walk0 = (p) => p.days.findIndex((d) => d.kind === "activity");
    const day = 864e5, now = Date.now();
    Plans.use(start);
    let el = draw([]), top = el.querySelector(".day-card.today");
    check(top && /Today/.test(top.textContent) && top.textContent.includes("Full Body A"), "a new plan's first workout isn't today");
    check(!el.querySelector(".round"), "an empty round is shown");
    check(el.textContent.includes("Miss a day and your plan waits for you"), "My week doesn't say the plan waits for you");
    const restRow = el.querySelector(".coming .coming-row.rest")?.textContent || "";
    check(/Rest day/.test(restRow) && /Tomorrow/.test(restRow), "Coming up doesn't show the rest day between sessions");
    check(el.querySelector(".day-card.today .day-muscles .fig.full svg") && el.querySelector(".day-card.today .muscle-groups .names"), "My week's next workout doesn't show its muscle map");
    check([...el.querySelectorAll(".coming .coming-row")].every((r) => r.querySelector(r.classList.contains("rest") ? ".day-ic svg" : ".fig.badge svg, .day-ic svg")), "a day in Coming up has no muscle badge or icon");
    check(Object.keys(ACTIVITIES).every((k) => DAY_ICONS[k]), "an activity has no icon for Coming up");
    check(/^[A-Z][a-z]+(, [a-z]+)*( and [a-z]+)? · \d+ exercises$/.test(UI.daySummary(start.days[0])), `a day's line doesn't name the body areas it works: "${UI.daySummary(start.days[0])}"`);
    UI.planView("start");
    check([...$("plan-view-body").querySelectorAll(".plan-day.rest")].length >= 2, "a plan's preview doesn't show its rest days");
    check(/Today/.test($("plan-view-body").querySelector(".plan-day .label")?.textContent || ""), "a plan's preview doesn't start today");
    check(/^[A-Z][a-z]+(, [a-z]+)*( and [a-z]+)?$/.test($("plan-view-body").querySelector(".plan-day .areas")?.textContent || ""), "a plan's preview doesn't name the body areas each day works");
    check([...$("plan-view-body").querySelectorAll(".plan-day")].every((c) => c.querySelector(".fig.badge svg, .day-ic svg")), "a day in a plan's preview has no muscle badge or icon");
    // how a plan's days fall is said above them: from the day you start, or on the weekdays a match fixes
    const whenAbove = () => { const n = $("plan-view-body").querySelector(".plan-when"), d = $("plan-view-body").querySelector(".plan-day");
      return n && d && n.compareDocumentPosition(d) & Node.DOCUMENT_POSITION_FOLLOWING ? n.textContent : ""; };
    check(!$("plan-view-body").querySelector(".plan-when"), "your own week's preview explains when to start it");
    UI.planView("gym-first");
    check(/^Your first workout is the day you start/.test(whenAbove()), "a plan's preview doesn't say, above its days, that the first workout is the day you start");
    const joint = UI.planEntry("joint").plan, sat = new Date(2026, 11, 5, 9).getTime(), mon = new Date(2026, 11, 7, 9).getTime();
    check(UI.calendarNote(joint, sat) === "This plan keeps its weekdays, because Football Match is on Thursdays. To begin with Upper Body A, start on Monday."
      && UI.calendarNote(joint, mon).endsWith("To begin with Upper Body A, start today."), `a plan with a match doesn't say its week starts on its first day: "${UI.calendarNote(joint, sat)}"`);
    UI.planView("joint");
    check(/^This plan keeps its weekdays/.test(whenAbove()), "the preview of a plan with a match doesn't say, above its days, that it keeps its weekdays");
    el = draw([{ day: "t", at: now - day, mins: 30, plan: id, i: 0 }]); top = el.querySelector(".day-card.today");
    check(/Up next/.test(top.textContent) && top.textContent.includes("Full Body B") && /Rest today/.test(top.textContent), "the day after a session doesn't say rest, then what's next");
    check(/1 of 3/.test(el.querySelector(".round")?.textContent || "") && /Yesterday/.test(el.querySelector(".round").textContent), "this round doesn't show yesterday's session");
    // a finished day opens like the days to come, says it's done and when, and offers to start again
    el.querySelector(".round .round-row")?.click();
    check(!$("day").hidden && $("day-kicker").textContent === "Done · Yesterday" && $("day-title").textContent === start.days[0].name
      && $("start-btn")?.textContent.startsWith("Start again"), "a finished day in This round doesn't open as done with Start again");
    el = draw([{ day: "t", at: now - day, mins: 30, plan: id, i: 0 }]);
    el.querySelector(".coming-row[data-u]")?.click();
    check(!$("day").hidden && $("start-btn")?.textContent.startsWith("Start workout"), "a day still to come doesn't say Start workout");
    // a session done on another device is ticked off from its day screen, and a marked one can be undone
    check(!$("day-unmark") && !$("start-bar").contains($("day-mark")), "Mark it as done isn't a quiet line at the end of the day");
    const marking = start.days.indexOf(Workout.day);
    $("day-mark")?.click();
    check(UI.screen === "home" && History.mem.length === 2 && History.mem[1].marked && History.mem[1].i === marking && History.mem[1].plan === id,
      "Mark it as done doesn't tick the session off and return to My week");
    check(/2 of 3/.test($("days").querySelector(".round")?.textContent || "") && /Workouts done: 2/.test($("days").textContent), "a marked session isn't in This round and the count");
    $("days").querySelectorAll(".round .round-row")[0]?.click();
    check(!$("day-unmark") && !$("day-mark"), "a session you played can be undone or marked again");
    UI.show("home"); $("days").querySelectorAll(".round .round-row")[1]?.click();
    $("day-unmark")?.click();
    check(UI.screen === "home" && History.mem.length === 1 && /1 of 3/.test($("days").querySelector(".round")?.textContent || ""), "undoing a marked session doesn't take it back");
    UI.planView("start"); $("plan-view-body").querySelector(".plan-day")?.click();
    check(!$("day-mark"), "a plan's preview offers Mark it as done");
    UI.openDay(start.days[walk0(start)]);
    check(!$("day-mark"), "an activity can be marked as done");
    el = draw([{ day: "t", at: now - 10 * day, mins: 30, plan: id, i: 0 }]); top = el.querySelector(".day-card.today");
    check(/Welcome back/.test(top.textContent) && top.textContent.includes("Full Body B"), "coming back after a gap doesn't welcome you back to the next session");
    check(/Workouts done: 1/.test(el.textContent), "the workout count is missing");
    // an activity shows its icon wherever a workout day shows its muscles
    const walk = start.days.findIndex((d) => d.kind === "activity");
    el = draw([{ day: "t", at: now - day, mins: 30, plan: id, i: walk - 1 }]); top = el.querySelector(".day-card.today");
    check(top.textContent.includes(start.days[walk].name) && top.querySelector(".act-head .day-ic svg"), "My week's next card has no icon for an activity");
    UI.openDay(start.days[walk]);
    check($("day-body").querySelector(".match-card .day-ic svg"), "an activity's day screen has no icon");
    // Diagnostics opens below the page's last line: it has to come into view, or the tap seems to do nothing
    UI.show("home"); $("diag").hidden = true; $("diag-open").click();
    const copy = $("diag-copy").getBoundingClientRect();
    check(copy.height && copy.top >= 0 && copy.bottom <= innerHeight - 60, `Diagnostics opened out of sight (Copy log at ${Math.round(copy.top)} of ${innerHeight})`);
    $("diag-open").click(); check($("diag").hidden, "a second tap didn't close Diagnostics"); scrollTo(0, 0);
    // a session counts once its exercises are done: reaching the cool-down is enough
    History.mem = [];
    UI.openDay(start.days[0]); Workout.start({ warm: false, cool: true, label: "t" });
    Workout.cur = Workout.steps.findIndex((st) => st.section === "cool"); Workout.render();
    check(History.mem.length === 1 && History.mem[0].i === 0 && History.mem[0].plan === id, "a session left at the cool-down wasn't counted");
    Workout.finish();
    check(History.mem.length === 1, "a session was counted twice");
    Workout.exit();
    History.mem = [];
    Plans.use(null);
    return { name: "My week", steps: 0, lines: 0, fails };
  }

  async function run({ days, previews = true, layout = true } = {}) {
    SELFTEST.done = false;
    await ready();
    Plans.use(null);                                            // the example plan (nothing saved in test mode)
    days ??= Plans.current.days.map((_, i) => i);               // (after: a new visitor has no plan until now)
    const results = [];
    const safely = async (name, f) => { SELFTEST.at = name; try { return await f(); } catch (e) { return { name, steps: 0, lines: 0, fails: ["test crashed: " + e.message] }; } };
    await Figure.load();                                        // badges and figures are part of the layout
    results.push(wordingCheck());
    results.push(await safely("Demo stamps", demoStampCheck));
    results.push(await safely("Muscle map", muscleCheck));
    results.push(await safely("Exercise details", async () => detailsCheck()));
    results.push(await safely("Exercises tab", exercisesCheck));
    results.push(await safely("Plans tab", plansCheck));
    results.push(await safely("My week", async () => weekCheck()));
    results.push(await safely("Player extras and files", extrasCheck));
    results.push(await safely("Kit, holds and whole sentences", followAlongCheck));
    results.push(await safely("Easier or harder", swapCheck));
    results.push(await safely("Slow and stalled voice clips", slowClipsCheck));
    results.push(await safely("Our own lessons", lessonsCheck));
    results.push(await safely("Our own lessons, holds and one side at a time", holdLessonsCheck));
    results.push(await safely("Sound link to the TV", soundLinkCheck));
    results.push(await safely("Picture and coach together", followCheck));
    results.push(await safely("Picture and coach together, holds", followHoldsCheck));
    results.push(await safely("Plan links & AI message", async () => planCheck()));
    const sessions = async (plan, which) => {
      for (const i of which) {
        const day = plan.days[i], name = `${DAY_NAMES[day.d].slice(0, 3)} ${day.name}`;
        if (day.kind === "activity") {
          results.push(await safely(`${name} warm-up`, () => runSession(day, { warm: true, cool: false, label: `${name} warm-up` })));
          results.push(await safely(`${name} cool-down`, () => runSession(day, { warm: false, cool: true, label: `${name} cool-down` })));
        } else results.push(await safely(name, () => runSession(day, { warm: true, cool: true, label: name })));
      }
    };
    await sessions(Plans.current, days);
    if (days.length) {
      const user = parsePlan(USER_PLAN).plan;
      await sessions(user, user.days.map((_, i) => i).filter((i) => user.days[i].kind !== "activity"));
    }
    if (previews) for (const p of PROGRAMS.filter((x) => x.link !== EXAMPLE_PLAN.link)) {   // every ready-made plan plays
      const plan = parsePlan(p.link).plan;
      await sessions(plan, plan.days.map((_, i) => i).filter((i) => plan.days[i].kind !== "activity"));
    }
    if (previews) {
      results.push(await safely("Coach timing, every plan", () => coachTimingCheck()));
      results.push(await safely("Coach timing, every plan (video mode)", () => coachTimingCheck({ mode: "video", people: [false, true] })));
      results.push(await safely("Again in a hold, a paused clip", () => withoutFilms(coachTapsCheck)));
      results.push(await safely("Previews", runPreviews));
      results.push(await safely("Sound buttons & video sound", () => withoutFilms(runSoundScenarios)));
    }
    if (layout) results.push(await safely("Layout", () => withFilms(["couch", "sarow", "doorway"], async () => layoutCheck())));
    const bad = results.filter((r) => r.fails.length);
    SELFTEST.report = [`SELFTEST ${bad.length ? "FAIL" : "PASS"} (${results.length} parts)`,
      ...results.map((r) => `${r.fails.length ? "✗" : "✓"} ${r.name}${r.steps ? ` · ${r.steps} steps` : ""}${r.lines ? ` · ${r.lines} lines` : ""}`
        + (r.fails.length ? "\n    " + r.fails.slice(0, 8).join("\n    ") + (r.fails.length > 8 ? `\n    …and ${r.fails.length - 8} more` : "") : "")),
    ].join("\n");
    SELFTEST.done = true;
    let box = document.getElementById("selftest-report");       // visible on devices without a console
    if (!box) {
      box = Object.assign(document.createElement("pre"), { id: "selftest-report" });
      box.style.cssText = "position:fixed;inset:0;z-index:9999;margin:0;padding:16px;overflow:auto;background:#000;color:#fff;font:13px/1.4 monospace;white-space:pre-wrap";
      document.body.appendChild(box);
    }
    box.textContent = SELFTEST.report;
    return SELFTEST.report;
  }

  window.SELFTEST = { run, ready, lessonsCheck, holdLessonsCheck, coachTimingCheck, coachTapsCheck, followCheck, swapCheck, layoutCheck, wordingCheck, demoStampCheck, planCheck, detailsCheck, done: false, report: "", timers };
  if (QUERY.get("selftest") !== "manual") rawTimeout(() => run(), 300);
})();
