# The studio figure (trial, 2026-12-27; the owner has not picked it yet)

A review of the 3D body asked for by the owner ("i still feel the body looks weird"). Instead of drawing a coarse body live on the phone, this films a detailed one offline in Blender and would play in the app as a short muted video.

- **Body:** Blender Studio's realistic man (CC0, already in `../anatomy/sources/blender/bundle/`), never bent to fit a skeleton. The realistic woman is the same mesh point for point, so his rig, muscle map and poses carry over (`BODY=woman`).
- **Poses:** joint rotations from the existing exercises (`data/frames.json`, written by `t/export.mjs` from staging's `design/scan-body`; rerunning it needs that folder's path). Hands, weights, bench and feet are placed in `t/pose.py`.
- **Muscles:** `t/reg.py` lays his surface over BodyParts3D's own skin; `t/labels.py` reads which muscle lies under each point (45 groups); `t/fields.py` smooths the outlines and works out the fibre direction (approximate, by rule per muscle, not measured).

Run one Blender at a time (copies started together clash over the graphics cache). In order, each under a minute: `t/b.sh t/reg.py`, `t/b.sh t/labels.py`, `python3 t/fields.py`, `BODY=woman t/b.sh t/w2m.py`. Then:

- a still: `t/b.sh t/render.py g:0,r:6,sf:40` → `out/` (view:step; views in `CAMS`; `PX=1130` for full size, `LOOK=skin`, `BODY=woman`)
- a rep: `PX=1130 t/b.sh t/render.py film,g,0,40,61,0,1`, then `python3 t/film.py out/film-m-g page/squat.mp4`

**Body against backdrop** (owner, 2026-12-27: likes the grey look, but the body is "almost the same colour as the background"): options in `page/tone-options.jpg`, awaiting their pick; recommended is C, a mid-grey body on near-black: `BASE='#8d939a' GROOVE='#3b4148' IRON='#30363d' PAD='#3a4149' RIM=.35` for `render.py`, `TONE=night` for `film.py`. The backdrop (`t/backdrop.py`) is laid in afterwards, so it changes without a new render.

`page/` is the comparison page shown to the owner.

`t/hard.py` is a stress test: arms overhead and a fully bent knee. The skin holds in both; the kneeling pose itself is rough.

**Not done:** bones and joints, other exercises, floor work, playing in the app or on the TV. The lower back is a drawn strip (the real muscle lies under a sheath). BodyParts3D's files are share-alike (CC BY-SA 2.1 JP): credit and label anything made from them.
