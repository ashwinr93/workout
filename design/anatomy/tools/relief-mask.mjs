// The muscles' relief (relief-<shape>.mjs, tools/relief.mjs) kept on some parts of the body only: each skin vertex's relief
// is scaled by the share of its skinning weights on the parts named, so it fades out over the weights' own blend at the
// joints and never steps. For the fit body's "trained" look (options/fit-body.html): the relief on the trunk (the chest and
// the stomach), none on the arms and legs, whose relief read as lumps and stripes at the player's size.
//   node design/anatomy/tools/relief-mask.mjs <relief-<shape>.mjs> <person-body-<shape>.mjs> <body.mjs> <part,part,...> > out.mjs
// The parts are body.mjs's influence names (thorax, lumbar, pelvis, humerusR, ...). Writes the same format as relief.mjs.
import { pathToFileURL } from "node:url";
import path from "node:path";
const [reliefFile, bodyFile, meshFile, partList] = process.argv.slice(2);
const load = (f) => import(pathToFileURL(path.resolve(f)).href);
const { RELIEF } = await load(reliefFile), { PERSON_BODY } = await load(bodyFile), { BODY_MESH } = await load(meshFile);
const keep = new Set(partList.split(",")), names = BODY_MESH.influences;
if (PERSON_BODY.influences.join() !== names.join()) throw new Error(bodyFile + ": its influences are not " + meshFile + "'s");
for (const p of keep) if (!names.includes(p)) throw new Error("no part " + p);
const bytes = (s) => Buffer.from(s, "base64");
const D = PERSON_BODY.body, inf = bytes(D.inf), wt = bytes(D.wt), d = new Int8Array(bytes(RELIEF.data)), N = D.vertices;
if (d.length !== N) throw new Error(`the relief has ${d.length} vertices, the body ${N}`);
let kept = 0, cut = 0;
for (let v = 0; v < N; v++) {
  let all = 0, on = 0;
  for (let j = 0; j < 4; j++) { const w = wt[4 * v + j]; all += w; if (keep.has(names[inf[4 * v + j]])) on += w; }
  const share = all ? on / all : 0, was = d[v];
  d[v] = Math.round(was * share);
  if (was) (share > 0.5 ? kept++ : cut++);
}
console.error(`relief kept on ${[...keep].join(", ")}: ${kept} vertices with relief mostly kept, ${cut} mostly cut`);
const src = (await import("node:fs")).readFileSync(reliefFile, "utf8");
const head = src.slice(0, src.indexOf("export const RELIEF")).replace(/\n$/, "");
console.log(`${head}\n// Masked by tools/relief-mask.mjs to the parts ${[...keep].join(", ")} (each vertex by its skinning weights' share on them).`);
console.log(`export const RELIEF = ${JSON.stringify({ ...RELIEF, parts: [...keep], data: Buffer.from(d.buffer).toString("base64") })};`);
