"""Run from the source root with Python 3 and Node 24. Picks live beside this file."""

import csv
import itertools
import json
import math
import subprocess
from pathlib import Path
from statistics import mean

base = Path(__file__).resolve().parent


def rows(name):
    with (base / name).open() as stream:
        yield from csv.DictReader(stream)


def length(p, yscale=1):
    x1, y1, x2, y2 = (float(p[v]) for v in ("x1", "y1", "x2", "y2"))
    return math.hypot(x1 - x2, (y1 - y2) * yscale)


picks = list(rows("hour-drive-picks.csv"))


def pair(source, name):
    return next(p for p in picks if p["source"] == source and p["feature"] == name)


def diameter(frame):
    return length(pair(frame, "cover width"))


def gradient(frame):
    return diameter(frame) / length(pair(frame, "cover height"))


cover = ("154", "155")


def factor(frame):
    return (
        gradient(frame) if frame not in ("157", "158") else mean(map(gradient, cover))
    )


spacing = mean(length(pair(q, "mount centers"), factor(q)) / diameter(q) for q in cover)
print("Average screw radius relative to cover", round(spacing, 5))
for p in picks:
    s = p["source"]
    ratio = (
        length(p, factor(s)) / length(pair(s, "mount centers"), factor(s))
        if s in ("157", "158")
        else length(p, factor(s)) / diameter(s)
    )
    print(
        s,
        p["feature"],
        round(ratio, 4),
        "of",
        "screw spacing" if s in ("157", "158") else "cover diameter",
    )
query = """
import {frictionLeaf,frictionWindow,recorderMarks} from './src/features/moonwatch/mechanism.ts';
import {outline} from './scripts/moonwatch/geometry.mjs';
const sample = trace => outline(trace).getPoints(120).map(p => [p.x,p.y]);
console.log(JSON.stringify({frictionLeaf:sample(frictionLeaf), frictionWindow:sample(frictionWindow),recorderMarks}));
"""
model = json.loads(
    subprocess.check_output(["node", "--input-type=module", "-e", query])
)
# Keep the same independent, full-size witness diameter when reading older overlays.
radius = 5.18
f = factor("157")
m = pair("157", "mount centers")
xa, ya, xb, yb = (float(m[v]) for v in ("x1", "y1", "x2", "y2"))
cx, cy = (xa + xb) / 2, (ya + yb) / 2
dx, dy = (xa - xb) / 2, (yb - ya) * f / 2


def screen(x, y):
    return cx + (x * dy + y * dx) / (radius * spacing), cy + (x * dx - y * dy) / (
        radius * spacing * f
    )


def distance(p, a, b):
    x, y = float(p["x"]) - a[0], float(p["y"]) - a[1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, (x * dx + y * dy) / max(1e-20, dx * dx + dy * dy)))
    return math.hypot(x - t * dx, y - t * dy)


for curve in ("frictionLeaf", "frictionWindow"):
    profile = [screen(x, y) for x, y in model[curve]]
    errors = [
        min(distance(p, a, b) for a, b in itertools.pairwise(profile))
        for p in rows("hour-leaf-picks.csv")
        if p["contour"] == curve
    ]
    print(
        curve,
        len(errors),
        "mean/max nearest-pick error in player pixels",
        round(mean(errors), 3),
        round(max(errors), 3),
    )
