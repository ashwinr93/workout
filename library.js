/* The exercise library: every exercise a plan can use, with its demos and coaching text.
   Plans (plan.js) pick exercises from here by key and set the sets/reps/holds.

   Exercise fields
     name, sets?, reps + unit (rep-based) or time (seconds, a hold), perSide?, rest (seconds)
            sets/reps/time are the defaults when a plan doesn't give them; rest is used as given
     measure? "m" when reps is a distance in metres (carries)
     kit    what it needs, from KIT (so a day can add it up); kitOptional? kit it can take but doesn't need.
            The on-screen equipment text (kitText) and the Exercises filter's kind (gearOf) come from it.
            kitNote? where the kit's set-up matters ("set flat"): said with the kit in "Up next"
     moving       timed, but you keep moving (jacks, shoulder taps): the screen and the coach say "Keep going", not "Hold"
     getIn, swap  holds only (an exercise with `time`): seconds to get into position the first time,
            and to change sides (where it's perSide), pictured for a newcomer with the demo in front of them
     muscles { main: [...], help: [...] }, names from MUSCLES; for stretches, what's stretched
     type   movement pattern (TYPES); "stretch" for static stretches (a day of only stretches is a stretch day)
     level  "beginner" | "intermediate"
     easyOn, loads  joints (JOINTS) it is kind to / puts real demand on; checked against published
            biomechanics and physiotherapy guidance, not guessed
     easier?, harder?  keys of gentler / tougher exercises for the same job (kept symmetric)
   The AI prompt lists all of these, so a plan can be balanced and steer around sore joints.
     key    the Focus: the one thing that matters most (shown prominently, said last as "Remember, …")
     setup, move, rep?, feel, watch   the description, each line with its reason (see describe() below)
     stop   when to back off (joint safety)
     videos main demo first, then alternates:
            { id: YouTube id, label?, start?/end? (seconds, trims intros/outros),
              voice?: true if someone talks in it (otherwise the coach speaks even in Video mode),
              name?/key?/setup?/move?/rep?/feel?/watch?/stop?/muscles?/level?/easyOn?/loads?/kit?/getIn?/swap?: set when the demo is a different
                variant of the exercise
                (e.g. figure-4 vs pigeon); the screen and the coach then follow that demo }
     film?  true when it has our own films in films/<key>/ (lesson.mp4, loop.mp4, lesson.json, and getin.mp4 for a
            timed one): its first demo, before the videos, teaching the text above (docs/decisions.md, Our own lessons)
   A new demo carries no ads on YouTube, checked by tests/e2e/ad-scan.mjs (docs/decisions.md, Ad-free demos).
*/
// Y-T-W's lines shared by its two demos (the second adds an A); sources in docs/sources.md
const YTW = {
  setup: ["Keep your head in line with your spine, chin slightly tucked"],
  move: [["Keep your chest on the pad as you lift", "lifting it brings in your upper trapezius instead"],
    "Breathe out as you lift, no higher than level with your body, then lower slowly"],
  feel: ["Feel it in the muscles around your shoulder blades"],
  watch: [["Shrugging toward your ears", "start each lift by drawing your shoulder blades back and down"],
    ["Arching your lower back to lift higher", "stop where your back starts to arch"]],
};
// External rotation's lines shared by its side-lying and band demos; sources in docs/sources.md
const EXTROT = {
  towel: ["Tuck a folded towel between your elbow and your side", "it helps your arm turn, not lift away"],
  feel: ["Feel it in the back of your shoulder and upper back"],
  shrug: ["Shrugging your shoulder toward your ear", "keep it down and relaxed"],
};
// Cat-cow's description, shared by its two demos (the main one adds child's pose); sources in docs/sources.md
const CAT_COW = {
  setup: [
    "Start on all fours, hands under your shoulders and knees under your hips",
    "Gently tighten your stomach and start with your back flat, neither sagging nor arched",
    "If your knees are sore, kneel on a cushion",
  ],
  move: [
    "Breathe in as you let your belly drop and lift your chest and tailbone",
    "Breathe out as you round your back up and tuck your chin and tailbone",
    "Start with small movements and go further only as it feels good",
  ],
  rep: "Each dip and round together is one rep",
  feel: [
    ["Feel your back move freely, not stretch hard", "this eases your spine"],
    ["Your wrists should feel comfortable", "if they ache, spread your weight or use your fists"],
  ],
  watch: [
    ["Throwing your head back", "keep your neck long, in line with your back"],
    ["Squeezing your lower back into the dip", "make the dip smaller"],
  ],
};

