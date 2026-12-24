"""Measure hammer movement through Start, Stop and Reset against fixed plate landmarks.
Run with the path to the public player frames from operating_trace.py.
A second directory may contain j0BzS9nggaw-*.png player renders at Reset.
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

    def f(a, b, c):
        return 0.5 * (a - c) / (a + c - 2 * b)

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


# None of these registration patches are used by hammer_settle.py.
refs = np.array(
    [[375, 305], [499, 276], [571, 438], [282, 252], [403, 203], [662, 182], [346, 374]]
)
held = np.array([[410, 456], [437, 375], [631, 360], [577, 326], [616, 417]])
H = np.array([616, 417])
zones = {
    "hook": [(478, 452, 11)],
    "apex": [(524, 356, 7)],
    "inner": [(518, 426, 9), (542, 418, 7)],
    "throat": [(500, 410, 8)],
    "tip": [(469, 330, 8)],
}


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

    start = min(range(-4, 21), key=neg)
    sol = minimize_scalar(neg, bounds=(start - 1, start + 1), method="bounded")
    return sol.x, -sol.fun, -neg(0), -neg(np.degrees(0.112))


writer = csv.writer(sys.stdout)
writer.writerow(
    [
        "time_s",
        "fit",
        "patch",
        "clockwise_deg",
        "corr",
        "corr_zero",
        "corr_6_42deg",
        "max_unseen_ref_error_px",
        "min_anchor_match",
        "pivot_error_px",
        "pin_to_brake_deg",
        "pin_match",
    ]
)
standard = [
    (x, directory / ("operating-" + str(x) + ".png"))
    for x in [238.55, 241, 244.8, 246.6]
]
standard += [
    (x, directory / ("sweep-" + str(x) + ".png"))
    for x in [
        239.25,
        239.29,
        239.33,
        239.37,
        239.41,
        239.45,
        239.49,
        239.53,
        239.57,
        240.17,
        240.25,
        243.6,
        243.64,
        243.68,
        243.72,
        244.4,
    ]
]
if len(sys.argv) > 2:
    for i in range(38):
        t = round(245.02 + i * 0.04, 2)
        standard.append((t, Path(sys.argv[2]) / ("j0BzS9nggaw-" + str(t) + ".png")))
for t, path in sorted(standard):
    f = load(path)
    a = np.array([match(base, f, x, y, 10, 17) for x, y in refs])
    b = np.array([match(base, f, x, y, 10, 17) for x, y in held])
    # Same local sources as operating_trace.py. The pin can become
    # obscured during Reset, so leave that interval unscored.
    pin_data = ["", ""]
    if 239.25 <= t <= 244.8:
        cam = match(base, f, 631, 360, 13, 14)
        brake = match(base, f, 577, 326, 11, 14)
        pin = match(base, f, 639, 387, 4, 17)
        angle = np.degrees(
            np.angle(complex(*(pin - cam)[:2]) / complex(*(brake - cam)[:2]))
        )
        pin_data = [round(float(angle), 4), round(float(pin[2]), 4)]
    for method in ["similarity", "affine"]:
        reg = fit(refs, a[:, :2], held, method)
        err = np.linalg.norm(reg - b[:, :2], axis=1)
        for zone, patches in zones.items():
            row = scoreby(f, refs, a[:, :2], patches, method)
            writer.writerow(
                [
                    t,
                    method,
                    zone,
                    *[
                        round(float(x), 4)
                        for x in (*row, err.max(), a[:, 2].min(), err[-1])
                    ],
                    *pin_data,
                ]
            )
