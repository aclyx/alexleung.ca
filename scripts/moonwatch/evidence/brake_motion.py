"""Measure brake stud motion in the running 3861. Pass a folder containing the webChronosTV player stills."""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize
from scipy.signal import correlate2d


def load(path):
    im = Image.open(path)
    assert im.size == (967, 544)
    return np.asarray(im.convert("L"), float)


directory = Path(sys.argv[1])
base = load(directory / "operating-244.8.png")


# Use an integer NCC search followed by a subpixel photometric fit. Allow
# the lighting of each patch to change independently during the stroke.
def locate(img, x, y, r, window=14, offset=(0, 0)):
    dx, dy = np.rint(offset).astype(int)
    ox, oy = x + dx, y + dy
    patch = base[y - r : y + r + 1, x - r : x + r + 1]
    v, u = np.mgrid[oy - r : oy + r + 1, ox - r : ox + r + 1]
    N = r + window
    target = img[oy - N : oy + N + 1, ox - N : ox + N + 1]
    probe = patch - patch.mean()
    probe /= np.linalg.norm(probe)
    ones = np.ones_like(probe)

    def corr(t, k):
        return correlate2d(t, k, mode="valid")

    energy = corr(target**2, ones) - corr(target, ones) ** 2 / probe.size
    score = corr(target, probe) / np.sqrt(np.maximum(1.0, energy))
    i, j = np.unravel_index(score.argmax(), score.shape)

    def loss(d):
        t = map_coordinates(img, (v + d[1], u + d[0]), order=1)
        t -= t.mean()
        return 1 - np.sum(probe * t) / max(0.001, np.linalg.norm(t))

    start = np.array([j - window, i - window])
    res = minimize(
        loss,
        start,
        method="L-BFGS-B",
        bounds=list(zip(start - 1, start + 1, strict=True)),
    )
    return res.x + [dx, dy], 1 - res.fun


# Use three staff centres and both stationary screws to estimate camera
# drift. Fit the central stud against its own stationary shoulder screw.
ref = np.array([[578, 326], [631, 361], [496, 277], [557, 182], [435, 374]])
widths = [15, 13, 10, 9, 8]
pivot = ref[0]
stud = np.array([536, 362])
x = (ref[3] - ref[4]) / 13.554
y = (ref[2] - ref[0]) / 5.095
fit = np.linalg.inv(np.array([x, y]))


def angle(z):
    a, b = z @ fit
    return np.arctan2(b, a)


out = csv.writer(sys.stdout)
out.writerow(
    [
        "seconds",
        "half_patch",
        "camera_rms_px",
        "ncc",
        "shift_x",
        "shift_y",
        "turn_deg",
        "axis_turn_deg",
        "radius_delta_model",
        "sha256",
    ]
)
for path in sorted(directory.glob("operating-*.png")):
    img = load(path)
    name = path.stem.split("-")[1]
    pairs = [locate(img, *p, r) for p, r in zip(ref, widths, strict=True)]
    shifts = np.array([a for a, _ in pairs])
    A = np.c_[ref, np.ones(len(ref))]
    coeff = np.linalg.lstsq(A, shifts, rcond=None)[0]
    errors = shifts - A @ coeff
    drift = np.r_[stud, 1] @ coeff
    for r in [4, 5, 6, 7, 8]:
        shift, conf = locate(img, *stud, r, 5, drift)
        w = stud - pivot
        rel = (w + shift - drift) @ np.linalg.inv(np.eye(2) + coeff[:2])
        turn = np.degrees(angle(rel) - angle(w))
        rigid = np.degrees(angle(w + shift - shifts[0]) - angle(w))
        out.writerow(
            [
                name,
                r,
                *np.round(
                    [
                        np.sqrt(np.mean(np.sum(errors**2, axis=1))),
                        conf,
                        *(shift - drift),
                        turn,
                        rigid,
                        np.linalg.norm(rel @ fit) - np.linalg.norm(w @ fit),
                    ],
                    4,
                ),
                hashlib.sha256(path.read_bytes()).hexdigest(),
            ]
        )