const EX = {

  // ---------- Warm-up ----------
  catcow: {
    name: "Cat-Cow → Child's Pose", reps: "8", unit: "slow reps",
    kit: [], film: true,
    muscles: { main: ["lowerback", "upperback"], help: ["abs", "lats"] },
    type: "mobility", level: "beginner", easyOn: ["lowerback", "shoulders"], loads: ["wrists", "knees"],
    key: "Move slowly, with your breath",
    ...CAT_COW,
    move: [...CAT_COW.move, "After every third rep, sit your hips back toward your heels with your arms long, then come back up"],
    stop: "Stop if you feel sharp back pain. If sitting back hurts your knees, put a cushion behind them.",
    // the main demo does three cat-cows, then child's pose, and again; the alternate is cat-cow alone
    // (it goes on to bird dog after 48 s)
    videos: [
      { id: "Kegpy6v-NfA",
        sync: { reps: [0, 18.9], at: { move: [[0, 4.4, 9], [2, 6.6, 11], [0, 4.4, 9], [12.7]], rep: [[0, 4.4, 9]] } } },
      { id: "vuyUwtHl694", name: "Cat-Cow", label: "Cat-cow only", start: 14, end: 48, voice: true, ...CAT_COW,
        stop: "Stop if you feel sharp back pain.",
        sync: { reps: [14, 47.4], at: { move: [[15.6, 34], [25.3, 39.4], [15.6, 34]], rep: [[15.6, 34, 44.4]] } } }
    ]
  },
  armcircles: {
    name: "Arm Circles", reps: "10", unit: "each direction",
    kit: [], film: true,
    muscles: { main: ["delts", "reardelts"], help: ["traps", "upperback"] },
    type: "mobility", level: "beginner", easyOn: ["shoulders"], loads: [],
    key: "Start small, then let the circles grow",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand tall, feet about shoulder-width apart",
      "Raise your arms straight out to the sides at shoulder height, palms down",
    ],
    move: [
      "Circle your arms forward",
      ["Halfway through, turn your palms up", "palms up can feel easier on the shoulder"],
      "Then circle backward, palms up at first, and turn them down halfway",
    ],
    watch: [
      ["Shrugging your shoulders up toward your ears", "keep them down and relaxed"],
    ],
    stop: "If you feel a pinch at the top or front of the shoulder, make the circles smaller.",
    // the main demo turns the palms up halfway through each direction; the alternate keeps them down
    videos: [
      { id: "ndmSvkEdNQQ", end: 21.9, voice: true,
        sync: { setup: [0, 8.4], reps: [5, 21.4], at: { setup: [0, null], move: [[5.1, 6.4, 9, 10.5], [8.2], [15.8, 16.8]] } } },
      { id: "UVMEnIaY8aU", label: "Palms down", start: 8, end: 19.8, voice: true,
        key: "Palms down; keep the circles small",
        setup: [
          "Stand tall, feet about shoulder-width apart",
          "Raise your arms straight out to the sides at shoulder height, palms facing the floor",
        ],
        move: [
          "Make circles about the size of a football",
          "Halfway through, reverse direction",
        ],
        watch: [
          ["Shrugging your shoulders up toward your ears", "draw them back and down"],
        ],
        sync: { reps: [8, 18], at: { move: [[8.1, 10.9, 12.4, 15], [10.2, 14.2]] } } }
    ]
  },
  threadneedle: {
    name: "Thread the Needle", reps: "10", unit: "each side",
    kit: [], film: true,
    muscles: { main: ["upperback"], help: ["reardelts", "lats", "obliques"] },
    type: "mobility", level: "beginner", easyOn: ["shoulders", "lowerback"], loads: ["wrists", "knees"],
    key: "Twist from the upper back; keep your hips still",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Start on all fours, hands under your shoulders and knees under your hips",
    ],
    move: [
      "Breathe out as you reach one hand through under your other arm, as far as is comfortable",
      "Then bring that hand behind your head and turn your elbow up to the ceiling, looking up",
      "Move slowly, and keep your supporting hand and both knees where they are",
    ],
    rep: "Each reach under and turn up is one rep. Do all reps on one side, then switch",
    feel: [
      ["Feel it in the middle of your back", "that's where most of the turn happens"],
    ],
    watch: [
      ["Letting your hips drift forward toward a plank", "keep them over your knees"],
    ],
    stop: "If your lower back twists or your shoulder pinches, make the movement smaller.",
    videos: [
      { id: "YuAJ1i76Hek", start: 5, voice: true,
        sync: { reps: [5, 22.6], at: { move: [[7.3, 18.5], [5, 13.1], [5, 7.3, 10, 13.1, 16, 18]], rep: [[7.3, 18.5]] } } }
    ]
  },
  hip9090: {
    name: "90/90 Hip Swivels", reps: "8", unit: "each side",
    kit: [], film: true,
    muscles: { main: ["glutes", "adductors"], help: ["obliques"] },
    type: "mobility", level: "beginner", easyOn: ["lowerback"], loads: ["hips", "knees"],
    key: "Your knees move; your feet stay planted",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Sit on the floor with your feet wide and both knees bent to about 90°",
      "Let both knees fall to one side, the front leg turned out and the back leg turned in",
      "Sit tall, with your hands on the floor behind you if you need support",
    ],
    move: [
      "Lift the back knee first, then swing both knees over to the other side",
      "Start with a small swing and let it grow a little each time",
    ],
    rep: "Over to the other side and back again is one rep",
    feel: [
      ["Feel it around both hips", "one hip turns out while the other turns in"],
    ],
    watch: [
      ["Forcing your knees to the floor", "go only as far as is easy, to spare your hips and knees"],
      ["Leaning or slumping to one side", "keep your shoulders square over your hips"],
    ],
    stop: "If the inside or outside of your knee hurts, set your feet wider and don't go as far, and stop if it still hurts.",
    videos: [
      { id: "YxECcOkUCEY", end: 36.5, voice: true,
        sync: { setup: [0, 20], reps: [10.6, 36], at: { setup: [0, null, null], move: [[11, 25.1], [11, 13.5, 16.5, 19, 25.1, 28, 31]], rep: [[11, 22, 24.5]] } } }
    ]
  },
  revlungetwist: {
    name: "Reverse Lunge + Twist", reps: "6", unit: "each side",
    kit: [], film: true,
    muscles: { main: ["quads", "glutes"], help: ["obliques", "hams", "adductors"] },
    type: "lunge", level: "beginner", easyOn: ["knees"], loads: [],
    key: "Step back, and keep the front shin vertical",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand tall, feet together, hands or a light weight held close to your chest",
    ],
    move: [
      ["Step one foot back and bend both knees to about 90°", "it's gentler on the front knee than a forward lunge"],
      "At the bottom, slowly turn your chest toward the front leg, keeping your back tall",
      "Turn back to the middle, then push through your front foot to step back up",
    ],
    rep: "Each step back and twist is one rep, on one leg at a time or alternating",
    feel: [
      "Feel the front of the thigh and the glute of your front leg working",
    ],
    watch: [
      ["Your front knee caving inward", "push it out so your knee, shin and ankle line up"],
    ],
    stop: "If your front knee hurts, don't go as low.",
    videos: [
      { id: "LrIE5onzj68", start: 9, end: 44.4, voice: true,
        sync: { setup: [9, 18.9], reps: [33.9, 43.4], at: { setup: [9], move: [[34.1], [35.2], [36.2]], rep: [[34.1]] } } },
      { id: "UuBs5AqO3JY", label: "Alternate",
        sync: { reps: [0.3, 21.4], at: { move: [[0.7, 4.4, 7.8, 11.2, 14.5], [1.8, 5.3, 8.7, 12.1, 15.4], [3, 6.3, 9.7, 12.9, 16.2]], rep: [[0.7, 4.4, 7.8, 11.2, 14.5]] } } }
    ]
  },

  // ---------- Upper body ----------
  inclinepress: {
    name: "Neutral-Grip Incline Press", sets: 3, reps: "8–10", unit: "reps", rest: 90,
    muscles: { main: ["chest", "delts"], help: ["triceps"] },
    type: "push", level: "beginner", easyOn: ["shoulders"], loads: ["elbows"], easier: ["floorpress"],
    kit: ["dumbbells", "adjbench"], film: true, kitNote: "set to a low incline",
    key: "Bench at 30°–45°, palms facing each other",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Sit with a dumbbell upright on each knee, then lie back and kick them up to your chest",
      ["Turn your palms to face each other", "physio guidance suggests this grip for sore shoulders"],
      ["Feet flat, a little wider than your shoulders", "that gives you a stable base"],
      ["Squeeze your shoulder blades together and into the bench", "that steadies your shoulders"],
    ],
    move: [
      "Breathe in and lower the dumbbells to the sides of your chest",
      ["Elbows about 45° out from your body", "flared wide, they stress the shoulder"],
      "Breathe out and press up in a slight arc, to finish over your shoulders",
    ],
    feel: [
      ["Feel it in your upper chest", "on a steeper bench, your shoulders take over"],
    ],
    watch: [
      ["Bouncing at the bottom", "lower with control: bouncing risks injury"],
    ],
    stop: "If you feel a pinch at the front of the shoulder, don't lower as far, or use a lighter weight.",
    videos: [
      { id: "2SU_K4-knrc", start: 4, voice: true,
        sync: { setup: [12.9, 36.2], reps: [22.6, 32.9], at: { setup: [12.9, null, null, null], move: [[22.8, 26.2, 29.4], [23.4, 26.8], [24.5, 27.7]] } } },
      { id: "g4tj2lnUgpM", label: "Alternate", end: 9.8,
        sync: { reps: [0.1, 9.3], at: { move: [[1.3, 4.4], [1.9, 5], [0.1, 3.1]] } } }
    ]
  },
  sarow: {
    name: "Single-Arm Row", sets: 3, reps: "10–12", unit: "reps each side", rest: 60,
    muscles: { main: ["lats", "upperback"], help: ["biceps", "reardelts", "forearms"] },
    type: "pull", level: "beginner", easyOn: ["lowerback", "shoulders"], loads: [],
    kit: ["dumbbell", "bench"], kitNote: "set flat", film: true,
    key: "Pull toward your hip, not your chest",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Hand and knee of one side on the bench, the hand under your shoulder, the knee under your hip",
      "Stand your other foot flat on the floor",
      ["Brace your stomach before you lift", "it stiffens your trunk and steadies your spine"],
      ["Back flat, eyes on the floor a little ahead", "that spares your neck"],
    ],
    move: [
      "Start with the dumbbell hanging below your shoulder, arm long",
      ["Breathe out and pull your elbow up, arm close to your side", "that keeps the work in your back"],
      ["Lift until going higher would twist your body", "that's the top of the range"],
      "Breathe in and lower it slowly, with control, until your arm hangs long again",
    ],
    rep: "Do all your reps on one arm, then switch",
    feel: [
      ["Feel it across your upper back and down the side of your back", "those muscles do the pulling"],
    ],
    watch: [
      ["Twisting your chest open as you lift", "keep your shoulders square to the floor"],
      ["Swinging the weight up with your body", "go lighter and lift slowly"],
    ],
    stop: "If your lower back strains, brace your core harder or use a lighter weight.",
    videos: [
      { id: "ZRSGpBUVcNw",
        sync: { reps: [0, 8.1], at: { move: [[2, 4.6], [0, 2.4], [0.4, 3], [0.8, 3.5]], rep: [[0, 2.4, 5]] } } },
      { id: "DMo3HJoawrU", label: "Alternate",
        sync: { reps: [0.2, 11.4], at: { move: [[0.2, 3, 5.5, 8], [0.5, 3.4, 6], [1.2, 4, 6.6], [1.8, 4.6, 7.1]], rep: [[0.2, 3, 5.5, 8]] } } }
    ]
  },
  floorpress: {
    name: "Floor Press", sets: 3, reps: "10–12", unit: "reps", rest: 90,
    muscles: { main: ["chest", "triceps"], help: ["delts"] },
    type: "push", level: "beginner", easyOn: ["shoulders"], loads: [], harder: ["inclinepress"],
    kit: ["dumbbells"], film: true,
    key: "Palms in; the floor limits the range",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your back, knees bent and feet flat, a dumbbell beside each hip",
      "Lift the dumbbells to your chest, then press them up over your shoulders",
    ],
    move: [
      "Breathe in and lower the dumbbells until your upper arms rest on the floor",
      ["Elbows tucked in, not flared out to the sides", "flared wide, they stress the shoulder"],
      "Breathe out and press back up over your shoulders",
    ],
    rep: "After your last rep, rest your upper arms on the floor, then lower the dumbbells beside your hips",
    feel: [
      "Feel it in your chest, the fronts of your shoulders and the backs of your arms",
    ],
    watch: [
      ["Bouncing your arms off the floor", "touch down lightly, then press with control"],
      ["Your lower back arching off the floor", "keep it flat, or go lighter"],
    ],
    stop: "If your elbow or shoulder hurts at the bottom, use a lighter weight and slow the lowering down.",
    videos: [
      { id: "oqnNivBhveM", end: 10.3, voice: true,
        sync: { reps: [0.9, 9], at: { move: [[1.1, 5], [2.2, 6.1], [3.6, 7.2]], rep: [[1.1]] } } },
      { id: "IaY4EncHDHU", label: "Alternate", start: 4, end: 17.5, voice: true,
        sync: { setup: [4, 16.6], reps: [8.6, 16.6], at: { setup: [4, null], move: [[10.6, 13], [11.2, 13.5], [12, 14]], rep: [[10.6]] } } }
    ]
  },
  csrow: {
    name: "Chest-Supported Incline Row", sets: 3, reps: "12–15", unit: "reps", rest: 60,
    muscles: { main: ["upperback", "lats"], help: ["reardelts", "biceps"] },
    type: "pull", level: "beginner", easyOn: ["lowerback"], loads: [], harder: ["bbrow"],
    kit: ["dumbbells", "adjbench"], film: true, kitNote: "set to about 45°",
    key: "Keep your chest glued to the bench",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Lie chest-down, your head above the pad", "the bench holds you up, sparing your lower back"],
      "The balls of your feet on the floor behind you",
      "Let the dumbbells hang at arm's length, handles turned halfway in",
    ],
    move: [
      "Breathe out and drive your elbows back, about 45° out from your sides",
      "Row until your upper arms line up with your body, shoulder blades squeezed together",
      "Breathe in and lower slowly until your arms hang long again",
    ],
    feel: [
      "Feel it across your upper back and the backs of your shoulders",
    ],
    watch: [
      ["Lifting your chest off the pad to heave the weight", "that's momentum: go lighter"],
      ["Shrugging your shoulders up toward your ears", "keep your neck long and relaxed"],
    ],
    stop: "If your neck tenses up, tuck your chin and keep your shoulders down.",
    videos: [
      { id: "ym-Mp8tCF00", start: 20.5, end: 46.5, voice: true,
        sync: { setup: [20.5, 44.1], reps: [32.6, 44.1], at: { setup: [20.5, null, null], move: [[32.6, 39.9], [33, 40.2], [33.3, 40.4]] } } }
    ]
  },
  facepull: {
    name: "Face Pulls", sets: 3, reps: "15–20", unit: "reps", rest: 60,
    muscles: { main: ["reardelts", "upperback"], help: ["traps"] },
    type: "pull", level: "beginner", easyOn: ["shoulders"], loads: [],
    kit: ["dumbbells"], film: true,
    key: "Light weight; stop at eye level",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand with your feet hip-width apart, knees soft",
      "Hinge forward at your hips, back straight, a dumbbell hanging in each hand",
    ],
    move: [
      "Breathe out and pull the dumbbells up and out, elbows high and wide",
      "Breathe in and lower them slowly until your arms hang again",
    ],
    feel: [
      "Feel it in the backs of your shoulders and between your shoulder blades",
    ],
    watch: [
      ["Pulling the dumbbells back past your ears", "that moves the work to your back"],
      ["Shrugging your shoulders up toward your ears", "keep your neck long and relaxed"],
    ],
    stop: "If anything pinches, go lighter.",
    videos: [
      { id: "nzTY7j9ocR8", end: 9, voice: true,
        sync: { reps: [0, 8.1], at: { move: [[0.8, 3.1, 5.4], [1.8, 4, 6.3]] } } }
    ]
  },
  pullapart: {
    name: "Band Pull-Aparts", sets: 3, reps: "15–20", unit: "reps", rest: 60,
    muscles: { main: ["reardelts", "upperback"], help: ["traps"] },
    type: "pull", level: "beginner", easyOn: ["shoulders"], loads: [],
    kit: ["band"], film: true,
    key: "Light band; squeeze your shoulder blades",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand tall, palms down, holding the band with your hands shoulder-width apart",
      "Raise your arms straight out in front, level with your shoulders",
      ["Brace your stomach, but keep breathing", "holding your breath raises your blood pressure"],
    ],
    move: [
      "Breathe out and pull your hands apart, out to the sides, arms straight",
      "Stop when your arms line up with your shoulders",
      "Hold a second or two, then breathe in and let the band back slowly",
    ],
    feel: [
      "Feel it between your shoulder blades and in the backs of your shoulders",
    ],
    watch: [
      ["Shrugging your shoulders up toward your ears", "keep them down and back"],
    ],
    stop: "If anything pinches, go lighter.",
    videos: [
      { id: "stwYTTPXubo", start: 8, end: 44, voice: true,
        sync: { setup: [8, 16], reps: [14.9, 29.9], at: { setup: [8, null, null], move: [[15.1, 25.8], [15.9, 26.7], [20.4]] } } }
    ]
  },

  // ---------- Lower body and core ----------
  rdl: {
    name: "Romanian Deadlift", sets: 3, reps: "8–10", unit: "reps", rest: 90,
    muscles: { main: ["hams", "glutes"], help: ["lowerback", "forearms", "adductors"] },
    type: "hinge", level: "intermediate", easyOn: [], loads: ["lowerback"], easier: ["slbridge", "sumodl"], harder: ["deadlift"],
    kit: ["dumbbells"], film: true,
    key: "Hinge at the hips with soft knees",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Feet hip-width apart, a dumbbell in each hand against the front of your thighs",
      ["Brace your stomach and draw your shoulders back and down", "that keeps your back straight against the pull"],
    ],
    move: [
      "Push your hips back as if to tap a wall behind you, your back long",
      ["Slide the weights down your legs, close to them", "further away, they load your lower back more"],
      "Lower until your hamstrings stop you, around mid-shin",
      ["Let your eyes follow the floor as you go down", "that keeps your head in line with your spine"],
      "Breathe out as you squeeze your glutes and drive your hips forward to stand tall",
    ],
    feel: [
      ["A stretch down the back of your thighs as you lower", "your hamstrings work hard at full stretch"],
      "Your glutes squeezing as you stand",
    ],
    watch: [
      ["Rounding your back to reach lower", "a flat back matters more than depth"],
      ["Bending your knees into a squat", "keep your shins upright and push your hips back"],
    ],
    stop: "If your lower back rounds or hurts, stop higher up the shin.",
    videos: [
      { id: "xAL7lHwj30E",
        sync: { reps: [0.6, 15.2], at: { move: [[1.6, 5.3, 9], [1.9, 5.6, 9.3], [2.2, 5.9, 9.6], [1.6, 5.3, 9], [3.2, 6.9, 10.5]] } } }
    ]
  },
  boxsquat: {
    name: "Box Squat to Bench", sets: 3, reps: "10–12", unit: "reps", rest: 90,
    muscles: { main: ["quads", "glutes"], help: ["adductors", "hams", "lowerback"] },
    type: "squat", level: "beginner", easyOn: [], loads: ["knees"], harder: ["bwsquat"],
    kit: ["chair"], kitOptional: ["dumbbells"], film: true,
    key: "Touch the bench lightly, then stand",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand close enough to a bench or chair to sit without looking back",
      ["Use a seat that leaves your thighs about level when you sit", "higher is easier, lower is harder"],
      "Feet about shoulder-width apart, toes turned slightly out",
      "Arms by your sides, with a dumbbell in each hand if you use them",
    ],
    move: [
      ["Breathe in, push your hips back and bend your knees", "it shifts load from your knees to your hips"],
      ["Lean your chest forward a little, back straight", "it balances you as your hips go back"],
      "Breathe out and push through your heels to stand, hips and shoulders together",
    ],
    feel: ["Feel it in the front of your thighs and your buttocks"],
    watch: [
      ["Knees caving in", "keep them in line with your toes"],
      ["Your chest dropping toward your knees", "keep your chest up and your back straight"],
    ],
    stop: "If your knees hurt, use a higher surface to sit to.",
    videos: [
      { id: "DqWrOnzZ5No", voice: true,
        sync: { reps: [4.6, 18.4], at: { move: [[4.7, 8.5, 12.2], [5.2, 9, 12.8], [6.9, 10, 13.7]] } } }
    ]
  },
  slbridge: {
    name: "Single-Leg Glute Bridge", sets: 3, reps: "12", unit: "reps each side", rest: 60,
    muscles: { main: ["glutes"], help: ["hams"] },
    type: "hinge", level: "beginner", easyOn: ["lowerback", "knees"], loads: [], harder: ["rdl"], easier: ["glutebridge", "dbglutebridge"],
    kit: [], film: true,
    key: "Squeeze your glute at the top",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your back, knees bent, arms flat on the floor at your sides",
      "Draw one knee up toward your chest and keep it there",
      ["Bring the other foot close to your hips", "that keeps the work in your glute, not your hamstring"],
      ["Brace your stomach", "that stops your lower back arching as you lift"],
    ],
    move: [
      "Breathe out and press through your foot to lift your hips",
      "Lift until your shoulders, hips and knee are in a straight line",
      "Breathe in and lower slowly to the floor",
    ],
    rep: "Do all your reps on one side, then switch",
    feel: [
      ["Feel it in the glute of the leg on the floor", "it's the main muscle working"],
    ],
    watch: [
      ["Arching your lower back to push higher", "stop at the straight line and let your glute lift you"],
      ["Your hips dropping or twisting to one side", "keep them level and square"],
    ],
    stop: "If your hamstring cramps, move your foot closer to your hips.",
    videos: [
      { id: "vdmlNaXSjd4", start: 5,
        sync: { setup: [5, 23.6], reps: [8.2, 23.6], at: { setup: [5, null, null, null], move: [[8.3, 12.5, 16.3, 20.2], [9, 13.1, 16.9], [10.8, 14.6, 18.4]], rep: [[8.3, 12.5, 16.3, 20.2]] } } },
      { id: "AVAXhy6pl7o", label: "Leg straight", start: 7, voice: true,
        setup: [
          "Lie on your back, knees bent, arms flat on the floor at your sides",
          ["Bring one foot close to your hips", "that keeps the work in your glute, not your hamstring"],
          "Lift the other leg off the floor and straighten it",
          ["Press your arms into the floor if you need to", "it takes some weight off the leg"],
        ],
        move: [
          "Breathe out and press through your foot to lift your hips, the raised leg straight",
          "Lift until your shoulders, hips and knees are in a straight line",
          "Breathe in and lower slowly to the floor",
        ],
        feel: [
          ["Feel it in the glute of the leg on the floor", "it's the main muscle working"],
        ],
        watch: [
          ["Arching your lower back to push higher", "stop at the straight line and let your glute lift you"],
          ["Your hips sagging to one side", "keep them level and square"],
        ],
        sync: { setup: [11.4, 25.8], reps: [11.6, 22.4], at: { setup: [11.4, null, 12.2, null], move: [[13.9], [14.5], [18.9]] } } }
    ]
  },
  calfraise: {
    name: "Standing Calf Raises", sets: 3, reps: "15", unit: "reps", rest: 45,
    muscles: { main: ["calves"], help: [] },
    type: "calves", level: "beginner", easyOn: ["knees"], loads: ["ankles"],
    kit: ["step"], film: true, kitOptional: ["dumbbell"],
    key: "Go slowly and hold the top for 2 seconds",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Balls of your feet on the edge of a step, heels off, feet hip-width apart",
      "One hand on a wall or rail; a dumbbell in the other makes it harder",
      ["Keep your knees straight", "the big calf muscle crosses the knee and works best with it straight"],
    ],
    move: [
      "Breathe out and rise as high as you can",
      ["Breathe in and lower your heels below the step", "a full stretch may help the calf grow"],
    ],
    feel: [
      "Feel your calves squeeze at the top and stretch at the bottom",
    ],
    watch: [
      ["Bouncing at the bottom", "pause so your muscle lifts you, not your tendon"],
    ],
    stop: "If your Achilles hurts with your heels below the step, switch to the floor demo.",
    // the main demo is on a step, as the text says; the floor demo (Ironmaster) is the gentler version
    videos: [
      { id: "ADIDoYt_ko4", end: 9.8,
        sync: { reps: [0, 9.3], at: { move: [[1.1, 2.8, 4.5, 6.2], [1.8, 3.5]] } } },
      { id: "SRUtMJ0tE2A", name: "Calf Raises on the Floor", label: "On the floor", start: 2, end: 23, voice: true,
        kit: [], kitOptional: ["dumbbells"],
        key: "Rise all the way up, then lower slowly",
        setup: [
          "Stand tall on the floor, feet hip-width apart and toes forward",
          "Hold a dumbbell in each hand at your sides if you want it harder",
        ],
        move: [
          "Breathe out and rise as high as you can onto the balls of your feet",
          "Breathe in and lower slowly until your heels touch the floor",
        ],
        feel: [
          "Feel your calves squeeze at the top",
        ],
        watch: [
          ["Bouncing from rep to rep", "pause at the bottom so your muscle does the lifting"],
        ],
        stop: "If your Achilles hurts, rise only part of the way, and stop if it still hurts.",
        sync: { reps: [3, 22.5], at: { move: [[3.4, 5.3, 7.3, 9.3, 11.3, 13, 15, 17], [4.4, 6.3, 8.1, 9.9, 12, 13.7, 15.9, 17.9]] } } }
    ]
  },
  planktaps: {
    name: "Plank with Shoulder Taps", sets: 3, time: 45, moving: true, rest: 60, getIn: 10,
    muscles: { main: ["abs", "obliques"], help: ["delts", "glutes"] },
    type: "core", level: "intermediate", easyOn: ["lowerback"], loads: ["wrists", "shoulders"], easier: ["deadbug"],
    kit: [], film: true,
    key: "Keep your hips square; no rocking",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["High plank, hands under your shoulders, arms straight", "your shoulders bear weight best there"],
      ["Set your feet a little wider than your hips", "a wider base makes it easier to stay steady"],
      "Brace your stomach and squeeze your glutes, your body straight from head to heels",
    ],
    move: [
      "Shift your weight onto one hand and tap that shoulder with the other",
      ["Tap slowly, side to side", "the work is staying steady, not going fast"],
      "Keep breathing steadily the whole time",
    ],
    feel: [
      ["Feel your core and shoulders working", "with a hand up, your trunk has to resist a twist"],
    ],
    watch: [
      ["Hips sagging toward the floor", "squeeze your glutes and pull your ribs down"],
      ["Hips piking up to make it easier", "lower them back into one straight line"],
    ],
    stop: "If your wrists or lower back hurt, drop to your knees, and stop if it still hurts.",
    videos: [
      { id: "0PrTUpElJ44", start: 4, end: 12.4 }
    ]
  },

  // ---------- Mobility ----------
  couch: {
    name: "Couch Stretch", sets: 2, time: 120, perSide: true, rest: 20, getIn: 30, swap: 20,
    muscles: { main: ["quads", "hipflexors"], help: [] },
    type: "stretch", level: "beginner", easyOn: [], loads: ["knees"],
    kit: ["couch", "cushion"], film: true,
    key: "Squeeze the glute of your back leg",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Hold a chair or a wall as you get in", "it helps you balance"],
      "Rest the top of one foot on the couch or wall behind you",
      ["Lower that knee onto a cushion", "padding spares your kneecap"],
      "Step the other foot forward so its knee is over the ankle",
      "Rest your hands on your front thigh, a chair or the floor",
    ],
    move: [
      ["Tuck your tailbone slightly under", "it keeps the stretch in your hip, not your lower back"],
      "Rise only as far as you can keep it tucked",
      "Breathe slowly, and let the stretch ease a little on each breath out",
    ],
    feel: ["Feel it at the front of the hip and thigh of your back leg"],
    watch: [
      ["Arching your lower back to sit upright", "stay lower, with your hands on your thigh or a chair"],
    ],
    stop: "If your kneecap hurts, add more padding, and stop if it still hurts.",
    videos: [
      { id: "fHKndvWwenc", start: 16, end: 51, voice: true,
        sync: { setup: [16, 46.5], reps: [23.6, 46.5], go: 23, at: { setup: [16, null, null, null, null] } } },
      { id: "Fg-lwNBzVV8", label: "Alternate", start: 12.6, end: 42.5, voice: true }
    ]
  },
  doorway: {
    name: "Doorway Chest Stretch", sets: 2, time: 120, rest: 20, getIn: 20,
    muscles: { main: ["chest"], help: ["delts", "biceps"] },
    type: "stretch", level: "beginner", easyOn: ["shoulders"], loads: [],
    kit: ["doorway"], film: true,
    key: "Gentle stretch; there should be no shoulder pain",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand in a doorway, elbows at shoulder height and forearms on the frame",
      ["Put one foot in front of the other", "it moves your chest forward while your arms stay put"],
    ],
    move: [
      "Lean gently forward until you feel a stretch across your chest",
      "Stay upright, looking straight ahead",
    ],
    feel: ["Feel it across your chest, and perhaps the front of your shoulder"],
    watch: [
      ["Your shoulders rolling forward", "keep your shoulder blades back to stretch your chest"],
    ],
    stop: "If your arm or hand tingles or goes numb, ease off, and stop if it doesn't settle.",
    videos: [
      { id: "CEQMx4zFwYs", start: 12.8, end: 30, voice: true,
        sync: { setup: [12.9, 29.5], reps: [18.4, 29.5], go: 19.5, at: { setup: [15.2, null] } } }
    ]
  },
  tibraise: {
    name: "Tibialis Raises", sets: 2, reps: "20", unit: "reps", rest: 30,
    muscles: { main: ["shins"], help: [] },
    type: "calves", level: "beginner", easyOn: [], loads: [],
    kit: ["wall"], film: true,
    key: "Lift your toes high and lower them slowly",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lean your bottom against a wall, feet a step or so in front of it",
      "Hinge forward a little and rest your hands just above your knees",
      "Keep your legs straight or nearly straight",
      ["Step your feet nearer the wall to make it easier", "further out, they move through a bigger range"],
    ],
    move: [
      "Keep your heels on the floor and pull your toes up toward your shins",
      "Only your ankles move; your knees and hips stay still",
      "Pause at the top, then bring your feet back down to the floor",
    ],
    feel: ["Feel it in the front of your shins and the tops of your feet"],
    watch: [
      ["Rocking your hips to swing your toes up", "lift them under control, all the way up"],
      ["Heels lifting off the floor", "keep them planted"],
    ],
    stop: "If your shins cramp, shorten the set and shake it out.",
    videos: [
      { id: "OPEuhclsTUQ", voice: true,
        sync: { setup: [2.5, 21.4], reps: [17.2, 30.9], at: { setup: [2.5, null, null, null], move: [[17.6, 22.6, 25.2], [17.6, 22.6, 25.2], [18.8, 23.4, 26]] } } },
      { id: "nQKgHwi8W9E", label: "Alternate", end: 21,
        sync: { reps: [9.1, 19.2], at: { move: [[9.3, 11.3, 13.2, 15.4], [9.3, 11.3, 13.2, 15.4], [9.9, 12, 14.1]] } } }
    ]
  },

  // ---------- Upper body: shoulders and arms ----------
  seatedohp: {
    name: "Seated Neutral Overhead Press", sets: 3, reps: "10–12", unit: "reps", rest: 90,
    muscles: { main: ["delts"], help: ["triceps", "traps"] },
    type: "pushup", level: "intermediate", easyOn: ["lowerback"], loads: ["shoulders"], harder: ["ohp"],
    kit: ["dumbbells", "adjbench"], film: true, kitNote: "set upright",
    key: "Elbows forward, not out to the sides",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Sit with a dumbbell on each knee, then kick them up to your shoulders",
      ["Back against the bench, feet flat on the floor", "your feet steady your body"],
      ["Palms facing each other, elbows a little forward", "that's more comfortable for the shoulder"],
    ],
    move: [
      "Breathe out and press up until your arms are almost straight",
      ["Breathe in and lower with control to shoulder level", "overhead, the shoulder is less stable"],
    ],
    feel: [
      "Feel it in your shoulders, with the backs of your arms helping",
    ],
    watch: [
      ["Your lower back arching as you press", "brace your stomach, or go lighter"],
      ["Shrugging your shoulders up", "keep your neck long and relaxed"],
    ],
    stop: "If your shoulder pinches, shorten the range.",
    videos: [
      { id: "7oH0algsdww", start: 5, voice: true,
        sync: { setup: [5, 18.6], reps: [10.2, 18.6], at: { setup: [5, null, null], move: [[10.8, 14.7], [12.6]] } } }
    ]
  },
  pullover: {
    name: "Pullovers", sets: 3, reps: "12", unit: "reps", rest: 60,
    muscles: { main: ["lats", "chest"], help: ["triceps", "abs"] },
    type: "pullup", level: "intermediate", easyOn: ["lowerback"], loads: ["shoulders"],
    kit: ["dumbbell"], film: true,
    key: "Soft elbows; comfortable range only",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your back, knees bent and feet flat",
      "Hold one dumbbell over your chest, both hands cupping one end",
      ["Draw your ribs down, lower back flat on the floor", "that keeps the movement in your shoulders"],
    ],
    move: [
      "Breathe in and lower the weight behind your head",
      ["Keep the bend in your elbows the same", "bending them more turns it into a triceps exercise"],
      "Lower until the weight lightly touches the floor, or stop sooner if your lower back starts to lift",
      "Breathe out and pull it back until it's over your chest",
    ],
    feel: [
      "Feel it in your chest and down the sides of your back",
    ],
    watch: [
      ["Your lower back arching as the weight goes back", "stop lowering at that point"],
    ],
    stop: "If your shoulder feels uncomfortable, stop earlier.",
    videos: [
      { id: "qALakTR1nRI", name: "Floor Pullovers", label: "Floor", start: 1, end: 18.3,
        sync: { reps: [2.5, 12.7], at: { move: [[3.2], [4.2, 7], [5.5], [8.3]] } } },
      { id: "FK4rHfWKEac", name: "Bench Pullovers", kit: ["dumbbell", "bench"], label: "Bench", start: 15, end: 46, voice: true,
        sync: { setup: [15, 29.2], reps: [28.4, 45.3], at: { setup: [15, null, 21, null, null], move: [[29.4], [30.4, 35.3, 39.5], [36.6, 41.7]] } },
        setup: [
          "Sit on the floor, your upper back against the side of a flat bench",
          "Hold one dumbbell at your chest, both hands cupping the top end",
          "Lift your hips so your upper back rests across the bench, head off the edge",
          ["Squeeze your glutes and brace your stomach", "that keeps your lower back from arching"],
          "Raise the weight over your chest",
        ],
        move: [
          "Breathe in and take three or four seconds to lower the weight behind your head",
          ["Keep the bend in your elbows the same", "bending them more turns it into a triceps exercise"],
          "Pause, then breathe out and pull it back until it's over your chest",
        ],
        feel: [
          "Feel it in your chest and down the sides of your back",
        ],
        watch: [
          ["Your lower back arching as the weight goes back", "stop lowering at that point"],
        ],
        stop: "The demo goes deeper than you need to. If your shoulder feels uncomfortable, stop earlier." }
    ]
  },
  hammercurl: {
    name: "Incline Hammer Curls", sets: 3, reps: "12", unit: "reps", rest: 60,
    muscles: { main: ["biceps", "forearms"], help: [] },
    type: "arms", level: "beginner", easyOn: ["elbows", "wrists"], loads: [],
    kit: ["dumbbells", "adjbench"], film: true, kitNote: "set to about 60°",
    key: "Palms facing in; keep your upper arms still",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Sit back on the bench, feet flat on the floor",
      ["Press your upper back and shoulders into the bench", "that stops you swinging the weight"],
      ["Let your arms hang straight, a little behind you", "that stretches your biceps' long head"],
    ],
    move: [
      "Breathe out and curl one dumbbell up toward your shoulder, thumb up",
      "Breathe in and lower it slowly until your arm is straight, without locking the elbow",
      "Then curl the other arm",
    ],
    rep: "One rep is one curl with each arm",
    feel: [
      "Feel it in the front of your upper arm and along the top of your forearm",
    ],
    watch: [
      ["Shoulders lifting off the bench to swing the weight", "go lighter, back against the bench"],
    ],
    stop: "If the front of your shoulder strains at the bottom, raise the bench.",
    videos: [
      { id: "H56GDPznsT4", start: 12.4, end: 25.8,
        sync: { reps: [12.6, 23.1], at: { move: [[12.8, 15.3, 17.8], [13.9, 16.5, 19.2], [15.3, 20.6]], rep: [[12.8, 17.8]] } } },
      { id: "cbRSu8Ws_hs", label: "Alternate", start: 8, end: 46, voice: true,
        sync: { setup: [8, 17.4], reps: [17, 43.6], at: { setup: [8, null, null], move: [[17.1, 28.5, 38.9], [19.7, 25.8, 30.8, 35.7], [24.5, 33.8]], rep: [[17.1, 28.5, 38.9]] } } }
    ]
  },
  triceps: {
    name: "Overhead / Floor Triceps Extension", sets: 3, reps: "12–15", unit: "reps", rest: 60,
    muscles: { main: ["triceps"], help: [] },
    type: "arms", level: "beginner", easyOn: [], loads: ["elbows"],
    kit: ["dumbbells"], film: true,
    key: "Keep your elbows tucked in",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your back, knees bent and feet flat, a dumbbell in each hand",
      "Press the dumbbells up over your chest, palms facing each other",
      "Then tip your arms back a little, so the weights are over your eyes",
    ],
    move: [
      "Breathe in and bend only your elbows, lowering the weights beside your head",
      "Lower until your elbows are bent a little past a right angle",
      "Breathe out and straighten your arms to press back up",
    ],
    feel: [
      "Feel it along the back of your upper arms",
    ],
    watch: [
      ["Your upper arms drifting back as you lower", "stop lowering at that point"],
      ["Letting the weights drop fast", "control them: most injuries come from moving too fast"],
    ],
    stop: "If your shoulder pinches, stop right away.",
    videos: [
      { id: "Py4I0J6i2kY", name: "Floor Triceps Extensions", label: "Floor", voice: true,
        sync: { setup: [0, 12.9], reps: [2.6, 31.8], at: { setup: [0, null, 0.8], move: [[2.7, 6.3, 9.5, 12.6, 15.6, 18.6, 21.3, 23.8, 26.5], [4.2, 7.3, 10.5, 13.6, 16.5, 19.5, 22.1, 24.7, 27.4], [5, 8.2, 11.1, 14.1, 17.1, 19.8, 22.6, 25.1, 27.8]] } } },
      { id: "JJcN8VHAsl0", name: "Overhead Triceps Extensions", kit: ["dumbbell", "chair"], label: "Overhead", start: 7, end: 27.1, level: "intermediate",
        loads: ["elbows", "shoulders"],
        setup: [
          "Sit tall on the end of a bench, feet flat on the floor",
          "Hold one dumbbell overhead with both hands",
          ["Draw your ribs down and brace your stomach", "that stops your back arching as you lower"],
        ],
        move: [
          "Breathe in and bend your elbows to lower the weight behind your head",
          "Breathe out and straighten your arms to press it back up",
        ],
        feel: [
          ["Feel the backs of your arms stretch at the bottom", "trained stretched, the triceps grew more in a trial"],
        ],
        watch: [
          ["Your upper arms dropping back as you lower", "stop lowering at that point"],
          ["Your lower back arching", "go lighter so your ribs stay down"],
        ],
        stop: "If your shoulder pinches, stop right away and switch to the floor version.",
        sync: { setup: [7.2, 20.5], reps: [12, 26.6], at: { setup: [7.2, null, null], move: [[12.1, 14.9, 17.8, 20.8], [13.7, 16.3, 18.9, 21.7]] } } }
    ]
  },
  ytw: {
    name: "Y-T-W Raises", sets: 2, reps: "10", unit: "reps of each letter", rest: 60,
    muscles: { main: ["reardelts", "upperback"], help: ["traps"] },
    type: "pull", level: "beginner", easyOn: ["shoulders"], loads: [],
    kit: ["adjbench"], film: true, kitOptional: ["dumbbells"],
    key: "Use light dumbbells",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Set an incline bench to about 30 to 45 degrees",
      "Lie chest-down on it, up on the balls of your feet, arms hanging straight down",
      ...YTW.setup,
    ],
    move: [
      ["First, raise your arms forward and out in a Y, thumbs up", "the Y works your lower trapezius most"],
      ["Next, raise them straight out to the sides in a T, thumbs up", "thumbs up leaves your shoulder more room"],
      "Finally, bend your elbows and draw them back and down into a W",
      ...YTW.move,
    ],
    rep: "Do all your reps of the Y, then the T, then the W",
    feel: YTW.feel,
    watch: YTW.watch,
    stop: "If anything hurts, use lighter dumbbells or none at all.",
    videos: [
      { id: "OFQduBFpDrY", label: "Incline bench",
        sync: { reps: [0.8, 43.4], at: { move: [[1.2, 3.7, 6.4], [15, 17.3, 19.8, 22.4], [28.3, 32.3, 35.9, 39.4], [1.2, 3.7, 6.4, 9.2, 12, 15, 17.3, 19.8, 22.4, 25.2, 28.3, 32.3, 35.9], [1.2, 3.7, 6.4, 9.2, 12, 15, 17.3, 19.8, 22.4, 25.2, 28.3, 32.3, 35.9]], rep: [[1.2, 3.7, 6.4, 9.2]] } } },
      { id: "WAnSCSJbQYw", label: "Incline, with A",
        sync: { reps: [0, 18.4], at: { move: [[0.1, 9.5], [2.5, 11.8], [4.6, 14.1], [6.9, 16.1], [0.1, 2.5, 4.6, 6.9, 9.5, 11.8], [0.1, 2.5, 4.6, 6.9, 9.5, 11.8, 13.8]], rep: [[0.1, 9.5]] } },
        setup: ["Kneel behind an incline bench and lie your chest on the pad, arms hanging down", ...YTW.setup],
        move: [
          ["First, raise your arms forward and out in a Y, thumbs up", "the Y works your lower trapezius most"],
          ["Next, raise them straight out to the sides in a T, thumbs up", "thumbs up leaves your shoulder more room"],
          "Next, sweep your arms back beside your hips in an A",
          "Finally, bend your elbows and draw them back and down into a W",
          ...YTW.move,
        ],
        rep: "One rep is a Y, a T, an A and a W, one after another",
        feel: YTW.feel, watch: YTW.watch }
    ]
  },
  extrot: {
    name: "Side-Lying External Rotation", sets: 2, reps: "12–15", unit: "reps each side", rest: 60,
    muscles: { main: ["reardelts"], help: ["upperback"] },
    type: "pull", level: "beginner", easyOn: ["shoulders"], loads: [],
    kit: ["dumbbell", "towel", "cushion"], film: true,
    key: "Keep your elbow pressed to the towel at your side",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your side, working arm on top, head on a cushion, knees bent",
      EXTROT.towel,
      "Bend your elbow to a right angle, the dumbbell in front of your stomach",
    ],
    move: [
      "Breathe out and slowly turn your forearm up, keeping your wrist straight",
      "Stop where it still feels comfortable and secure",
      "Breathe in and lower it slowly back down",
    ],
    feel: EXTROT.feel,
    watch: [EXTROT.shrug, ["Rolling back to lift higher", "keep your chest still"]],
    stop: "If your shoulder feels loose or it hurts, make the turn smaller.",
    videos: [
      { id: "UZfJa_jpKxY", label: "Side-lying", start: 3, end: 31.8, voice: true,
        sync: { setup: [3, 24], reps: [4.2, 31.3], at: { setup: [3.2, null, null], move: [[6.8, 15.2, 24.3], [8.6, 17.5, 26.6], [10.8, 19.7, 28.3]] } } },
      { id: "y8WKcz0vqzg", name: "Band External Rotation", label: "Band, standing", start: 5, end: 43.5, voice: true,
        kit: ["band", "door", "towel"], muscles: { main: ["reardelts"], help: [] },
        setup: [
          ["Check the band for nicks or tears", "a damaged band can snap"],
          "Fix it at elbow height, round a sturdy post or with a door anchor",
          ["Make sure the door is closed and opens away from you", "so the band can't pull it open"],
          "Stand side-on to it, holding the band in the hand farther away",
          EXTROT.towel,
          "Bend your elbow to a right angle",
          "Step away until the band is slightly tight, your hand in front of you",
        ],
        move: [
          "Breathe out and turn your forearm out, away from your body, wrist straight",
          "Stop where it still feels comfortable and secure",
          ["Breathe in and let it back slowly", "so the band can't snap back"],
        ],
        feel: EXTROT.feel, watch: [EXTROT.shrug, ["Twisting your body to turn further", "keep your chest still"]],
        sync: { setup: [5, 21.6], reps: [20.5, 39.8], at: { setup: [5, null, null, null, null, null, null], move: [[21.4, 27.1, 34.2], [22.7, 28.5, 35.5], [24.3, 30, 37.3]] } } }
    ]
  },

  // ---------- Lower body: single-leg and carries ----------
  dbrevlunge: {
    name: "Reverse Lunges", sets: 3, reps: "10", unit: "reps each side", rest: 90,
    muscles: { main: ["quads", "glutes"], help: ["adductors", "hams", "calves"] },
    type: "lunge", level: "intermediate", easyOn: [], loads: ["knees"], easier: ["stepup", "splitsquat"],
    kit: [], film: true, kitOptional: ["dumbbells"],
    key: "Always step backward, never forward",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand tall with your feet about hip-width apart",
      "Hold the dumbbells at your sides, arms long, palms facing in",
    ],
    move: [
      ["Step one foot back and land on the ball of that foot", "it's gentler on the front knee than a forward lunge"],
      "Bend both knees until your back knee is just above the floor",
      "Breathe out and push through your front foot to step back up",
    ],
    rep: "Alternate legs, counting the reps on each side",
    feel: [
      "Feel it in the front of your thigh and the glute of your front leg",
    ],
    watch: [
      ["Your front knee caving inward", "push it out so your knee, shin and ankle line up"],
      ["Leaning your chest forward", "stay upright: leaning puts more strain on your lower back"],
    ],
    stop: "If your front knee hurts, don't go as low, or use lighter weights.",
    videos: [
      { id: "RZKXLMxPF_I", start: 15, end: 44.8, voice: true,
        sync: { setup: [17, 35.8], reps: [24.4, 44.2], at: { setup: [17, null], move: [[24.7, 37.6], [27.8, 38.7], [34, 41.8]], rep: [[37.6]] } } }
    ]
  },
  sumodl: {
    name: "Sumo / Goblet Deadlift", sets: 3, reps: "10–12", unit: "reps", rest: 90,
    muscles: { main: ["glutes", "adductors", "hams"], help: ["quads", "lowerback", "forearms", "traps"] },
    type: "hinge", level: "intermediate", easyOn: [], loads: ["lowerback"], harder: ["rdl"],
    kit: ["dumbbell"], film: true,
    key: "Wide stance; knees follow your toes",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Feet wide, toes turned slightly out", "a wide stance keeps you more upright, easing your lower back"],
      "Squat down, hips back and back flat, and take the handle in both hands",
      ["Brace your stomach, shoulders down and back", "it helps steady your lower back"],
      "Stand up with it, arms long",
    ],
    move: [
      "Breathe in, push your hips back and bend your knees to lower the weight",
      ["Keep it close, straight down between your legs", "further away, it loads your lower back more"],
      "Lower until it nearly touches the floor, as far as your back stays flat",
      "Breathe out, push through your heels and drive your hips forward to stand tall",
    ],
    feel: [
      ["Feel it in your glutes and thighs, not your back", "your hips and legs do the lifting"],
      ["You may feel your inner thighs too", "the wide stance works them"],
    ],
    watch: [
      ["Your hips rising before your chest", "lift your chest and hips together"],
      ["Leaning back at the top", "stand tall with your ribs over your hips"],
    ],
    stop: "If your lower back rounds, shorten the range by starting the dumbbell on a block.",
    videos: [
      { id: "xK4ED_yQcoU", name: "Sumo Deadlift", label: "Sumo", voice: true,
        sync: { setup: [2.6, 14.4], reps: [14.8, 30.8], at: { setup: [null, 4.5, null, null], move: [[14.8, 26], [15.3, 26.3], [16.3, 26.5, 28.6], [19.5, 27.4, 29.7]] } } },
      { id: "TC2jOPCNYhU", name: "Goblet Deadlift", label: "Goblet", end: 32.2, level: "beginner",
        muscles: { main: ["glutes", "hams"], help: ["quads", "lowerback", "forearms"] },
        key: "Chest up, back flat; knees follow your toes",
        setup: [
          "Feet a little wider than your hips, one dumbbell on the floor between them",
          "Push your hips back, bend your knees and grip the top end with both hands",
          ["Brace your stomach, shoulders down and back", "it helps steady your lower back"],
          "Stand up with it, arms long",
        ],
        move: [
          "Breathe in and push your hips back, knees slightly bent, to lower the weight",
          ["Keep it close, straight down between your legs", "further away, it loads your lower back more"],
          "Lower until it nearly touches the floor, as far as your back stays flat",
          "Breathe out and drive your hips forward to stand tall",
        ],
        feel: [
          ["Feel it in your glutes and the back of your thighs, not your back", "your hips do the lifting"],
        ],
        watch: [
          ["Bending your knees into a squat", "push your hips back instead"],
          ["Lifting with your arms", "keep them long and let your hips do it"],
        ],
        sync: { reps: [0, 31.6], at: { move: [[0, 3.7, 7.3, 10.8, 16, 19.3, 22.4, 25.6], [0.3, 4, 7.7, 11.2, 16.4, 19.7, 22.8, 26], [0.6, 4.3, 8, 11.5, 16.6, 20, 23.1, 26.3], [1.8, 5.5, 9.1, 12.6, 18, 21.1, 24.3, 27.3]] } } }
    ]
  },
  stepup: {
    name: "Step-Ups", sets: 3, reps: "10", unit: "reps each side", rest: 60,
    muscles: { main: ["quads", "glutes"], help: ["hams", "calves", "adductors"] },
    type: "lunge", level: "beginner", easyOn: [], loads: ["knees"], harder: ["dbrevlunge", "splitsquat"],
    kit: ["box"], film: true, kitOptional: ["dumbbells"],
    key: "Use a step low enough that your knee is at 90° or less",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Face a stable step that won't slide",
      "Hold the dumbbells at your sides, palms in, shoulders down and back",
    ],
    move: [
      "Place your whole foot on the step",
      "Breathe out and push through that foot to stand up on the step",
      "Bring your back foot up beside it and stand tall",
      "Step down slowly and with control, back foot first",
    ],
    rep: "Do all your reps leading with one leg, then switch",
    feel: [
      ["Feel it in the glute and front of the thigh of the leg on the step", "step-ups work the glutes hard"],
    ],
    watch: [
      ["Pushing off with your back foot", "let the leg on the step lift you"],
      ["Your knee caving inward", "keep it over your second toe"],
    ],
    stop: "If your knee hurts, use a lower step.",
    videos: [
      { id: "T7PT5nVHE6s", start: 13, end: 50.2, voice: true,
        sync: { setup: [13.3, 28.6], reps: [29, 49.6], at: { setup: [13.3, null], move: [[37.4], [29.3, 32.3, 34.3, 38.3, 41.1, 44], [29.7, 32.7, 34.7, 38.7, 41.5, 44.4], [31, 33.1, 35.5, 40, 42.8, 45.6]], rep: [[29.3, 37.4, 41.1]] } } }
    ]
  },
  suitcase: {
    name: "Suitcase Carries", sets: 3, reps: "40", measure: "m", unit: "carry, switching hands halfway", rest: 60,
    muscles: { main: ["obliques", "forearms"], help: ["traps", "abs", "lowerback", "glutes"] },
    type: "carry", level: "beginner", easyOn: [], loads: [],
    kit: ["dumbbell", "space"], film: true,
    key: "Walk tall without leaning",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Squat down beside the dumbbell, back flat, and stand up with it in one hand",
      "Stand tall, shoulders level, the weight hanging at your side",
      "Let your other arm hang, or hold it out to the side",
      "Brace your stomach and keep breathing as you walk",
    ],
    move: [
      ["Walk slowly with small, even steps", "that makes it easier to stay tall"],
      "Walk in a straight line",
      "Halfway, squat to set the weight down and switch hands",
    ],
    rep: "One carry is the whole distance, half with each hand",
    feel: [
      ["Feel the side of your waist opposite the weight working", "it holds you upright against the pull"],
      "Your grip works hard too",
    ],
    watch: [
      ["Shrugging the shoulder that holds the weight", "keep it down, away from your ear"],
    ],
    stop: "If you can't stay upright, use a lighter weight.",
    videos: [
      { id: "VD6u03iRsD8", voice: true,
        sync: { setup: [0, 12.3], reps: [0, 15.1], at: { setup: [0, null, null, 2.6], move: [[3.2, 8], [8.6], [11.9]], rep: [[3.2, 8]] } } }
    ]
  },

  // ---------- Stretches ----------
  pigeon: {
    name: "Pigeon Pose / Figure-4", sets: 1, time: 120, perSide: true, rest: 10, getIn: 25, swap: 15,
    muscles: { main: ["glutes"], help: [] },
    type: "stretch", level: "intermediate", easyOn: ["hips"], loads: ["knees"],
    kit: [], film: true,
    key: "Gentle stretch; no knee pain",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Sit with one leg folded in front of you, the knee bent and the shin angled across your body",
      "Slide the other leg straight back, the top of the foot on the floor",
    ],
    move: [
      ["Sink your hips toward the floor, keeping them level", "level hips spare the base of your spine a twist"],
      "Stay tall, or walk your hands forward and fold over your front leg",
      "Breathe slowly and let your hip relax a little more with each breath out",
    ],
    feel: [
      ["Feel it deep in the buttock and outer hip of your front leg", "the stretch is on the muscles that turn your hip outward"],
      ["A gentle stretch at the front of your back hip is normal too", "the back leg lengthens your hip flexors"],
    ],
    watch: [
      ["Tipping to one side, the front hip in the air", "a cushion under that hip takes weight off your knee"],
    ],
    stop: "If your front knee hurts, switch to the figure-4 demo.",
    videos: [
      { id: "1o7awuDGzag", name: "Pigeon Pose", label: "Pigeon", start: 1, end: 20, voice: true,
        sync: { reps: [1, 12.5] } },
      { id: "xVq2-g_leTI", name: "Figure-4 Stretch", label: "Figure-4", getIn: 15, swap: 8, start: 11, voice: true, level: "beginner", loads: [],
        sync: { setup: [11, 31], reps: [19.2, 31], go: 14, at: { setup: [11, null] } },
        key: "Gentle stretch; keep your lower back down",
        setup: [
          "Lie on your back with both knees bent and your feet flat",
          "Cross the ankle of the leg you're stretching over the other knee",
        ],
        move: [
          "Reach through and hold the back of the bottom thigh, then gently pull it toward your chest",
          "Breathe slowly and let the stretch ease a little more with each breath out",
        ],
        feel: [
          ["Feel it in the buttock and hip of the crossed leg", "the stretch is on the muscles that turn your hip outward"],
        ],
        stop: "If you feel it in the knee rather than the hip, ease off." }
    ]
  },
  crossbody: {
    name: "Cross-Body Shoulder Stretch", sets: 1, time: 30, perSide: true, rest: 10, getIn: 8, swap: 5,
    muscles: { main: ["reardelts"], help: ["upperback"] },
    type: "stretch", level: "beginner", easyOn: ["shoulders"], loads: [],
    kit: [], film: true,
    key: "Keep the shoulder down, away from your ear",
    // sources for every reason and mistake: docs/sources.md
    setup: ["Stand or sit tall, your shoulders relaxed"],
    move: [
      "Bring one arm straight across your chest, at about shoulder height",
      "Hold it at the elbow with your other hand and gently pull it toward your chest",
    ],
    feel: ["Feel a gentle stretch across the back of your shoulder"],
    watch: [
      ["Your shoulder rolling forward", "keep your shoulder blade back to stretch the shoulder"],
    ],
    stop: "If you feel pinching at the front of the shoulder, ease off.",
    videos: [
      { id: "aIq0fLi8iak", start: 4, voice: true,
        sync: { setup: [4, 18.6], reps: [10.5, 18.6], go: 5, at: { setup: [4] } } }
    ]
  },
  tricepsstretch: {
    name: "Overhead Triceps Stretch", sets: 1, time: 30, perSide: true, rest: 10, getIn: 8, swap: 5,
    muscles: { main: ["triceps"], help: ["lats"] },
    type: "stretch", level: "beginner", easyOn: [], loads: [],
    kit: [], film: true,
    key: "Gentle pressure is enough",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand or sit tall, shoulders relaxed down and back",
      "Reach one arm up, then bend the elbow and drop your hand down your upper back",
      "Hold that arm near the elbow with your other hand, without pressing on the joint",
    ],
    move: [
      ["Gently pull the elbow toward your head", "that sends your hand further down your back"],
      "Stop at a mild stretch and hold it there, breathing freely",
    ],
    feel: ["Feel it along the back of your upper arm, and sometimes your shoulder"],
    watch: [
      ["Shrugging the raised shoulder", "keep it down, away from your ear"],
      ["Arching your lower back to reach further", "move only your arm and upper body"],
    ],
    stop: "If your shoulder pinches, lower the elbow or ease the pressure.",
    videos: [
      { id: "zzvDO56B0HE", start: 3, end: 19.5, voice: true,
        sync: { setup: [3, 19], reps: [4.9, 19], go: 4, at: { setup: [3, 10.4, null] } } }
    ]
  },
  hamstring: {
    name: "Hamstring Doorway Stretch", sets: 1, time: 60, perSide: true, rest: 10, getIn: 20, swap: 15,
    muscles: { main: ["hams"], help: ["calves"] },
    type: "stretch", level: "beginner", easyOn: [], loads: [],
    kit: ["doorway"], film: true,
    key: "Keep your hips and lower back still",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your back in a doorway, one leg along the floor through it",
      "Shuffle your bottom close to the door frame",
    ],
    move: [
      "Rest your other leg up the frame, then breathe out as you slowly straighten the knee",
      "Keep your other leg straight on the floor, heel down",
      ["Let your foot relax, neither pointed nor pulled back", "pulling it back tightens the nerve"],
      "Shuffle closer for more stretch, or back if it hurts",
      "Then move to the other side of the doorway for the other leg",
    ],
    feel: ["Feel a gentle stretch down the back of your thigh"],
    watch: [
      ["Bending either knee", "keep both legs straight"],
    ],
    stop: "If you feel tingling down the leg, back off. That's a nerve, not the muscle.",
    videos: [
      { id: "VWk9QD10Xjg", start: 1, voice: true,
        sync: { setup: [1.7, 22.2], reps: [14.1, 22.2], go: 9, at: { setup: [2.2, null] } } },
      { id: "b7k-9CZVYbA", label: "Alternate", start: 1, end: 49, voice: true,
        sync: { setup: [2.2, 48], reps: [9.4, 48], go: 4.6, at: { setup: [2.2, null] } } }
    ]
  },
  lyinghamstring: {
    name: "Lying Hamstring Stretch", sets: 1, time: 60, perSide: true, rest: 10, getIn: 12, swap: 6,
    muscles: { main: ["hams"], help: ["calves"] },
    type: "stretch", level: "beginner", easyOn: ["lowerback"], loads: [],
    kit: [], film: true,
    key: "Keep your hips and lower back still",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your back with your legs straight",
      "Bring one knee toward your chest and hold the back of that thigh with both hands",
    ],
    move: [
      "Breathe out as you slowly straighten that knee, until you feel a stretch",
      "Keep your thigh still as the knee straightens",
      "Stop at a gentle, steady pull; a slight bend in the knee is fine",
    ],
    feel: [["Feel it at the back of your thigh, and often behind the knee", "both are common in this stretch"]],
    watch: [
      ["Bouncing to reach further", "hold a slow, steady stretch"],
    ],
    stop: "If you feel tingling down the leg, back off. That's a nerve, not the muscle.",
    videos: [
      { id: "rRh5NT4N6Zg", start: 5, end: 35, voice: true,
        sync: { setup: [5, 31.8], reps: [11.9, 31.8], go: 7.4, at: { setup: [6, null] } } },
      { id: "5P3E8Pec_L8", label: "Leg straight", start: 3, voice: true,
        sync: { setup: [3, 15.2], reps: [6.1, 15.2], go: 4, at: { setup: [3] } },
        setup: ["Lie on your back with your legs straight"],
        move: [
          "Lift one leg toward the ceiling, the knee straight or slightly bent",
          "Hold behind your thigh or calf and gently draw the leg toward you, to a stretch",
          "Breathe out as you ease in, then hold it steady",
        ],
        feel: [["Feel it at the back of your thigh, and often behind the knee", "both are common in this stretch"]],
        watch: [
          ["Bouncing to reach further", "hold a slow, steady stretch"],
        ] }
    ]
  },
  calfstretch: {
    name: "Wall Calf Stretch", sets: 2, time: 30, perSide: true, rest: 10, getIn: 10, swap: 6,
    muscles: { main: ["calves"], help: [] },
    type: "stretch", level: "beginner", easyOn: [], loads: [],
    kit: ["wall"], film: true,
    key: "Keep your back heel on the floor",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand facing a wall, hands on it at shoulder height",
      "Step one foot back, both feet pointing straight ahead",
      ["Keep your back knee straight", "it stretches the gastrocnemius, which crosses the knee"],
    ],
    move: [
      "Bend your front knee and slowly lean in until you feel a stretch in your back calf",
      "Hold it there and breathe normally",
    ],
    feel: ["Feel a gentle stretch in the calf of your back leg"],
    watch: [["Bouncing to stretch further", "hold a slow, steady stretch"],
      ["Bending at the hips, bottom pushed out", "keep your body in a straight line"]],
    stop: "If the back of your heel hurts, ease off; if it still hurts, leave this stretch out.",
    videos: [
      { id: "3_ZrG8PHKrk", label: "Knee straight", start: 3, end: 24, voice: true,
        sync: { setup: [5.3, 23.5], reps: [12.8, 23.5], go: 8.2, at: { setup: [5.9, null, null] } } },
      { id: "kTnS4Sxnt0E", name: "Bent-Knee Calf Stretch", label: "Knee bent", start: 3, end: 22.6, voice: true,
        key: "Bend your back knee and keep the heel down",
        setup: [
          "Stand facing a wall, hands on it at shoulder height",
          "Step one foot back a little, both feet pointing straight ahead",
        ],
        move: [
          "Bend both knees and slowly lean in until you feel a stretch low in your back calf",
          "Hold it there and breathe normally",
        ],
        feel: [["Feel it lower down your calf", "the bent knee moves the stretch to the deeper soleus"]],
        watch: [["Bouncing to stretch further", "hold a slow, steady stretch"]],
        sync: { setup: [3, 22], reps: [9.6, 22], go: 5.8, at: { setup: [3.3, null] } } }
    ]
  },
  // ---------- Bodyweight and bands (batch 1) ----------
  bwsquat: {
    name: "Bodyweight Squat", sets: 3, reps: "10–12", unit: "reps", rest: 60,
    kit: [], film: true,
    muscles: { main: ["quads", "glutes"], help: ["adductors", "hams"] },
    type: "squat", level: "beginner", easyOn: [], loads: ["knees"], easier: ["boxsquat"], harder: ["gobletsquat"],
    key: "Sit back and down; knees follow your toes",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand with your feet about shoulder-width apart, toes turned slightly out",
      ["Brace your stomach", "that keeps your spine steady"],
      "Chest up, eyes looking straight ahead",
    ],
    move: [
      ["Breathe in and lower, reaching your arms forward", "they help you balance"],
      "Go down until your thighs are about level with the floor",
      "Breathe out and push through your whole foot to stand tall",
    ],
    feel: [
      "Feel it in the front of your thighs and your glutes",
    ],
    watch: [
      ["Knees caving in", "push them out in line with your toes"],
      ["Heels lifting or your lower back rounding at the bottom", "stop just above that depth"],
    ],
    stop: "If your knees hurt, only go as low as feels comfortable.",
    videos: [
      { id: "3fl7uYmiMVw",
        sync: { reps: [0.3, 18.2], at: { move: [[0.8, 4.1, 7.3, 10.6, 14.2], [1.5, 4.9, 8.1, 11.5, 15], [2.4, 5.6, 8.8, 12.3]] } } },
      { id: "P-yaD24bUE8", label: "Side view", start: 30, end: 39, voice: true,
        sync: { reps: [30, 38], at: { move: [[32.8], [33.2], [30.9, 34.1]] } } }
    ]
  },
  gobletsquat: {
    name: "Goblet Squat", sets: 3, reps: "8–10", unit: "reps", rest: 90,
    kit: ["dumbbell"], film: true,
    muscles: { main: ["quads", "glutes"], help: ["adductors", "hams", "upperback"] },
    type: "squat", level: "beginner", easyOn: [], loads: ["knees"], easier: ["bwsquat"], harder: ["bbsquat"],
    key: "Chest tall; elbows inside your knees",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Feet a little wider than your hips, toes turned slightly out",
      ["Hold one dumbbell upright against your chest, just under your chin", "the weight in front helps you stay upright"],
      ["Tuck your elbows in and brace your core", "that keeps your spine steady"],
    ],
    move: [
      "Breathe in and send your hips back and down",
      ["Lower until your thighs pass level with the floor", "going deeper works your glutes more"],
      "Breathe out and push both feet into the floor to stand tall",
    ],
    feel: [
      "The front of your thighs and your glutes",
      "Your core and upper back, holding the weight up",
    ],
    watch: [
      ["Knees caving in", "push them out in line with your toes"],
      ["Heels lifting or your lower back rounding at the bottom", "stop just above that depth"],
    ],
    stop: "If your knees or lower back hurt, don't go as deep.",
    videos: [
      { id: "2LnkzQ7paAc", start: 2, end: 26.4, voice: true,
        sync: { reps: [4.2, 24.2], at: { move: [[4.3, 6.9, 9.2, 11.9, 14.4, 16.8, 19.5], [5, 7.5, 10, 12.6, 15, 17.6, 20], [5.4, 7.9, 10.4, 13, 15.3, 18, 20.2]] } } }
    ]
  },
  splitsquat: {
    name: "Split Squat", sets: 3, reps: "8", unit: "reps each side", rest: 60,
    kit: [], film: true, kitOptional: ["dumbbells"],
    muscles: { main: ["quads", "glutes"], help: ["adductors", "hams", "calves"] },
    type: "lunge", level: "beginner", easyOn: [], loads: ["knees"], easier: ["stepup"], harder: ["dbrevlunge"],
    key: "Go straight down, not forward",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Take a long step forward with one foot and let your back heel lift",
      ["Keep your feet hip-width apart", "one foot straight behind the other makes it hard to balance"],
      "Hands on your hips, chest upright",
    ],
    move: [
      "Bend both knees and lower your back knee until it's just above the floor",
      "Push through both feet to straighten your legs and rise",
      ["Keep breathing as you go", "holding your breath raises your blood pressure the most"],
    ],
    rep: "Do all your reps on one leg, then switch",
    feel: [
      "Feel it in the front of your thigh and your glute on the front leg",
    ],
    watch: [
      ["Your front knee caving inward", "keep it in line with your toes"],
      ["Leaning your chest forward", "stay upright: leaning puts more strain on your lower back"],
    ],
    stop: "If your front knee hurts, take a longer stance and don't go as low.",
    videos: [
      { id: "qW5OGJ62ZjY", start: 4, end: 51, voice: true,
        sync: { setup: [9.2, 34.5], reps: [41.6, 50.3], at: { move: [[42.7], [46.3], [42, 44, 46]], rep: [[42, 44, 46, 48]] } } }
    ]
  },
  wallpushup: {
    name: "Wall Push-Up", sets: 3, reps: "8–10", unit: "reps", rest: 60,
    kit: ["wall"], film: true,
    muscles: { main: ["chest", "triceps"], help: ["delts", "abs"] },
    type: "push", level: "beginner", easyOn: ["wrists", "shoulders"], loads: [], harder: ["inclinepushup"],
    key: "Body in one straight line from head to heels",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand facing a wall at arm's length, feet hip-width apart",
      "Hands flat on the wall at chest height, shoulder-width apart",
      ["Take a small step back", "the further back your feet are, the harder it gets"],
      ["Brace your stomach and squeeze your glutes", "that holds your body rigid"],
    ],
    move: [
      "Breathe in and bend your arms to bring your chest close to the wall",
      ["Keep your elbows close to your sides", "flared out, they strain the shoulder"],
      "Breathe out and push the wall away until your arms are straight",
    ],
    feel: [
      "Feel it in your chest, the backs of your arms and the fronts of your shoulders",
    ],
    watch: [
      ["Your hips dipping toward the wall", "squeeze your glutes and brace your stomach"],
      ["Reaching for the wall with your head", "lead with your chest, so your arms do the work"],
    ],
    stop: "If your wrists or shoulders hurt, stand closer to the wall.",
    videos: [
      { id: "i3-mD-JHmmA", start: 6, end: 52.6, voice: true,
        sync: { setup: [6, 22], reps: [32.2, 52], at: { move: [[32.3, 35.7, 38.9, 42.3], [32.6, 36, 39.2, 42.6], [34.1, 37.2, 40.6, 43.9]] } } }
    ]
  },
  inclinepushup: {
    name: "Incline Push-Up", sets: 3, reps: "10–12", unit: "reps", rest: 60,
    kit: ["ledge"], film: true,
    muscles: { main: ["chest", "triceps"], help: ["delts", "abs"] },
    type: "push", level: "beginner", easyOn: [], loads: ["wrists"], easier: ["wallpushup"], harder: ["pushup"],
    key: "Body in one straight line from head to heels",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Use a sturdy bench, table or counter that won't slide",
      ["Choose a higher one to start", "the higher it is, the less of your weight you push"],
      ["Hands on its edge, under your shoulders", "wider strains the shoulder"],
      "Walk your feet back a few steps and come up onto your toes",
      ["Brace your stomach and squeeze your glutes", "that holds your body rigid"],
    ],
    move: [
      "Breathe in and lower your chest until it nearly touches the edge",
      ["Elbows angled back", "flared out, they strain the shoulder"],
      "Breathe out and push yourself back up until your arms are straight",
    ],
    feel: [
      "Feel it in your chest, the backs of your arms and the fronts of your shoulders",
    ],
    watch: [
      ["Your hips sagging toward the floor", "squeeze your glutes and brace your stomach"],
      ["Your head dropping", "keep it in line with your spine"],
    ],
    stop: "If your wrists or shoulders hurt, use a higher surface.",
    videos: [
      { id: "E--Ls5QtFqI", end: 11.8,
        sync: { reps: [0.2, 8.4], at: { move: [[0.5, 4], [1.4, 5.1], [2.4, 6.3]] } } }
    ]
  },
  pushup: {
    name: "Push-Up", sets: 3, reps: "8–10", unit: "reps", rest: 90,
    kit: [], film: true,
    muscles: { main: ["chest", "triceps"], help: ["delts", "abs"] },
    type: "push", level: "intermediate", easyOn: [], loads: ["wrists", "shoulders"], easier: ["inclinepushup"],
    key: "Keep your hips in line; don't let them sag",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["On all fours, hands under your shoulders", "wider strains the shoulder"],
      "Step your feet back so your body is straight from head to heels",
      ["Brace your stomach and squeeze your glutes", "that holds your body rigid"],
      "Head in line with your body, eyes on the floor",
    ],
    move: [
      "Breathe in and lower your chest as far as you can with good form",
      ["Elbows angled back", "flared out, they can pinch the shoulder"],
      "Breathe out and push the floor away to straighten your arms",
    ],
    feel: [
      "Feel it in your chest, the backs of your arms and the fronts of your shoulders",
    ],
    watch: [
      ["Your hips piking up", "lower them in line with your shoulders"],
      ["Your head dropping toward the floor", "keep it in line with your spine"],
    ],
    stop: "If your wrists hurt, hold dumbbell handles. If your shoulders hurt, keep your elbows closer to your sides.",
    videos: [
      { id: "ZR1QBUtC1GY", start: 12, end: 55, voice: true,
        sync: { setup: [12, 32], reps: [34, 52], at: { setup: [12, null, null, null], move: [[34.7, 44.5], [35.6, 38, 45.4, 47.5], [39.7, 48.8]] } } }
    ]
  },
  bandpulldown: {
    name: "Band Pulldown", sets: 3, reps: "12–15", unit: "reps", rest: 60,
    kit: ["band", "door"], film: true,
    muscles: { main: ["lats"], help: ["biceps", "upperback", "reardelts"] },
    type: "pullup", level: "beginner", easyOn: [], loads: [], harder: ["latpulldown"],
    key: "Elbows down to your sides; shoulders away from your ears",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Check the band for nicks or tears", "a damaged band can snap"],
      ["Fix it high with a door anchor, on a closed door that opens away from you", "so the band can't pull it open"],
      "Kneel upright facing the door, a little way back from it",
      "Reach up and hold the band, one hand on each side, so it's slightly tight",
      ["Brace your stomach and squeeze your glutes", "that keeps your back upright"],
    ],
    move: [
      "Breathe out and pull straight down, chest up",
      ["Stop before your elbows go behind you", "going further stresses the shoulder joint"],
      "Squeeze your shoulder blades down and together at the bottom",
      "Breathe in and let your arms rise slowly back up",
    ],
    feel: [
      ["Feel it down the sides of your back", "those muscles do most of the work"],
    ],
    watch: [
      ["Leaning back to help the pull", "keep your body upright and still"],
      ["Hunching forward as you pull", "keep your chest up and your neck long"],
    ],
    stop: "If your shoulder pinches at the top, don't reach as high.",
    videos: [
      { id: "84D8bVJWB3s", start: 38, end: 75.5, voice: true,
        sync: { setup: [38, 59.6], reps: [45.1, 55.2], at: { setup: [38, null, null, null, null], move: [[45.3, 49.2], [45.7, 49.4], [46.2, 49.9], [47.4, 51]] } } }
    ]
  },
  bandrow: {
    name: "Band Seated Row", sets: 3, reps: "12–15", unit: "reps", rest: 60,
    kit: ["band"], film: true,
    muscles: { main: ["upperback", "lats"], help: ["biceps", "reardelts"] },
    type: "pull", level: "beginner", easyOn: [], loads: [], harder: ["cablerow"],
    key: "Sit tall; don't lean back to pull",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Check the band for nicks or tears", "a damaged band can snap"],
      "Sit on the floor, legs out in front",
      "Fold the band in half and loop it round the arches of your feet",
      "Hold an end in each hand, arms straight",
    ],
    move: [
      "Breathe out and pull your hands toward your lower ribs",
      "Keep your elbows close to your sides",
      "Squeeze your shoulder blades together at the end",
      ["Breathe in and let your arms straighten slowly", "so the band can't snap back"],
    ],
    feel: [
      "Feel it in your upper back, the backs of your shoulders and your biceps",
    ],
    watch: [
      ["Rounding your back", "lift your chest and sit up tall"],
      ["Shrugging your shoulders up", "keep them relaxed and down"],
    ],
    stop: "If your lower back aches, bend your knees a little more.",
    videos: [
      { id: "b3035OyY4c8", start: 14, end: 73, voice: true,
        sync: { setup: [14, 28.3], reps: [28.3, 47.6], at: { setup: [14, null, 16, null], move: [[28.4, 31.2, 33.8, 36.2, 38.9, 41.3], [28.7, 31.5, 34.1, 36.5, 39.2, 41.6], [29.2, 31.9, 34.4, 36.9, 39.6, 42.1], [30.6, 33, 35.3, 38, 40.4]] } } },
      { id: "aafaCFMvDKk", label: "Band on a door", start: 10, end: 44, kit: ["band", "door"],
        setup: [
          ["Check the band for nicks or tears", "a damaged band can snap"],
          ["Fix it low with a door anchor, on a closed door that opens away from you", "so the band can't pull it open"],
          "Sit facing the door, legs out in front, feet against it",
          "Hold an end in each hand, arms straight",
        ],
        sync: { reps: [10.7, 42.6], at: { move: [[13.7, 23.6, 25.6, 27.2, 30.5, 33.6, 38.6], [11, 14.1, 24, 27.7, 33.9, 38.9], [16.9, 18.8, 26, 39.3], [12.3, 24.7, 26.6, 29, 36.3]] } } }
    ]
  },
  glutebridge: {
    name: "Glute Bridge", sets: 3, reps: "12", unit: "reps", rest: 45,
    kit: [], film: true,
    muscles: { main: ["glutes"], help: ["hams"] },
    type: "hinge", level: "beginner", easyOn: ["lowerback"], loads: [], harder: ["dbglutebridge", "slbridge"],
    key: "Squeeze your glutes at the top; don't arch your back",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your back, knees bent, feet flat and hip-width apart",
      ["Arms by your sides, palms down", "they help steady you"],
      ["Bring your feet close to your hips", "that keeps the work in your glutes, not your hamstrings"],
      ["Brace your stomach", "that stops your lower back arching as you lift"],
    ],
    move: [
      "Breathe out and press through your feet to lift your hips",
      "Lift until your shoulders, hips and knees are in a straight line",
      "Breathe in and lower slowly to the floor",
    ],
    feel: [
      ["Feel it in your glutes", "they're the main muscle working"],
    ],
    watch: [
      ["Feeling it mostly in the backs of your thighs", "walk your feet a little closer to your hips"],
      ["Rushing up and dropping down", "lift and lower slowly"],
    ],
    stop: "If your hamstrings cramp, move your feet closer to your hips.",
    videos: [
      { id: "tqp5XQPpTxY",
        sync: { reps: [0, 17.9], at: { move: [[0, 4.2, 8.9, 13.5], [0.6, 5.2, 9.8, 14.3], [2, 6.5, 10.9, 15.5]] } } }
    ]
  },
  dbglutebridge: {
    name: "Dumbbell Glute Bridge", sets: 3, reps: "10–12", unit: "reps", rest: 60,
    kit: ["dumbbell"], film: true,
    muscles: { main: ["glutes"], help: ["hams"] },
    type: "hinge", level: "beginner", easyOn: [], loads: [], easier: ["glutebridge"], harder: ["slbridge"],
    key: "Squeeze your glutes at the top",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Sit with the dumbbell across the front of your hips, then lie back, knees bent and feet flat",
      ["Hold the dumbbell in place with both hands", "that stops it rolling"],
      ["Put a folded towel under it if it digs in", "it cushions your hips"],
      ["Bring your feet close to your hips", "that keeps the work in your glutes, not your hamstrings"],
      ["Brace your stomach", "that stops your lower back arching as you lift"],
    ],
    move: [
      "Breathe out and press through your feet to lift your hips",
      "Lift until your shoulders, hips and knees are in a straight line",
      "Breathe in and lower slowly to the floor",
    ],
    feel: [
      ["Feel it in your glutes", "they're the main muscle working"],
    ],
    watch: [
      ["Arching your lower back to push higher", "stop at the straight line and let your glutes lift you"],
      ["Your knees caving inward", "keep them in line with your toes"],
    ],
    stop: "If your lower back hurts, use a lighter weight and don't lift as high.",
    videos: [
      { id: "PSMW7iSi2BU", end: 31, voice: true,                      // no set-up shown: the reps play through it
        sync: { reps: [1, 26], at: { move: [[1, 5.2, 9.2, 13.3, 17.9, 22.1], [5.7, 9.7, 13.9, 18.4, 22.5], [7, 11.8, 16.4, 19.8, 23.8]] } } }
    ]
  },
  deadbug: {
    name: "Dead Bug", sets: 3, reps: "8", unit: "reps each side", rest: 45,
    kit: [], film: true,
    muscles: { main: ["abs"], help: ["obliques", "hipflexors"] },
    type: "core", level: "beginner", easyOn: ["lowerback"], loads: [], harder: ["planktaps"],
    key: "Lower back stays on the floor",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your back on a mat, arms straight up above your shoulders",
      "Lift your feet one at a time, knees bent at a right angle over your hips",
      ["Brace your stomach", "that holds your trunk still while your arms and legs move"],
    ],
    move: [
      "Slowly reach one arm back past your head as the opposite leg straightens",
      "Stop with them hovering a few inches above the floor",
      "Pause for a breath, then bring them back",
      ["Keep breathing all the way through", "holding your breath makes your core less steady"],
    ],
    rep: "Switch to the other arm and leg each rep",
    feel: [
      "Feel it in your stomach muscles",
    ],
    watch: [
      ["Rushing the arm and leg", "move slowly so your core stays in control"],
    ],
    stop: "If your lower back lifts, don't lower your arm and leg as far. If it hurts, stop.",
    videos: [
      { id: "GbSC02oU3To", start: 10, end: 61, voice: true,
        sync: { setup: [10, 34], reps: [44.4, 59.4], at: { move: [[45.8, 53.4], [47.6, 48.6, 55.4], [50, 56.1], [45.8, 48, 50.5, 53.4]], rep: [[45.5, 52.8]] } } }
    ]
  },
  birddog: {
    name: "Bird Dog", sets: 3, reps: "8", unit: "reps each side", rest: 45,
    kit: [], film: true,
    muscles: { main: ["lowerback", "glutes"], help: ["abs", "delts"] },
    type: "core", level: "beginner", easyOn: ["lowerback"], loads: ["wrists", "knees"],
    key: "Keep your hips level; don't twist",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "On all fours on a mat, hands under your shoulders, knees under your hips",
      ["Brace your stomach", "that holds your back still as your arm and leg move"],
      ["Look down at the floor", "that keeps your neck in line with your back"],
    ],
    move: [
      "Breathe out and reach one arm forward and the opposite leg back",
      ["Stop when both are level with your body", "going higher arches your lower back"],
      "Hold for a moment, then lower them slowly",
    ],
    rep: "Switch to the other arm and leg each rep",
    feel: [
      "Feel it in your glute, your shoulder and your stomach",
    ],
    watch: [
      ["Your lower back sagging as the leg lifts", "lift the leg only as high as your back stays still"],
      ["Rushing the reach", "slow down; rushing takes the work away from your core"],
    ],
    stop: "If kneeling hurts your knees, add padding. If your wrists hurt, make fists.",
    videos: [
      { id: "xEDnlOxeJH4", start: 10, end: 73, voice: true,
        sync: { setup: [10, 18.4], reps: [43.6, 58.7], at: { move: [[44, 54.9], [46.4, 56.2], [49.2, 56.6]], rep: [[51.6, 57.6]] } } }
    ]
  },
  sideplank: {
    name: "Kneeling Side Plank", sets: 2, time: 30, perSide: true, rest: 30, getIn: 10, swap: 8,
    kit: [], film: true,
    muscles: { main: ["obliques"], help: ["abs", "glutes", "delts"] },
    type: "core", level: "beginner", easyOn: ["lowerback"], loads: ["shoulders"],
    key: "Hips up and forward; don't let them sag",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your side on a mat, knees bent, one leg on top of the other",
      "Prop yourself up on your forearm, elbow under your shoulder",
      "Rest your top hand on your hip",
      ["Brace your stomach", "that stiffens your spine"],
    ],
    move: [
      "Lift your hips until your body is straight from knees to head",
      ["Breathe steadily as you hold", "holding your breath makes your core less steady"],
      "Keep your head in line with your spine",
    ],
    feel: [
      "Feel it along the side of your waist and hip nearest the floor",
    ],
    watch: [
      ["Rolling forward or back", "keep your hips and shoulders stacked, chest facing forward"],
      ["Sinking into your shoulder", "press the floor away, shoulder away from your ear"],
    ],
    stop: "If your shoulder hurts, lower down and rest.",
    videos: [
      { id: "UurF0EhHFLg", end: 35.5, voice: true,
        sync: { reps: [1.4, 35] } }
    ]
  },
  wallslide: {
    name: "Wall Slides", sets: 2, reps: "10", unit: "reps", rest: 30,
    kit: ["wall", "towel"], film: true,
    muscles: { main: ["delts"], help: ["traps", "upperback"] },
    type: "mobility", level: "beginner", easyOn: ["shoulders"], loads: [],
    key: "Move slowly, only as high as is comfortable",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand tall, facing a wall, close enough to touch it",
      ["Hold a small towel against the wall with both hands", "it helps your hands slide"],
      "Put the edges of your hands on it, thumbs toward you",
    ],
    move: [
      ["Step in and press gently into the wall as you slide your hands up", "pressing in makes it easier not to shrug"],
      "Slide back down slowly to where you started",
    ],
    feel: ["Feel your shoulder and upper back muscles working as you reach"],
    watch: [
      ["Shrugging your shoulders up toward your ears", "reach up through your little fingers instead"],
    ],
    stop: "If you feel a sharp pinch, stop lower down.",
    videos: [
      { id: "Eaj_NG5_hIo", start: 10, end: 44.5, voice: true,
        sync: { setup: [10, 27], reps: [18, 42.3], at: { setup: [10, null, null], move: [[18.2, 27, 30.1, 35.3], [24.2, 28.4, 32.3, 36.6]] } } }
    ]
  }
