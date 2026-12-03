// Route B: the whole body mesh of a person-body module (corner, uv, ib, rest positions) as raw files, for
// tools/bake-normals.py, which runs in Blender's Python and cannot import the module itself.
//   node design/anatomy/tools/dump-body.mjs <person-body-fittedLean.mjs (absolute path)> <out dir>
// Writes <out dir>/body.rest (f32 x3), body.uv (f32 x2), body.corner (u32) and body.ib (u32).
import { writeFileSync, mkdirSync } from "node:fs";
const [mod, out] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const { PERSON_BODY } = await import(mod);
const bytes = (s) => Buffer.from(s, "base64"), u16 = (s) => { const b = bytes(s); return new Uint16Array(b.buffer, b.byteOffset, b.length / 2); };
const D = PERSON_BODY.body, q = u16(D.pos), N = D.vertices, REST = new Float32Array(N * 3);
for (let i = 0; i < N * 3; i++) REST[i] = D.lo[i % 3] + q[i] * D.step[i % 3];
const uv = Float32Array.from(u16(D.uv), (x) => x / 65535), corner = Uint32Array.from(u16(D.corner)), ib = Uint32Array.from(u16(D.idx));
for (const [n, a] of Object.entries({ rest: REST, uv, corner, ib })) writeFileSync(`${out}/body.${n}`, Buffer.from(a.buffer));
console.log(JSON.stringify({ vertices: N, corners: corner.length, triangles: ib.length / 3 }));
