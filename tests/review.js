/* Opens one screen, as a person would see it, for review screenshots (tests/e2e/review.mjs).
   Loaded only with index.html?review=<screen>; nothing is saved while reviewing.

     home          the home screen (top)          day[:i]       day i of the plan (top)
     home-end      the home screen, scrolled down day-end[:i]   day i, scrolled down
     create        "Create your own plan"         next[:i]      "Up next" before day i's first exercise
     exercises     the Exercises tab              player[:i]    day i's first exercise playing
     plans         the Plans tab                  hold[:i]      day i's first stretch hold (cool-down included)
     plan:id       one ready-made plan's preview  finish[:i]    "Workout complete" for day i
     model:key     the exercise playing with the drawn model as its demo (staging and this Mac only; the first day
                   of your plan, else of a ready-made plan, that has it)
   Add a plan link after "#" to review someone else's plan, or a broken one for "This link needs a fix".
*/
(() => {
  const [screen, arg] = (QUERY.get("review") || "home").split(":");
  const day = () => Plans.current.days[+(arg || 0)];
  const end = () => setTimeout(() => window.scrollTo(0, document.documentElement.scrollHeight), 50);
  const screens = {
    home() {},
    "home-end": end,
    day() { UI.openDay(day()); },
    "day-end"() { UI.openDay(day()); end(); },
    create() { UI.create(false); },
    exercises() { UI.tab("exercises"); },
    plans() { UI.tab("plans"); },
    plan() { UI.planView(arg || "gym-first"); },
    next(cool = false) { UI.openDay(day()); Workout.start({ warm: false, cool, label: `${DAY_NAMES[day().d]} · ${day().name}` }); },
    player() { screens.next(); Workout.go(1); },
    hold() { screens.next(true); Workout.go(Workout.steps.findIndex((st) => st.type === "work" && st.dose.time)); },
    finish() { screens.next(); Workout.finish(); },
    model() {
      const has = (p) => p.days.findIndex((d) => d.items.some((x) => x.key === arg));
      if (has(Plans.current) < 0) { const p = PROGRAMS.find((p) => has(parsePlan(p.link).plan) >= 0); if (p) Plans.open(p.link); }
      const d = Plans.current.days[has(Plans.current)];
      UI.openDay(d); Workout.start({ warm: false, cool: false, label: `${DAY_NAMES[d.d]} · ${d.name}` });
      Workout.go(Workout.steps.findIndex((st) => st.type === "work" && st.key === arg));
      Video.choose(Video.list.findIndex((v) => v.model));
    },
  };
  if ($("fix").hidden) (screens[screen] || screens.home)();   // a broken link already shows its own screen
  document.documentElement.dataset.review = "ready";
})();