,

  // ---------- Gym machines and barbells (batch 2) ----------
  legpress: {
    name: "Leg Press", sets: 3, reps: "10–12", unit: "reps", rest: 90,
    kit: ["legpress"], film: true,
    muscles: { main: ["quads", "glutes"], help: ["hams", "adductors", "calves"] },
    type: "squat", level: "beginner", easyOn: ["lowerback"], loads: ["knees"],
    key: "Lower back stays on the pad",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Move the seat so your knees bend to about a right angle", "a deeper start can lift your hips off the pad"],
      ["Put the pin fully in at a light weight", "a half-in pin can let the weights drop"],
      "Feet flat in the middle of the platform, a little wider than your hips",
      ["Press your back and head into the pad and hold the handles", "that keeps your upper body still"],
    ],
    move: [
      "Breathe out and push through your heels",
      ["Stop with your knees slightly bent", "locking them stresses the joint"],
      "Breathe in and bend your knees to bring the platform back",
      ["Stop just before the weights touch", "that keeps the work on your muscles"],
    ],
    feel: [
      "The front of your thighs and your glutes",
    ],
    watch: [
      ["Heels lifting off the platform", "place your feet a little higher and keep them flat"],
      ["Knees falling inward", "point them the same way as your toes"],
      ["Holding your breath as you push", "breathe out on every push"],
    ],
    stop: "If your knees or lower back hurt, don't lower the platform as far.",
    videos: [
      { id: "p5dCqF7wWUw", start: 11, end: 57, voice: true,
        sync: { setup: [14.2, 40.2], reps: [40.6, 55.8], at: { setup: [14.2, null, null, null], move: [[40.9, 51.8], [43.2, 45.2], [48.7], [49.7]] } } }
    ]
  },
  latpulldown: {
    name: "Lat Pulldown", sets: 3, reps: "10–12", unit: "reps", rest: 60,
    kit: ["latpulldown"], film: true,
    muscles: { main: ["lats"], help: ["biceps", "upperback", "reardelts"] },
    type: "pullup", level: "beginner", easyOn: [], loads: [], easier: ["bandpulldown"],
    key: "Pull to your chest, never behind your neck",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Set the thigh pads snug on top of your thighs",
      ["Stand and take hold wide enough that your forearms are upright at the bottom", "that gives you a full range"],
      "Sit down, feet flat, arms straight",
    ],
    move: [
      "Lean back slightly and breathe out as you drive your elbows down to your sides",
      ["Stop when your elbows start going back", "going further strains your shoulders"],
      "Hold for a count at the bottom",
      "Breathe in and let your arms rise slowly until they're straight",
    ],
    feel: [
      ["Down the sides of your back", "those muscles do most of the work"],
    ],
    watch: [
      ["Swinging your body to pull", "use a lighter weight and keep your body still"],
      ["Shrugging your shoulders up", "keep them away from your ears"],
    ],
    stop: "If your shoulders pinch, use a narrower grip and don't reach as high.",
    videos: [
      { id: "oMJmAHRZXBk", start: 15, end: 70, voice: true,
        sync: { setup: [15, 30.2], reps: [35.4, 58], at: { move: [[35.7, 41.8, 47.2, 52.4], [36.9, 42.8, 48.3, 53.4], [37.4, 43.3, 48.8, 53.9], [39, 44.7]] } } }
    ]
  },
  cablerow: {
    name: "Seated Cable Row", sets: 3, reps: "10–12", unit: "reps", rest: 60,
    kit: ["cablerow"], film: true,
    muscles: { main: ["upperback", "lats"], help: ["biceps", "reardelts"] },
    type: "pull", level: "beginner", easyOn: [], loads: [], easier: ["bandrow"],
    key: "Sit tall; move your arms, not your back",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Feet on the footplates, knees slightly bent", "locked knees strain the joints"],
      "Set a light weight",
      "Lean forward from your hips to take the handle, then sit back up",
      "Chest up, shoulders down and back",
    ],
    move: [
      "Breathe out and pull the handle to your upper stomach, just below your chest",
      "Keep your elbows close to your sides",
      "Squeeze your shoulder blades together and pause",
      "Breathe in and straighten your arms slowly",
    ],
    feel: [
      "Between your shoulder blades and down the sides of your back",
    ],
    watch: [
      ["Shrugging your shoulders up", "keep them down, away from your ears"],
      ["Rounding your back", "lift your chest"],
    ],
    stop: "If your lower back aches, bend your knees more and stay upright.",
    videos: [
      { id: "f_r95UajQcg", end: 30, voice: true,
        sync: { reps: [0, 26.9], at: { move: [[0.5, 7.3, 13], [1.1, 7.9, 13.3, 18.4], [1.6, 8.9, 18.8], [3.3, 14.5, 24.3]] } } }
    ]
  },
  chestpress: {
    name: "Machine Chest Press", sets: 3, reps: "10–12", unit: "reps", rest: 90,
    kit: ["chestpress"], film: true,
    muscles: { main: ["chest", "triceps"], help: ["delts"] },
    type: "push", level: "beginner", easyOn: [], loads: [], harder: ["benchpress"],
    key: "Shoulders back; don't lock your elbows",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Set the seat so the handles line up with the middle of your chest",
      ["Put the pin fully in at a light weight", "a half-in pin can let the weights drop"],
      ["Feet flat on the floor", "that steadies your body"],
      "Sit back against the pad and grip the middle of the handles",
    ],
    move: [
      "Breathe out and press the handles away from you",
      ["Think of bringing your elbows toward each other", "that keeps the work in your chest"],
      "Breathe in and bring the handles back slowly, in line with your chest",
      "Stop just before the weights touch",
    ],
    feel: [
      "Across your chest and the backs of your arms",
    ],
    watch: [
      ["Shrugging as you press", "keep your shoulders down, away from your ears"],
      ["Arching your back off the pad", "keep your back flat against it"],
    ],
    stop: "If the front of your shoulder hurts, don't let the handles come as far back.",
    videos: [
      { id: "sqNwDkUU_Ps", start: 10, end: 55, voice: true,
        sync: { setup: [15.8, 31.8], reps: [31.8, 49.4], at: { move: [[32.2, 37.6, 40.9, 43.8, 46.6], [32.6, 38, 41.2, 44.1], [34.9, 39.3, 42.5, 45.4], [36.2, 39.9, 43.1, 45.9]] } } }
    ]
  },
  bbsquat: {
    name: "Barbell Back Squat", sets: 3, reps: "6–8", unit: "reps", rest: 180,
    kit: ["barbell", "rack"], film: true,
    muscles: { main: ["quads", "glutes"], help: ["adductors", "hams", "lowerback", "abs"] },
    type: "squat", level: "intermediate", easyOn: [], loads: ["knees", "lowerback"], easier: ["gobletsquat"],
    key: "Chest up; knees out over your toes",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Set the hooks so the bar sits just below your shoulders", "so you lift it off by standing up"],
      ["Set the safety arms just below your lowest squat", "to catch the bar if you get stuck"],
      ["Load both sides evenly and put collars on", "they keep the plates from sliding"],
      "Grip a little wider than your shoulders",
      ["Squeeze your shoulder blades together", "that makes a firm shelf for the bar"],
      "Duck under, rest the bar on that shelf, stand up and take a couple of small steps back",
      "Feet about shoulder-width apart, toes turned slightly out",
    ],
    move: [
      "Breathe in, brace, and send your hips back and down",
      ["Eyes ahead or slightly up, head in line with your back", "looking down tips your chest forward"],
      ["Lower until your thighs are level with the floor", "going deeper works your glutes more"],
      "Breathe out and push through your whole foot to stand up",
    ],
    rep: "After your last rep, walk forward and set the bar back in the hooks",
    feel: [
      "The front of your thighs and your glutes",
      "Your inner thighs too, the deeper you go",
    ],
    watch: [
      ["Hips rising before your chest as you stand", "lift your hips and shoulders together"],
      ["Lower back rounding at the bottom", "stop just above that depth"],
      ["Heels lifting", "keep your weight over your whole foot"],
    ],
    stop: "Squat inside a rack with the safety bars set. If your knees or back hurt, lower the weight and the depth.",
    videos: [
      { id: "Gi9XXhJ-BOs", end: 33.3,
        sync: { setup: [0, 16.9], reps: [10.9, 32.7], at: { setup: [0, null, null, 0, null, 4.6, null], move: [[10.9, 14, 17.2, 20.2, 23.5], [10.9, 14, 17.2, 20.2, 23.5], [11, 14.2, 17.4, 20.4, 23.7], [12.2, 15.3, 18.5, 21.6, 24.9]], rep: [[26.7]] } } }
    ]
  },
  deadlift: {
    name: "Barbell Deadlift", sets: 3, reps: "5", unit: "reps", rest: 180,
    kit: ["barbell"], film: true,
    muscles: { main: ["glutes", "hams", "lowerback"], help: ["quads", "traps", "forearms", "upperback"] },
    type: "hinge", level: "intermediate", easyOn: [], loads: ["lowerback"], easier: ["rdl"],
    key: "Back flat; bar stays close to your legs",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Stand with the bar over the middle of your feet, shins close to it",
      "Feet about hip-width apart, toes turned slightly out",
      "Push your hips back and bend your knees to reach the bar",
      ["Grip it just outside your legs, both palms facing you", "an underhand grip risks tearing a biceps"],
      "Hips a little higher than your knees, shoulders over the bar",
      ["Lift your chest, shoulders down, and pull gently until you feel the bar's weight", "that keeps your lower back steady"],
    ],
    move: [
      "Breathe in, brace, and push the floor away",
      "Hips and shoulders rise together",
      "Breathe out as you stand tall and squeeze your glutes",
      "Lower it by pushing your hips back first, then bending your knees",
      "Pause at the bottom and brace again before the next rep",
    ],
    feel: [
      "Your glutes and the backs of your thighs",
      ["Your grip", "your forearms hold the bar"],
    ],
    watch: [
      ["Hips shooting up before your chest", "lift your chest and hips together"],
      ["Jerking the bar off the floor", "pull gently until you feel its weight, then push"],
      ["Leaning back at the top", "stand tall with your ribs over your hips"],
    ],
    stop: "If your lower back rounds or hurts, stop and lighten the weight.",
    videos: [
      { id: "yPqv3ejnZvc", start: 0.5, end: 15,
        sync: { setup: [0.5, 13.2], reps: [2, 13.2], at: { setup: [0.5, null, null, null, null, null], move: [[2.1, 5.9, 9.4], [2.4, 6.2, 9.7], [2.9, 6.6, 10.1], [4.1, 7.9], [5.3, 8.9]] } } }
    ]
  },
  benchpress: {
    name: "Barbell Bench Press", sets: 3, reps: "6–8", unit: "reps", rest: 180,
    kit: ["barbell", "bench", "rack"], film: true,
    muscles: { main: ["chest", "triceps"], help: ["delts"] },
    type: "push", level: "intermediate", easyOn: [], loads: ["shoulders", "elbows"], easier: ["chestpress"],
    key: "Shoulder blades squeezed together, feet planted",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Set the hooks just below your reach lying down", "so you can unrack without sitting up"],
      ["Set the safety arms just below your chest", "if you get stuck, you can set the bar down on them"],
      "Lie with your eyes under the bar, feet flat on the floor",
      ["Grip a little wider than your shoulders, thumbs wrapped round", "that braces your wrists"],
      "Straighten your arms to lift the bar off, and bring it over your shoulders",
    ],
    move: [
      "Breathe in and lower the bar slowly to the middle of your chest",
      "Breathe out and press it back up over your shoulders",
    ],
    rep: "After your last rep, move the bar back to touch the uprights, then lower it onto the hooks",
    feel: [
      "Across your chest and the backs of your arms",
    ],
    watch: [
      ["Elbows flaring straight out to the sides", "angle them in toward your body"],
      ["Bouncing the bar off your chest", "lower it under control"],
      ["Hips lifting off the bench", "keep them down and press through your feet"],
    ],
    stop: "Use a spotter or safety arms. If your shoulder hurts at the bottom, stop a little above your chest.",
    videos: [
      { id: "xS3MqdFppiY", start: 5,
        sync: { reps: [5.8, 28.6], at: { move: [[6.1, 9.7, 13.6, 17.3, 20.8, 25], [7.9, 11.2, 15, 18.7, 22.2]], rep: [[12.6, 16.1]] } } },
      { id: "_QFCI4hhy70", label: "Safety arms", start: 6.2, end: 27.2, voice: true,
        sync: { setup: [6.4, 26.6], reps: [14.5, 26.6], at: { setup: [6.4, 19.3, 8.2, null, 13.2], move: [[14.6], [17, 21.7]], rep: [[18]] } } }
    ]
  },
  ohp: {
    name: "Barbell Overhead Press", sets: 3, reps: "6–8", unit: "reps", rest: 120,
    kit: ["barbell", "rack"], film: true,
    muscles: { main: ["delts", "triceps"], help: ["traps", "upperback", "abs"] },
    type: "pushup", level: "intermediate", easyOn: [], loads: ["shoulders", "lowerback"], easier: ["seatedohp"],
    key: "Squeeze your glutes; don't lean back",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Set the hooks so the bar sits at upper-chest height",
      "Grip just outside your shoulders, palms facing forward",
      "Bend your knees a little, bring the bar to your upper chest, then stand and step back",
      "Feet about shoulder-width apart",
      ["Brace your stomach and pull your ribs down", "that protects your lower back"],
    ],
    move: [
      "Breathe in with the bar resting on your upper chest",
      "Breathe out and press it straight up, moving your head back out of its way",
      "Finish with your arms straight and your biceps by your ears",
      "Breathe in and lower it slowly to your upper chest",
      ["Keep your knees still", "using your legs turns it into a different lift"],
    ],
    rep: "After your last rep, walk forward and set the bar back in the hooks",
    feel: [
      "The fronts and sides of your shoulders, and the backs of your arms",
    ],
    watch: [
      ["The bar drifting forward", "press it straight up and bring your head through"],
      ["Elbows pointing at the floor at the start", "let them drift a little in front of the bar"],
    ],
    stop: "If your lower back arches or your shoulder pinches, use a lighter weight.",
    videos: [
      { id: "afR3tPH6y_g", end: 42.5, voice: true,
        sync: { setup: [0, 24.8], reps: [10, 32.2], at: { setup: [0, null, 6.4, null, null], move: [[10.1, 14.3, 19.2, 24.4], [10.7, 15.4, 20.3, 26.4], [11.8, 16.6, 21.7, 28.2], [13, 17.8, 22.9, 29.4], [10.7, 15.4, 20.3, 26.4]], rep: [[13, 17.8, 22.9]] } } }
    ]
  },
  bbrow: {
    name: "Barbell Bent-Over Row", sets: 3, reps: "8–10", unit: "reps", rest: 90,
    kit: ["barbell"], film: true,
    muscles: { main: ["upperback", "lats"], help: ["biceps", "reardelts", "lowerback", "forearms"] },
    type: "pull", level: "intermediate", easyOn: [], loads: ["lowerback"], easier: ["csrow"],
    key: "Flat back; pull to your lower ribs",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lift the bar off the rack, or from the floor as you would a deadlift",
      "Feet hip-width apart, hands just wider than your hips, palms facing you",
      "Bend your knees a little and hinge forward from your hips",
      ["Look at the floor just ahead of your feet", "that keeps your head in line with your back"],
      "Breathe in and brace your stomach",
    ],
    move: [
      "Breathe out and pull, elbows going back toward your hips",
      "Breathe in and lower the bar slowly until your arms are straight",
    ],
    feel: [
      "Around and between your shoulder blades, and your biceps",
    ],
    watch: [
      ["Standing up more as you pull", "hold your lean and use a lighter weight"],
      ["Throwing the weight up", "use a weight you can move smoothly"],
    ],
    stop: "If your lower back aches, don't lean as far forward.",
    videos: [
      { id: "rqTOAM8WoeM", start: 0.5, end: 35.5, voice: true,
        sync: { setup: [0.5, 23.6], reps: [19.2, 34.4], at: { setup: [0.5, null, null, null, null], move: [[19.6, 24.1, 27.4, 30.7], [22.2, 25.7, 28.9]] } } }
    ]
  },

  // ---------- Gap fillers (batch 3) ----------
  tablerow: {
    name: "Table Row", sets: 3, reps: "8–10", unit: "reps", rest: 60,
    kit: ["table"], film: true,
    muscles: { main: ["upperback", "lats"], help: ["biceps", "reardelts", "abs"] },
    type: "pull", level: "beginner", easyOn: [], loads: [],
    key: "Body straight; pull your chest to the table",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Use a heavy, solid table", "a light one can tip over onto you as you pull"],
      "Lie on your back under it, your chest below the edge",
      "Grip the edge, hands about shoulder-width apart, arms straight",
      ["Bend your knees and put your feet flat", "it's easier; straight legs make it harder"],
      ["Brace your stomach and squeeze your glutes", "that holds your hips up"],
    ],
    move: [
      "Breathe out and pull, driving your elbows down toward the floor",
      "Squeeze your shoulder blades together at the top",
      "Breathe in and lower slowly until your arms are straight",
    ],
    feel: [
      "Feel it across your upper back, the sides of your back and your biceps",
    ],
    watch: [
      ["Your hips sagging toward the floor", "squeeze your glutes, or bend your knees more"],
      ["Reaching your chin up to the table", "keep your head in line with your body"],
    ],
    stop: "Only use a table that can't tip or slide. If your shoulders hurt, bend your knees more.",
    videos: [
      { id: "DfVqXebqoaw", start: 4, end: 35, voice: true,
        sync: { setup: [4, 26.3], reps: [21.5, 32.7], at: { setup: [4, null, null, null, null], move: [[22.1, 24.4, 27.9], [22.8, 24.8, 28.5], [23.1, 25.2, 29.1]] } } }
    ]
  },
  lowjacks: {
    name: "Low-Impact Jacks", sets: 3, time: 30, moving: true, rest: 30, getIn: 5,
    kit: [], film: true,
    muscles: { main: ["calves", "delts"], help: ["quads", "glutes"] },
    type: "cardio", level: "beginner", easyOn: [], loads: [],
    key: "Keep moving at a pace you can talk through",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Clear some space around you",
      "Stand tall with your feet together, hands on your hips",
      "Brace your stomach",
    ],
    move: [
      "Step one foot out to the side",
      "At the same time, reach the opposite arm up and over your head",
      "Step back in, lower the arm, and switch sides",
      ["Step rather than jump", "it's gentler on your joints"],
    ],
    feel: [
      "Feel your heart rate and breathing pick up",
    ],
    watch: [
      ["Arching your lower back as your arm goes up", "keep your stomach braced"],
      ["Rushing and getting sloppy", "keep a steady rhythm you can hold"],
    ],
    stop: "If you feel dizzy or can't catch your breath, slow down or rest.",
    videos: [
      { id: "0N6_Pqk5DPI", start: 5, end: 19,
        sync: { reps: [5.1, 18.5], go: 7.4 } }
    ]
  },
  curlup: {
    name: "McGill Curl-Up", sets: 3, reps: "6", unit: "reps each side", rest: 30,
    kit: [], film: true,
    muscles: { main: ["abs"], help: ["obliques"] },
    type: "core", level: "beginner", easyOn: ["lowerback"], loads: [],
    key: "Lift only your head and shoulders",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your back, one knee bent with the foot flat, the other leg straight",
      ["Slide your hands under your lower back", "they keep its natural curve"],
      ["Brace your stomach", "that works the muscles at your sides too"],
    ],
    move: [
      ["Curl up until your shoulder blades just leave the floor", "any higher stresses the discs in your spine"],
      "Keep your head in line with your shoulders, moving as one piece",
      ["Hold for about eight seconds, breathing normally", "short holds build endurance without cramps"],
      "Lower, rest a moment, and go again",
    ],
    rep: "Do the reps for one side, then bend the other knee instead",
    feel: [
      "Feel it in the muscles down the front of your stomach",
    ],
    watch: [
      ["Pushing up with your elbows", "let your stomach do the lifting"],
      ["Pressing your back flat into your hands", "keep its natural curve"],
    ],
    stop: "Don't curl up any higher. If your neck strains, keep your head in line with your shoulders.",
    videos: [
      { id: "h1qxPsQORW4", start: 5.5, end: 27.5, voice: true,
        sync: { setup: [5.5, 20.9], reps: [13.8, 26.8], at: { setup: [5.5, null, null], move: [[14.5, 22], [16.9], [15.3], [20.9, 23.1]], rep: [[13.8, 21.6]] } } }
    ]
  },
  // ---------- Injury prevention for field sports ----------
  nordic: {
    name: "Nordic Hamstring Curl", sets: 1, reps: "5", unit: "reps", rest: 90,
    kit: ["anchor", "cushion"], film: true,
    muscles: { main: ["hams"], help: ["glutes", "calves"] },
    type: "hinge", level: "intermediate", easyOn: [], loads: ["knees"],
    key: "Lower as slowly as you can",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      ["Kneel on a cushion", "it's for your knees' comfort"],
      "A partner holds your lower legs down, leaning their weight on them",
      "Without a partner, fix your ankles under something heavy and padded",
      ["Hold a straight line from your knees to your head", "bending at the hips takes work off your hamstrings"],
      "Hands in front of your chest, ready to catch yourself",
    ],
    move: [
      "Lean forward from your knees, resisting the fall with your hamstrings",
      "When you can't hold it any longer, catch yourself on your hands",
      ["Push off with your hands to come back up", "that keeps the way up light"],
    ],
    feel: ["Feel the backs of your thighs working hard, and your core holding you straight"],
    watch: [
      ["Bending at the hips", "stay straight from your knees to your head"],
    ],
    stop: "Stop if you feel a sharp pull or a cramp at the back of your thigh.",
    videos: [
      { id: "qPRZcNx_C0A", start: 3, end: 27,
        sync: { reps: [3.3, 26.4], at: { move: [[3.9, 10, 16.2, 21], [5.3, 11.7, 18.2, 22.5], [6.7, 13.1, 23.6]] } } }
    ]
  },
  copenhagen: {
    name: "Copenhagen Plank", sets: 2, time: 20, perSide: true, rest: 45, getIn: 15, swap: 12,
    kit: ["chair"], film: true,
    muscles: { main: ["adductors"], help: ["obliques", "abs", "delts"] },
    type: "core", level: "intermediate", easyOn: [], loads: ["shoulders", "knees"],
    key: "Hips up; a straight line from knee to shoulder",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Lie on your side next to a bench, propped on your forearm, elbow under your shoulder",
      "Rest the inside of your top knee on the bench, on a folded towel if it's hard",
      "Rest your top arm along your body",
    ],
    move: [
      ["Press your top knee down into the bench to lift your hips", "that works the inside of your thigh"],
      "Lift your bottom leg up to meet the bench, slowly and under control",
      ["To make it easier, leave your bottom knee on the floor", "it takes some of your weight"],
      ["Breathe steadily as you hold", "holding your breath makes your core less steady"],
      "At the end, lower your hips slowly, then turn over for the other leg",
    ],
    feel: ["Feel it along the inside of your top thigh, with your core and shoulder working too"],
    watch: [
      ["Hips rolling forward", "keep them stacked, one over the other"],
      ["Your upper shoulder rolling in", "lift your chest and draw your shoulders back"],
    ],
    stop: "If you feel pain in the groin or on the inside of the knee, lower down and rest.",
    videos: [
      { id: "5Z9W6DgxK50", end: 21.4, voice: true }
    ]
  },
  legcurl: {
    name: "Seated Leg Curl", sets: 3, reps: "10–12", unit: "reps", rest: 60,
    kit: ["legcurl"], film: true,
    muscles: { main: ["hams"], help: ["calves"] },
    type: "legs", level: "beginner", easyOn: [], loads: [],
    key: "Slow on the way back up",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Move the seat so your knees line up with the point the machine's arm turns on",
      "Set the leg pad so it sits just above your ankles",
      ["Put the pin fully in at a light weight", "a half-in pin can let the weights drop"],
      ["Lower the thigh pad until it's snug", "that stops your thighs lifting as you curl"],
    ],
    move: [
      "Hold the handles and breathe out as you curl your heels down and back under the seat",
      "Pause there for a moment",
      ["Breathe in and let your legs rise until almost straight", "so your knees don't overstraighten"],
      ["Keep your feet relaxed", "pulling your toes up brings your calves in"],
    ],
    feel: [
      ["The backs of your thighs", "sitting stretches them, which grows them more than lying down"],
    ],
    watch: [
      ["Your hips or back moving as you curl", "make the thigh pad snug and use less weight"],
      ["Legs turning out", "keep your knees and feet pointing forward"],
    ],
    stop: "If the back of your knee hurts, use a lighter weight and a smaller range.",
    videos: [
      { id: "s_S60gTMTl8", start: 6, end: 73.5, voice: true,
        sync: { setup: [8.4, 47.4], reps: [48.2, 57.2], at: { setup: [8.4, null, 19.8, null], move: [[49.3], [51.6], [53, 53.4], [48.4]] } } },
      { id: "3tcjzbziRk0", label: "Alternate", start: 18, end: 45.5, voice: true,
        sync: { reps: [25.1, 43], at: { move: [[26.2, 33.2, 38.1], [27.7, 34.7, 39.7], [28.8, 35.8], [25.4, 30, 33]] } } }
    ]
  },
  legext: {
    name: "Leg Extension", sets: 3, reps: "10–12", unit: "reps", rest: 60,
    kit: ["legext"], film: true,
    muscles: { main: ["quads"], help: [] },
    type: "legs", level: "beginner", easyOn: [], loads: ["knees"],
    key: "Lift and lower slowly, no swinging",
    // sources for every reason and mistake: docs/sources.md
    setup: [
      "Move the back pad so your knees line up with the point the machine's arm turns on",
      "Set the shin pad just above your ankles",
      ["Hold the handles at your sides", "they keep you firmly in the seat"],
      ["Keep your kneecaps facing the ceiling", "that's kinder to the knee and works your thighs better"],
    ],
    move: [
      "Breathe out and straighten your legs to lift the pad",
      "Squeeze your thighs for a moment at the top",
      "Breathe in and lower the pad",
      "Stop just before the weights touch",
    ],
    feel: [
      ["The front of your thighs", "those muscles straighten your knee"],
    ],
    watch: [
      ["Legs turning out", "keep your kneecaps facing the ceiling"],
      ["Struggling to straighten your legs", "drop the weight"],
    ],
    stop: "If your kneecaps hurt, use a lighter weight and stop short of straightening your legs fully.",
    videos: [
      { id: "EAR4tit2Dac", start: 4, end: 33,
        sync: { setup: [11.6, 27.9], reps: [18.9, 31.4], at: { setup: [11.6, null, null, null], move: [[19, 22, 25.1, 28.2], [19.9, 22.8, 25.9, 28.9], [20.7, 23.8, 26.7, 29.8], [21.1, 24.3, 27.2]] } } }
    ]
  }
};

