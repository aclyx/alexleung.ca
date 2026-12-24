"""Recheck the 3861 photographs independently of the original 288 picks.

Run at the repository root. All coordinates use the 800 px service images
linked in REVISION-8.md. No image files are read or distributed.
"""
import csv
import json
import subprocess
import sys

import numpy as np

js = """
import {pivots, keyless, hourSlideOrigin, pusherDirection, minuteIndex}
  from './src/features/moonwatch/mechanism.ts';
console.log(JSON.stringify([pivots, keyless, hourSlideOrigin,
  pusherDirection(-1), minuteIndex]));
"""
p, k, slide, direction, gears = json.loads(
    subprocess.check_output(["node", "--input-type=module", "-e", js])
)
out = csv.writer(sys.stdout)
out.writerow(["image", "target", "method", "u_px", "v_px", "x", "y",
              "pixels_per_unit", "error_px"])


def bearing(image, center, counter, point, reverse=False):
    # Mirror the photograph of the underside. Use the two adjacent
    # bearings only. Keep the transfer out of the registration.
    x, y = (np.array(center) - counter) / -p["counter"][0]
    camera = np.array([[x, y], [y, -x]])
    scale = np.hypot(x, y)
    if reverse:
        camera[:, 1] *= -1
    q = np.linalg.solve(camera, point - np.array(center))
    for name, model in [("v7", [-3.294, 1.944]), ("v8", p["transfer"])]:
        error = np.linalg.norm(model - q) * scale
        out.writerow([image, "transfer", name, *point, *q.round(5),
                      round(scale, 4), round(error, 4)])
    return q


upper = bearing(12, [401, 281], [536, 202], [492, 278])
lower = bearing(21, [399, 293], [518, 199], [486, 278])
assert np.linalg.norm(upper - lower) < 0.007
assert np.linalg.norm((upper + lower) / 2 - p["transfer"]) < 0.001
bearing(14, [402, 273], [535, 189], [495, 266])
bearing(16, [605, 111], [416, 330], [449, 164])
bearing(17, [107, 325], [396, 371], [264, 272], True)
bearing(18, [408, 267], [523, 175], [494, 255])


def rim(image, label, tips, expected):
    # Consecutive picks cover the entire circumference. Vary pitch
    # without inventing or dropping tips to close a candidate circle.
    scores = {}
    for n in range(expected - 3, expected + 4):
        t = np.arange(len(tips)) * 2 * np.pi / n
        a = np.column_stack([np.ones(len(t)), np.cos(t), np.sin(t)])
        fit = np.linalg.lstsq(a, tips, rcond=None)[0]
        residual = tips - a @ fit
        rms = np.sqrt(np.mean(np.sum(residual**2, axis=1)))
        scores[n] = rms
        out.writerow([image, label, f"{n} teeth", *fit[0].round(3),
                      "", "", "", round(rms, 4)])
    assert min(scores, key=scores.get) == len(tips) == expected


rim(19, "transfer", np.array([
    [71,7],[92,7],[112,14],[128,25],[139,41],[145,63],[142,84],
    [132,102],[118,120],[98,130],[77,135],[56,134],[37,124],[21,112],
    [11,93],[7,74],[11,54],[20,36],[33,22],[51,12],
]) + [494, 300], gears["leaves"])
rim(44, "windingPinion", np.array([
    [535,136],[558,143],[577,160],[587,182],[585,207],[570,229],[548,244],
    [525,247],[501,239],[482,221],[471,198],[474,173],[488,150],[509,138],
]), k["windingLeaves"])

# Positions on the front are in the local frame of each component.
# A candidate seam and the neighboring endpoints are different features.
for label, center, recorder, hammer, strap in [
    ("39", [400,299], [316,421], [[500,509],[520,440],[408,393]],
     [[533,488],[569,465],[615,548],[582,572],[576,514]]),
    ("271s", [295,223], [232,314], [[368,378],[379,330],[298,294],[266,306]],
     [[432,389],[411,365]]),
    ("272s", [293,220], [230,313], [],
     [[390,359],[413,344],[451,402],[431,417]]),
]:
    x, y = (np.array(center) - recorder) / -p["hourRecorder"][1]
    camera = np.array([[y, x], [-x, y]])
    u, v = direction
    basis = np.array([[u, v], [-v, u]])
    for part, points in [("hourHammer", hammer), ("hourSlide", strap)]:
        for pt in points:
            q = np.linalg.solve(camera, pt - np.array(center))
            xy = q - p[part] if part == "hourHammer" else basis @ (q - slide)
            out.writerow([label, part, "local to bind pose", *pt, *xy.round(4),
                          round(np.hypot(x, y), 4), ""])
