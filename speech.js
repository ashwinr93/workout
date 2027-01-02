/* Everything the coach says. Every phrase is pre-recorded as audio/<clipId>.m4a by
   tools/make_audio.py, which reads allPhrases() from this file. */

const SPOKEN_NAMES = {
  catcow: "Cat cow, into child's pose", armcircles: "Arm circles", threadneedle: "Thread the needle",
  hip9090: "Ninety ninety hip swivels", revlungetwist: "Reverse lunge with a twist",
  inclinepress: "Neutral grip incline press", sarow: "Single arm dumbbell row",
  floorpress: "Dumbbell floor press", csrow: "Chest supported incline row",
  facepull: "Face Pulls", pullapart: "Band Pull-Aparts", rdl: "Romanian deadlift",
  boxsquat: "Box squat to the bench", slbridge: "Single leg glute bridge",
  calfraise: "Standing calf raises", planktaps: "Plank with shoulder taps",
  couch: "Couch stretch", doorway: "Doorway chest stretch",
  tibraise: "Tibialis raises", seatedohp: "Seated neutral grip overhead press",
  pullover: "Dumbbell pullovers", hammercurl: "Incline hammer curls",
  triceps: "Triceps extensions", ytw: "Y, T, W raises", dbrevlunge: "Dumbbell reverse lunges",
  sumodl: "Sumo deadlift", stepup: "Step ups", suitcase: "Suitcase carries",
  pigeon: "Pigeon pose, or figure four", crossbody: "Cross body shoulder stretch",
  tricepsstretch: "Overhead triceps stretch", hamstring: "Hamstring doorway stretch", lyinghamstring: "Lying hamstring stretch",
  nordic: "Nordic hamstring curl", copenhagen: "Copenhagen plank",
  bwsquat: "Bodyweight squat", gobletsquat: "Goblet squat", splitsquat: "Split squat",
  inclinepushup: "Incline push ups", pushup: "Push ups", bandpulldown: "Band pulldown",
  bandrow: "Band seated row", glutebridge: "Glute bridge", dbglutebridge: "Dumbbell glute bridge", deadbug: "Dead bug", birddog: "Bird dog",
  sideplank: "Kneeling side plank", wallslide: "Wall slides",
  legpress: "Leg press", latpulldown: "Lat pulldown", cablerow: "Seated cable row", chestpress: "Machine chest press",
  bbsquat: "Barbell back squat", deadlift: "Barbell deadlift", benchpress: "Barbell bench press",
  ohp: "Barbell overhead press", bbrow: "Barbell bent over row",
  tablerow: "Table rows", lowjacks: "Low impact jacks", curlup: "McGill curl up", legcurl: "Seated leg curl", legext: "Leg extensions",
};

// Written text → words that read naturally aloud
function speakable(t) {
  return t
    .replace(/\s*–\s*(?=\d)/g, " to ")
    .replace(/°/g, " degrees")
    .replace(/≤/g, "at most ")
    .replace(/(\d)\s*kg\b/g, "$1 kilograms")
    .replace(/(\d)\s*cm\b/g, "$1 centimeters")
    .replace(/(\d)\s*m\b/g, "$1 meters")
    .replace(/Figure-4/g, "Figure four")
    .replace(/[–—;]/g, ",");
}
const NUM_WORDS = ["zero", "one", "two", "three", "four", "five"];
const sentence = (t) => (/[.!?]$/.test(t.trim()) ? t.trim() : t.trim() + ".");
const durationWords = (sec) => sec % 60 ? `${sec} seconds` : sec === 60 ? "one minute" : `${NUM_WORDS[sec / 60]} minutes`;
// A dose's amount as written: "10–12 reps each side", "40 m carry, …"
const amountText = (d) => `${d.reps}${d.measure === "m" ? " m" : ""} ${d.unit}`;
// Between the sets of a counted exercise (no timer: how long matters little for this audience, so the
// usual 60–90 s reads "a minute or two"; the heavy lifts' 2–3 minutes and the short rests a plan chose
// on purpose are said as they are; docs/decisions.md, Player screen)
const restText = (sec) => (sec >= 60 && sec < 120 ? "Rest a minute or two between sets"
  : `Rest ${sec % 60 ? `${sec} seconds` : `${sec / 60} minutes`} between sets`);
const lowerFirst = (t) => t[0].toLowerCase() + t.slice(1);
const upperFirst = (t) => t[0].toUpperCase() + t.slice(1);
// A description line (library.js, describe) said as one sentence: "Instruction: reason." A mistake is
// named as one before it is described, and its fix follows at once.
function lineSpoken(part, l) {
  const [a, b] = lineParts(l);
  if (part === "watch") return `${sentence(speakable(`A common mistake is ${lowerFirst(a)}`))} ${sentence(speakable(upperFirst(b)))}`;
  return sentence(speakable(b ? `${a}: ${b}` : a));
}