// The optional warm-up before every session, and the cool-down stretches after it
// (one round each side, short rests; stretches the day already has are left out).
// Both are ordered by position so nobody gets up and down: the warm-up goes from the floor to
// standing, gentle to dynamic; the cool-down from standing to lying down. Nothing in them is awkward to
// set up at home or in a gym (the reason, and what was weighed: docs/decisions.md, Day screen).
const WARMUP = ["catcow", "threadneedle", "hip9090", "armcircles", "revlungetwist"];
const COOLDOWN = ["crossbody", "calfstretch", "couch", "pigeon", "lyinghamstring"];

// Activity days: cardio or sport done on your own, with the warm-up before and the stretches after.
// No demo video; the day screen shows the activity and a tip.
const ACTIVITIES = {
  walk:  { name: "Brisk walk", tip: "Walk fast enough that you can talk, but not sing." },
  run:   { name: "Run", tip: "Easy pace: you should be able to speak in short sentences." },
  cycle: { name: "Cycle", tip: "Steady pace, outdoors or on a bike at the gym." },
  swim:  { name: "Swim", tip: "Steady laps with short breaks when you need them." },
  hike:  { name: "Hike", tip: "Take the hills slowly and keep a steady breath." },
  sport: { name: "Sport", tip: "Play as usual. Warm up before you start and stretch afterwards." },
  class: { name: "Fitness class", tip: "Any class you enjoy: dance, spin, aerobics, a sports session." },
};

