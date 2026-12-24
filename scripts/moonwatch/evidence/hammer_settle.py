"""Check the movement of the raised hammer through Stop.
Run with the path to the public player frames from operating_trace.py.
Three face patches and one hook patch are held out of camera registration.
"""

import csv
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize_scalar
from scipy.signal import correlate2d

directory = Path(sys.argv[1])


def load(path):
    with Image.open(path) as im:
        assert im.size == (967, 544)
        return np.asarray(im.convert("L"), dtype=float)


base = load(directory / "operating-241.png")


def match(template, image, x, y, n=9, travel=15):
    patch = template[y - n : y + n + 1, x - n : x + n + 1]
    r = n + travel
    target = image[y - r : y + r + 1, x - r : x + r + 1]

    def totals(arr):
        a = np.pad(arr, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        w = n * 2 + 1
        return a[w:, w:] - a[w:, :-w] - a[:-w, w:] + a[:-w, :-w]

    nom = correlate2d(target, patch - patch.mean(), mode="valid")
    den = np.sqrt(
        np.clip(totals(target**2) - totals(target) ** 2 / patch.size, 1, None)
    ) * np.linalg.norm(patch - patch.mean())
    L = nom / den
    i, j = np.unravel_index(L.argmax(), L.shape)
    f = lambda a, b, c: 0.5 * (a - c) / (a + c - 2 * b)
    dx = f(*L[i, j - 1 : j + 2]) if j > 0 and j < 2 * travel else 0
    dy = f(*L[i - 1 : i + 2, j]) if i > 0 and i < 2 * travel else 0
    return np.array([x + j + dx - travel, y + i + dy - travel, L[i, j]])


def fit(src, dst, points, kind):
    src, dst, points = (np.asarray(t, dtype=float) for t in (src, dst, points))
    if kind == "similarity":
        a, b, c = [q[:, 0] + 1j * q[:, 1] for q in (src, dst, points)]
        u, v = np.linalg.lstsq(np.c_[a, np.ones(len(a))], b, rcond=None)[0]
        z = u * c + v
        return np.c_[z.real, z.imag]
    matrix, _, rank, _ = np.linalg.lstsq(np.c_[src, np.ones(len(src))], dst, rcond=None)
    assert rank == 3 and np.linalg.det(matrix[:2]) > 0
    return np.c_[points, np.ones(len(points))] @ matrix


refs = np.array([[410, 456], [437, 375], [631, 360], [577, 326], [616, 417]])
H = np.array([616, 417])
zones = [(470, 329, 11), (488, 352, 12), (511, 391, 10), (478, 452, 12)]


def block(x, y, r):
    yy, xx = np.mgrid[-r : r + 1, -r : r + 1]
    return np.c_[xx.ravel() + x, yy.ravel() + y]


def scoreby(img, src, fixed, zone, kind):
    xy = np.concatenate([block(*q) for q in zone])
    b = base[xy[:, 1], xy[:, 0]]
    center = H
    grid = xy - center

    def neg(a):
        s, c = np.sin(np.radians(a)), np.cos(np.radians(a))
        uv = grid @ np.array([[c, s], [-s, c]]) + center
        t = fit(src, fixed, uv, kind)
        patch = map_coordinates(img, [t[:, 1], t[:, 0]], order=1)
        return -np.corrcoef(b, patch)[0, 1]

    start = min(range(-3, 4), key=neg)
    sol = minimize_scalar(neg, bounds=(start - 1, start + 1), method="bounded")
    return sol.x, -sol.fun


writer = csv.writer(sys.stdout)
writer.writerow(
    [
        "frame",
        "registration",
        "omitted",
        "region",
        "degrees_clockwise",
        "correlation",
        "minimum_anchor_match",
    ]
)
for label in [
    "sweep-239.57",
    "sweep-239.97",
    "sweep-243.6",
    "sweep-243.64",
    "sweep-243.68",
    "sweep-243.72",
    "sweep-244.4",
    "operating-244.8",
]:
    f = load(directory / (label + ".png"))
    a = np.array([match(base, f, x, y, 10, 17) for x, y in refs])
    for j in range(-1, len(refs)):
        ids = np.arange(len(refs)) != j
        for kind in ("similarity", "affine"):
            for part, zone in [
                ("whole", zones),
                ("limbs", zones[:3]),
                ("hook", zones[3:]),
            ]:
                angle, corr = scoreby(f, refs[ids], a[ids, :2], zone, kind)
                writer.writerow(
                    [
                        label,
                        kind,
                        j,
                        part,
                        round(float(angle), 4),
                        round(float(corr), 4),
                        round(float(a[ids, 2].min()), 4),
                    ]
                )