const SAY = {
  name: (key, vi) => sentence(variant(key, vi).spoken),
  // d: a dose (plan.js)
  target: (d) => d.time ? sentence(`${d.moving ? "Keep going" : "Hold"} for ${durationWords(d.time)}${d.perSide ? " each side" : ""}`)
                        : sentence(speakable(amountText(d))),
  key: (key, vi) => sentence(speakable(variant(key, vi).key)),
  // part: setup | move | rep | feel | watch (rep has one line, i is ignored)
  line: (key, part, i, vi) => { const d = describe(key, vi); return lineSpoken(part, part === "rep" ? d.rep : d[part][i]); },
  sets: (n) => `${NUM_WORDS[n][0].toUpperCase()}${NUM_WORDS[n].slice(1)} sets.`,      // before the amount: "Three sets."
  restBetween: (sec) => sentence(sec >= 60 && sec < 120 ? restText(sec) : `Rest ${durationWords(sec)} between sets`),
  // "You need a dumbbell and a bench, set flat." (null when it needs nothing)
  kit: (key, vi) => {
    const { need, optional } = kitFor([{ key, vi }]), note = variant(key, vi).kitNote, names = (ks) => listText(ks.map((k) => KIT[k].name));
    if (!need.length && !optional.length) return null;
    return need.length ? sentence(`You need ${names(need)}${note ? `, ${note}` : ""}${optional.length ? `, and ${names(optional)} if you like` : ""}`)
      : sentence(`You can add ${names(optional)} if you like`);
  },
  setOf: (s, n) => `Set ${NUM_WORDS[s]} of ${NUM_WORDS[n]}.`,
  remember: () => "Remember,",               // leads into the Focus cue, said last
  lastSet: () => "Last set.",
  side: (side) => sentence(side),            // "First side." / "Second side."
  switchSides: () => "Switch sides.",
  go: () => "Go.",
  tenLeft: () => "Ten seconds left.",
  rest: (sec) => `Rest ${durationWords(sec)}.`,
  nextUp: () => "Next up,",
  firstUp: () => "First up,",
  // said in the rest before a main exercise: "This one works your quads, glutes and hamstrings."
  works: (key, vi) => {
    const names = variant(key, vi).muscles.main.map((m) => MUSCLES[m].toLowerCase());
    const list = names.length > 1 ? `${names.slice(0, -1).join(", ")} and ${names.at(-1)}` : names[0];
    return `This one ${EX[key].type === "stretch" ? "stretches" : "works"} your ${list}.`;
  },
  tenToGo: () => "Ten seconds. Get ready.",
  done: () => "Workout complete. Nice work.",
};

// Stable short id for a phrase: FNV-1a hash of the text
function clipId(text) {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  return h.toString(16).padStart(8, "0");
}

// Every phrase the app can say, for any plan
function allPhrases() {
  const out = new Set();
  for (const [key, ex] of Object.entries(EX)) {
    doseOptions(key).forEach((d) => out.add(SAY.target(d)));
    ex.videos.forEach((_, vi) => {
      out.add(SAY.name(key, vi)); out.add(SAY.key(key, vi)); out.add(SAY.works(key, vi));
      if (SAY.kit(key, vi)) out.add(SAY.kit(key, vi));
      const d = describe(key, vi);
      for (const part of ["setup", "move", "feel", "watch"]) d[part].forEach((_, i) => out.add(SAY.line(key, part, i, vi)));
      if (d.rep) out.add(SAY.line(key, "rep", 0, vi));
    });
    if (ex.rest && !ex.time) out.add(SAY.restBetween(ex.rest));
    // a hold's rest between sets lasts at least its time to get back into position (a cool-down's rest is 10 s)
    if (ex.time) ex.videos.forEach((_, vi) => [ex.rest || 0, 10].forEach((r) => out.add(SAY.rest(Math.max(r, variant(key, vi).getIn)))));
  }
  for (let n = 1; n <= DOSE.sets.max; n++) for (let s = 1; s <= n; s++) out.add(SAY.setOf(s, n));
  for (let n = 2; n <= DOSE.sets.max; n++) out.add(SAY.sets(n));
  [SAY.side("First side"), SAY.side("Second side"), SAY.remember(), SAY.lastSet(), SAY.switchSides(), SAY.go(), SAY.tenLeft(),
   SAY.nextUp(), SAY.firstUp(), SAY.tenToGo(), SAY.done()].forEach((t) => out.add(t));
  return [...out];
}