// An exercise as done with demo `vi`. A demo can be a different variant of the exercise
// (figure-4 instead of pigeon) with its own name, Focus, description and safety note; otherwise
// it shows the same movement and the exercise's own text applies.
function variant(key, vi = 0) {
  const ex = EX[key], v = ex.videos[vi] || {};
  return { name: v.name || ex.name, key: v.key || ex.key, stop: v.stop || ex.stop,
    muscles: v.muscles || ex.muscles, level: v.level || ex.level, easyOn: v.easyOn || ex.easyOn, loads: v.loads || ex.loads,
    kit: v.kit || ex.kit, kitOptional: v.kitOptional || ex.kitOptional || [], kitNote: v.kitNote ?? ex.kitNote,
    getIn: v.getIn || ex.getIn, swap: v.swap || ex.swap,
    spoken: v.name ? speakable(v.name) : SPOKEN_NAMES[key] || ex.name };
}
// A demo that changes what's said about the exercise: its name, Focus or any part of the description
const isVariant = (v) => ["name", "key", "setup", "move", "rep", "feel", "watch", "stop", "kit"].some((f) => v[f]);

/* An exercise's description, as the player shows it and the coach says it (design/follow-along.md):
     setup  where everything goes             move   what moves, from where to where, how fast
     rep    what counts as one rep (a line; only where it isn't obvious)
     feel   where you should feel it          watch  the common mistakes, each [mistake, fix]
     focus  the one thing (the exercise's `key`)   stop   when to back off
   A line is [instruction, reason], shown with the reason quieter and spoken as one sentence
   ("Left hand under your shoulder: that keeps your back level."), or plain text where there's no
   reason worth giving. Every reason and mistake comes from a source (docs/sources.md).
   A variant demo that shows a different movement writes its own description on its video (its `move`
   and whichever other parts it needs); one that only sets up differently gives just its `setup`. */
