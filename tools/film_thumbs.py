#!/usr/bin/env python3
"""The small picture of each of our own lessons, for the exercise rows: films/<key>/thumb.jpg.

One moment of the loop, cut close around the person. AT says which: the pose people know the
exercise by, at a moment with no line or arrow in the picture. A new film needs its moment here.

    python3 tools/film_thumbs.py [key ...]     (all of them if none is named; needs ffmpeg, numpy, Pillow)
"""
import io, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

AT = {"rdl": 22, "dbglutebridge": 3.5, "sarow": 3.5, "boxsquat": 3.5, "gobletsquat": 3.5, "floorpress": 4, "glutebridge": 3.5,
      "inclinepushup": 4.3, "sumodl": 26.5, "deadbug": 3, "splitsquat": 3.5, "birddog": 4, "couch": 6, "catcow": 13.7, "inclinepress": 26.8, "threadneedle": 9.6, "hip9090": 10.9, "armcircles": 5.75, "revlungetwist": 26.9, "crossbody": 9, "calfstretch": 18.2, "lyinghamstring": 20, "pigeon": 8, "csrow": 28.3, "sideplank": 9, "ytw": 2.85, "hammercurl": 25.7, "seatedohp": 24.3, "triceps": 27, "wallslide": 10.9, "calfraise": 9.9, "facepull": 14.2, "planktaps": 23.4, "extrot": 8.4, "dbrevlunge": 22.8, "stepup": 9.1, "slbridge": 40.6, "suitcase": 24.9, "tibraise": 8.4}
SIZE, AIR = (384, 216), .09      # a row's picture is 96 px wide (three times that on a phone); the space around the person
LIFT = .72      # the dark room a little lighter: as dark as the film, a picture this small fades into its row
FILMS = pathlib.Path(__file__).resolve().parent.parent / "films"

def still(key):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(AT[key]), "-i", FILMS / key / "loop.mp4", "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                         check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGB")

def person(im):      # the box around the person: pale skin and red muscles, not the dark room or the blue kit
    a = np.asarray(im.filter(ImageFilter.MedianFilter(5))).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((a.min(2) > 105) & (b - r < 45)) | ((r > 140) & (r - b > 60))
    ys, xs = np.where(m.sum(1) > 4)[0], np.where(m.sum(0) > 4)[0]
    return xs[0], ys[0], xs[-1], ys[-1]

def fade(im, by=.16):      # kit that runs out of the film on one side (a mat's far end) would go on as a flat strip: there it fades into the room, as it does in the app
    a = np.asarray(im).astype(float); left, right = a[:, :6].mean(1), a[:, -6:].mean(1)
    if np.abs(left - right).max() < 30: return im      # nothing runs out of it
    room = np.where((left.sum(1) < right.sum(1))[:, None], left, right)
    ys = np.arange(len(room)); dark = room.sum(1) < 95      # rows where it runs out on both sides take the room's colour from the rows above and below
    if dark.any(): room = np.stack([np.interp(ys, ys[dark], room[dark, c]) for c in range(3)], 1)
    room = room[:, None]; u = np.clip(np.arange(im.width) / (by * im.width), 0, 1); u = (u * u * (3 - 2 * u))[None, :, None]
    return Image.fromarray((room + (a - room) * u * u[:, ::-1]).round().astype(np.uint8))

def cut(im):
    x0, y0, x1, y1 = person(im); h = max((y1 - y0) * (1 + 2 * AIR), (x1 - x0) * (1 + 2 * AIR) * 9 / 16); w = h * 16 / 9
    if im.width < w < im.width * 1.1: w = im.width; h = w * 9 / 16      # nearly fits: a little less air, no edges to fill
    left, top = (x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - h / 2
    if h <= im.height: top = min(max(top, 0), im.height - h)
    if w <= im.width: left = min(max(left, 0), im.width - w)
    pad = int(max(0, -left, left + w - im.width, -top, top + h - im.height)) + 1      # wider than the film: the room goes on
    if pad > 1: im = fade(im)
    a = np.pad(np.asarray(im), ((pad, pad), (pad, pad), (0, 0)), mode="edge")
    a = (255 * (a / 255) ** LIFT).round().astype(np.uint8)
    return Image.fromarray(a).resize(SIZE, Image.LANCZOS, box=(left + pad, top + pad, left + pad + w, top + pad + h))

for key in sys.argv[1:] or sorted(p.parent.name for p in FILMS.glob("*/loop.mp4")):
    if key not in AT: sys.exit(f"{key}: say in AT which moment of its loop to use")
    out = FILMS / key / "thumb.jpg"; cut(still(key)).save(out, quality=84, optimize=True, progressive=True); print(key, out.stat().st_size)
