#!/usr/bin/env python3
"""The two pictures of each of our own lessons.

films/<key>/first.jpg: the lesson's first frame, which the app shows while the film is still on its way.
films/<key>/thumb.jpg: the small picture for the exercise rows. One moment of the loop, cut square and close around the person. AT says which: the pose people know the
exercise by, at a moment with no line or arrow in the picture. A new film needs its moment here.

    python3 tools/film_thumbs.py [key ...]     (all of them if none is named; needs ffmpeg, numpy, Pillow)
"""
import io, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

AT = {"rdl": 22, "pullapart": 7, "dbglutebridge": 3.5, "sarow": 3.5, "boxsquat": 9, "gobletsquat": 2.8, "floorpress": 4.8, "glutebridge": 3.5,
      "inclinepushup": 10.5, "sumodl": 27.3, "deadbug": 3, "splitsquat": 3.5, "birddog": 4, "couch": 9, "catcow": 13.7, "inclinepress": 26.8, "threadneedle": 9.6, "hip9090": 10.9, "armcircles": 5.75, "revlungetwist": 26.9, "crossbody": 9, "calfstretch": 18.2, "lyinghamstring": 20, "pigeon": 8, "csrow": 28.3, "sideplank": 9, "ytw": 2.85, "hammercurl": 25.7, "seatedohp": 24.3, "triceps": 27, "wallslide": 10.9, "calfraise": 9.9, "facepull": 14.2, "planktaps": 23.4, "extrot": 8.4, "dbrevlunge": 22.8, "stepup": 9.1, "slbridge": 40.6, "suitcase": 24.9, "tibraise": 8.4, "copenhagen": 9, "bwsquat": 21.9, "bandpulldown": 25.1, "lowjacks": 5.5, "bandrow": 25, "curlup": 12, "doorway": 9, "tablerow": 26.7, "deadlift": 25.3, "bbrow": 24.2, "bbsquat": 2.9, "legext": 23.1, "benchpress": 24, "legcurl": 24.1, "ohp": 24.6, "latpulldown": 26.2, "chestpress": 23.6, "cablerow": 25.8, "legpress": 24.9, "pullover": 26.4, "hamstring": 15.5, "tricepsstretch": 12, "nordic": 41.6, "wallpushup": 27.2, "pushup": 26.5}
SIZE, AIR = (288, 288), .05      # a row's picture is 84 px square (three times that on a phone); the space around the person: little, so he is as big as can be
BOX = {"couch": (244, 76, 741, 682), "bandpulldown": (205, 290, 535, 772), "doorway": (397, 158, 694, 455), "deadlift": (379, 212, 624, 706), "bbrow": (323, 178, 641, 749), "bbsquat": (269, 369, 641, 741), "legext": (64, 139, 558, 624), "benchpress": (166, 310, 570, 795), "legcurl": (286, 145, 733, 525), "ohp": (409, 94, 822, 776), "latpulldown": (346, 86, 709, 793), "chestpress": (150, 165, 765, 812), "cablerow": (169, 120, 800, 775), "legpress": (105, 110, 645, 650)}      # where the person is, by hand: here the pale door would count too
LIFT = .72      # the dark room a little lighter: as dark as the film, a picture this small fades into its row
FILMS = pathlib.Path(__file__).resolve().parent.parent / "films"

def still(key, film="loop", at=None):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(AT[key] if at is None else at), "-i", FILMS / key / f"{film}.mp4", "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                         check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGB")

def person(im):      # the box around the person: pale skin and red muscles, not the dark room or the blue kit
    a = np.asarray(im.filter(ImageFilter.MedianFilter(5))).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((a.min(2) > 105) & (b - r < 45)) | ((r > 140) & (r - b > 60))
    ys, xs = np.where(m.sum(1) > 4)[0], np.where(m.sum(0) > 4)[0]
    return xs[0], ys[0], xs[-1], ys[-1]

def red(im):      # the working muscles a clearer red: at this size the film's softer red is hard to find
    a = np.asarray(im).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    k = np.clip((r - np.maximum(g, b) - 25) / 50, 0, 1)[..., None]
    return Image.fromarray((a * (1 - k) + np.stack([np.minimum(r * 1.08 + 6, 255), g * .62, b * .58], -1) * k).round().astype(np.uint8))

def cut(key, im):
    x0, y0, x1, y1 = BOX[key] if key in BOX else person(im); s = max(y1 - y0, x1 - x0) * (1 + 2 * AIR)
    s = min(s, im.height)      # never more than the film shows: past its edge there is no room, no floor and no mat
    if x1 - x0 > s: print(f"{key}: {x1 - x0 - s:.0f} of its {x1 - x0:.0f} px across are cut off")
    left = min(max((x0 + x1 - s) / 2, 0), im.width - s); top = min(max((y0 + y1 - s) / 2, 0), im.height - s)
    a = (255 * (np.asarray(red(im)) / 255) ** LIFT).round().astype(np.uint8)
    return Image.fromarray(a).resize(SIZE, Image.LANCZOS, box=(left, top, left + s, top + s))

for key in sys.argv[1:] or sorted(p.parent.name for p in FILMS.glob("*/loop.mp4")):
    if key not in AT: sys.exit(f"{key}: say in AT which moment of its loop to use")
    out = FILMS / key / "thumb.jpg"; cut(key, still(key)).save(out, quality=84, optimize=True, progressive=True); print(key, out.stat().st_size)
    still(key, "lesson", 0).save(FILMS / key / "first.jpg", quality=72, optimize=True, progressive=True)