function describe(key, vi = 0) {
  const ex = EX[key], v = ex.videos[vi] || {}, vr = variant(key, vi), part = (f) => (v.move ? v[f] : v[f] || ex[f]);
  return { setup: part("setup") || [], move: part("move"), rep: part("rep") || null, feel: part("feel") || [],
    watch: part("watch") || [], focus: vr.key, stop: vr.stop };
}
/* A demo's `sync` marks keep its picture and the coach together (Video.shows in app.js), in seconds of the video:
     setup  [from, to] getting into position (left out when the demo doesn't show it). A short one may run on into the
            reps, so that it doesn't loop under the coach; its first line then needs its moment (at.setup)
     reps   [from, to] clean reps, starting and ending in the same position; what loops once the coach is quiet.
            It ends at least half a second before the demo does
     at     setup (optional): the second a set-up line starts from, or null to play on; the set-up then loops back to it.
            { move, rep }: for each line, the moments that show it, one or more, each about half a second before the
            movement it names. The coach waits for the next one, so mark several reps where there are several, but not one so late that
            the line runs over the loop when an earlier one is within reach
   A timed exercise (a hold, a stretch) runs on a clock, so its coach never waits and its lines have no moments:
     reps   the hold itself, as long a part as the demo has: nobody getting in or out of it
     go     the second to be at when the hold starts: about three seconds before the movement its first line names. At
            the end of Up next, of a change of sides and of a rest, the picture plays from the set-up (without one, from
            the start of `reps`) so that it gets there with "Go." and carries on into the hold. 1 to 10 s after that start
     setup  as above, but it runs on into the hold, so only the end of the hold makes it loop
   A demo that is nothing but the hold needs no marks: it loops whole */
