// For tools/fade-normals.py (the scan man's bent shoulder, O4/O6): the whole mesh's texture layout as JSON.
//   node design/anatomy/tools/dumpuv.mjs <absolute tree path> <uv.json>
// dump the whole mesh's texture layout: uv per corner, triangles as corners, corner -> vertex
import { writeFileSync } from "node:fs";
globalThis.window = globalThis;
const dir = process.argv[2];
const { unpackMesh } = await import("file://" + dir + "/person.mjs");
const { PERSON_BODY } = await import("file://" + dir + "/person-body-fittedLean.mjs");
const M = unpackMesh(PERSON_BODY.body);
writeFileSync(process.argv[3], JSON.stringify({ uv: Array.from(M.uv), ib: Array.from(M.ib), corner: Array.from(M.corner) }));
