// node design/anatomy/tools/timeline.mjs <absolute path of a tree, e.g. design/anatomy>: each exercise's loop, summarised: when the set-up holds, the rep's ends, the close view's reveal
const dir = process.argv[2];
globalThis.window = globalThis; await import("file://" + dir + "/../../library.js").catch(() => {});
const { EXERCISES } = await import(dir + "/exercises.mjs");
const { prepareTeach, teachAt, teachLength, setupLength } = await import(dir + "/teach.mjs");
for (const ex0 of EXERCISES) {
  const V = ex0.view; if (!V) continue;
  const still = V.loop === "still" || V.loop === "hold", ex = still ? { ...ex0, loop: V.loop } : ex0;
  const W = 450, H = 280, w0 = Math.round(W * (V.split || 1));
  let sc;
  try { sc = prepareTeach(ex, { W, H, k: 1, option: "raised", ...(still ? { rep: { ...V.whole, w: w0 }, setup: V.setup } : {}) }); } catch (e) { console.log(ex0.id, "ERR", e.message); continue; }
  const L = teachLength(ex), segs = []; let last = null;
  for (let t = 0; t < L; t += 0.05) { const m = teachAt(sc, t); const k = [m.shot, m.rep ?? "", (m.reveal ?? 0) >= 1 ? "in" : (m.reveal ?? 0) > 0 ? "turn" : ""].join("|"); if (k !== last) { segs.push([+t.toFixed(2), k]); last = k; } }
  let lo = { u: 9 }, hi = { u: -9 }; for (let t = 0; t < L; t += 0.05) { const m = teachAt(sc, t); if (m.u < lo.u) lo = { u: m.u, t }; if (m.u > hi.u) hi = { u: m.u, t }; }
  console.log(ex0.id, V.loop, "len", L.toFixed(2), "setup", setupLength(ex).toFixed(2), "u min", lo.u.toFixed(2), "@", lo.t.toFixed(2), "u max", hi.u.toFixed(2), "@", hi.t.toFixed(2));
  console.log("   ", segs.map(([t, k]) => t + ":" + k).join("  "));
}
