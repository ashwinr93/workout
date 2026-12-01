# The model's body, milestone by milestone

Stills for telling the story of the anatomy prototype (`../index.html`, "How it got here"). Each body is drawn by the code
of the commit named, served from an export of that commit's files (`git archive`), not from today's code:

- standing: three-quarter from the front (yaw −50°, pitch 6°), 600×800
- the row: the top of the first pull in the teaching loop, seen from the current model's rep camera (40° above, turned 17°), 800×500

| Files | Date | Commit | What |
|---|---|---|---|
| `01-prototype-rep.jpg` | 2026-11-29 | 3bdff9a | The first prototype: the SVG drawing, option A (the anatomy plate). It drew only the two exercises, so there is no standing still. |
| `02-grey-*.jpg` | 2026-11-30 | 2dc1396 | The grey mannequin: MakeHuman's base mesh as stage 3 fitted it |
| `03-athletic-*.jpg` | 2026-11-30 | 2dc1396 | The first real body: MakeHuman's young man at half muscle, skin, face, shorts (stage 6, option 1) |
| `04-muscular-*.jpg` | 2026-11-30 | 2dc1396 | The same man at full muscle (stage 6, option 2) |
| `05-scan-*.jpg` | 2026-11-30 | 2dc1396 | MakeHuman's mesh on the scanned BodyParts3D man's skin (stage 6, option 3) |
| `06-regular-*.jpg` | 2026-11-30 | 746f16e | A: trains regularly (stage 6, round two) |
| `07-built-*.jpg` | 2026-11-30 | 746f16e | B: clearly built (stage 6, round two) |
| `08-eased-*.jpg` | 2026-12-01 | d44e490 | B with the chest at half: the model's body (stage 6, round three) |
| `09-head-*.jpg` | 2026-12-01 | 11d1698 | The head and the shadow (stage 7, option 1) |
| `10-skin-*.jpg` | 2026-12-01 | 11d1698 | The whole mesh and a photographic skin (stage 7, option 2) |
| `11-today-*.jpg` | 2026-12-01 | c397ac3 | Average shoulders, one skin tone, the shoulder blade turning with the arm |
| `12-look-*.jpg` | 2026-12-01 | dcbeb25 | The look picked from stage 8 (light and skin, the muscle shape at half, no outline round the skin) |
| `13-picked-*.jpg` | 2026-12-01 | 78acf4b | Today: B, the whole body measured against ANSUR II, the leaner fit (stage 9, the owner's pick) |
| `lineup-standing.jpg`, `lineup-rep.jpg` | | | Every still above side by side, in order |

Made by a script outside the repository (in the session's scratchpad); to add a milestone, draw it the same way from its
commit at the same two cameras and sizes.