// A line's two halves: what to do (or the mistake), and the reason (or the fix)
const lineParts = (l) => (Array.isArray(l) ? l : [l, ""]);

// A demo's stamp: a hash of everything we say about what it shows (name, kit, the description, Focus,
// safety line) and which part of it plays (id, start, end, sync). tests/e2e/demo-text.mjs puts a demo's frames
// beside its text and records the stamp once someone has compared them (tests/demo-stamps.json);
// the self-test fails when a stamped demo's text or trim changes without a new stamp.
function demoStamp(key, vi = 0) {
  const v = EX[key].videos[vi], vr = variant(key, vi), d = describe(key, vi);
  return clipId(JSON.stringify([v.id, v.start ?? 0, v.end ?? null, vr.name, kitText(key, vi), vr.kitNote ?? null,
    d.setup, d.move, d.rep, d.feel, d.watch, d.focus, d.stop, ...(v.sync ? [v.sync] : [])]));
}

// Movement patterns, so a week can be balanced (names as the AI prompt shows them)
const TYPES = {
  squat: "squat", hinge: "hinge", lunge: "lunge / single leg", push: "push (forward)", pushup: "push (overhead)",
  pull: "pull (rowing)", pullup: "pull (overhead)", core: "core", carry: "carry", calves: "calves and shins",
  arms: "arms", legs: "legs (machine)", cardio: "cardio (low impact)", mobility: "mobility", stretch: "stretch",
};
// Kinds of kit, for the Exercises filter. Choosing one also shows everything that needs less:
// bodyweight moves go with any kit, and a gym has it all.
const GEAR = {
  bodyweight: { name: "Bodyweight", with: ["bodyweight"] },
  bands: { name: "Bands", with: ["bodyweight", "bands"] },
  dumbbells: { name: "Dumbbells", with: ["bodyweight", "dumbbells"] },
  gym: { name: "Gym", with: ["bodyweight", "bands", "dumbbells", "gym"] },
};
// What an exercise can need, as said in a sentence ("You'll need dumbbells and an adjustable bench").
// gear: its kind for the Exercises filter (GEAR; bodyweight when not given). by: kit that does the
// job too, so a day that has an adjustable bench doesn't also list "a bench or sturdy chair".
const KIT = {
  dumbbells: { name: "dumbbells", gear: "dumbbells" },
  dumbbell: { name: "a dumbbell", gear: "dumbbells", by: ["dumbbells"] },
  adjbench: { name: "an adjustable bench" },
  bench: { name: "a bench", by: ["adjbench"] },
  chair: { name: "a bench or sturdy chair", by: ["bench", "adjbench"] },
  ledge: { name: "a bench or sturdy table", by: ["bench", "adjbench", "table"] },
  box: { name: "a step or sturdy bench", by: ["step", "bench", "adjbench"] },
  step: { name: "a step" },
  table: { name: "a sturdy table" },
  wall: { name: "a wall" },
  couch: { name: "a couch or wall", by: ["wall", "bench", "adjbench"] },
  doorway: { name: "a doorway" },
  cushion: { name: "a cushion" },
  towel: { name: "a small towel" },
  space: { name: "room to walk" },
  anchor: { name: "a partner or heavy anchor for your ankles" },
  band: { name: "a resistance band", gear: "bands" },
  door: { name: "a door with a door anchor", gear: "bands" },
  barbell: { name: "a barbell with plates", gear: "gym" },
  rack: { name: "a rack", gear: "gym" },
  legpress: { name: "a leg press machine", gear: "gym" },
  latpulldown: { name: "a lat pulldown machine", gear: "gym" },
  cablerow: { name: "a cable row machine", gear: "gym" },
  chestpress: { name: "a chest press machine", gear: "gym" },
  legcurl: { name: "a leg curl machine", gear: "gym" },
  legext: { name: "a leg extension machine", gear: "gym" },
};
// "a, b and c"
const listText = (items) => (items.length > 1 ? `${items.slice(0, -1).join(", ")} and ${items.at(-1)}` : items[0] || "");
// What a list of exercises needs: { need, optional } (KIT keys, in KIT's order), each without what the
// other kit already covers; `have` (KIT keys) is left out too (the cool-down lists only what it adds).
// entries: [{ key, vi? }]
function kitFor(entries, have = []) {
  const need = new Set(), optional = new Set();
  for (const { key, vi } of entries) { const v = variant(key, vi); v.kit.forEach((k) => need.add(k)); v.kitOptional.forEach((k) => optional.add(k)); }
  const all = new Set([...need, ...have]), covered = (k) => have.includes(k) || (KIT[k].by || []).some((b) => all.has(b));
  return { need: Object.keys(KIT).filter((k) => need.has(k) && !covered(k)),
    optional: Object.keys(KIT).filter((k) => optional.has(k) && !all.has(k) && !covered(k)) };
}
// An exercise's equipment as one line: "Dumbbells and an adjustable bench", "No equipment",
// "A bench or sturdy chair, dumbbells optional". short (for the AI prompt): "dumbbells, adjustable bench"
function kitText(key, vi, short = false) {
  const { need, optional } = kitFor([{ key, vi }]);
  const list = (ks) => (short ? ks.map((k) => KIT[k].name.replace(/^an? /, "")).join(", ") : listText(ks.map((k) => KIT[k].name)));
  const t = [need.length ? list(need) : optional.length ? "" : short ? "no kit" : "no equipment", optional.length ? `${list(optional)} optional` : ""].filter(Boolean).join(", ");
  return short ? t : t[0].toUpperCase() + t.slice(1);
}
// The kinds of kit an exercise takes (GEAR), over all its demos: the Exercises filter
function gearOf(key) {
  const kinds = new Set(EX[key].videos.flatMap((_, vi) => {
    const g = variant(key, vi).kit.map((k) => KIT[k].gear).filter(Boolean);
    return g.length ? g : ["bodyweight"];
  }));
  return Object.keys(GEAR).filter((g) => kinds.has(g));
}
// Body areas, for grouping and filtering exercises by what they mainly work
const AREAS = {   // alphabetical: the order of the Exercises tab's chips and groups
  arms: { name: "Arms", muscles: ["biceps", "triceps", "forearms"] },
  back: { name: "Back", muscles: ["lats", "upperback", "lowerback", "traps"] },
  chest: { name: "Chest", muscles: ["chest"] },
  core: { name: "Core", muscles: ["abs", "obliques"] },
  legs: { name: "Legs", muscles: ["quads", "glutes", "hams", "adductors", "calves", "shins", "hipflexors"] },
  shoulders: { name: "Shoulders", muscles: ["delts", "reardelts"] },
};
// The areas an exercise mainly works, its first main muscle's area first (where it's listed)
const areasOf = (key) => {
  const main = EX[key].muscles.main, first = Object.keys(AREAS).find((a) => AREAS[a].muscles.includes(main[0]));
  return [first, ...Object.keys(AREAS).filter((a) => a !== first && main.some((m) => AREAS[a].muscles.includes(m)))];
};

// Joints an exercise can be easy on or load
const JOINTS = { shoulders: "shoulders", elbows: "elbows", wrists: "wrists", lowerback: "lower back", hips: "hips", knees: "knees", ankles: "ankles" };

// The muscles the figures can highlight (figures/*.json), with the names shown on screen: the real
// ones people hear in a gym, so seeing them next to the highlighted body part teaches them
const MUSCLES = {
  traps: "Traps", delts: "Delts", reardelts: "Rear delts", chest: "Chest", upperback: "Upper back",
  lats: "Lats", lowerback: "Lower back", biceps: "Biceps", triceps: "Triceps", forearms: "Forearms",
  abs: "Abs", obliques: "Obliques", glutes: "Glutes", hipflexors: "Hip flexors", adductors: "Adductors",
  quads: "Quads", hams: "Hamstrings", calves: "Calves", shins: "Shins",
};
// A list of equal parts, not a sentence: ["hams", "glutes"] → "Hamstrings, Glutes" (or with sep " · ")
const muscleList = (keys, sep = ", ") => keys.map((k) => MUSCLES[k]).join(sep);
