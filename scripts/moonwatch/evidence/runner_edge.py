"""Test the sensitivity of DTK 19 side grooves to foreshortening.
Usage: python runner_edge.py /path/to/19.jpg
The near silhouette includes the stem. Use the opposite arc to estimate
the projected radius, then test the side band across nearby projections.
"""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from chronograph_rims import polar
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares

path = Path(sys.argv[1])
if (
    hashlib.sha256(path.read_bytes()).hexdigest()
    != "ff4c2787df21cc727292a65c1a568fb88fe052eb742259ef1c8b9c8922da8905"
):
    raise ValueError("Expected DTK 19")
im = np.asarray(Image.open(path).convert("RGB"), float)
W = (1 + 0.268j) / abs(1 + 0.268j)
axis = 511 + 180j
t = np.arange(-165, 166)
x = np.arange(-80, 0, 0.1)
value = polar(im, axis + W * (x[None, :] + 1j * t[:, None]))[1]
edge = x[np.argmax(value < 176, axis=1)]
mask = (abs(t) > 48) & (abs(t) < 150)


def residual(params):
    center, shift, height, width, skew = params
    return (
        center
        + t * skew
        - np.sqrt(np.maximum(0, 1 - ((t - shift) / height) ** 2)) * width
        - edge
    )[mask]


fit = least_squares(residual, [-9, 1.4, 159, 32, 0], loss="soft_l1", f_scale=0.25)
print("Far edge fit", fit.x, file=sys.stderr)
w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow(
    [
        "assumed_radius_px",
        "arc_start_rad",
        "arc_end_rad",
        "best_count",
        "perspective",
        "score",
        "runner_up",
        "runner_up_score",
        "score_160",
    ]
)
# Sweep plausible image heights, arc limits and perspective parameters.
# The in-plane angle seen on the ellipse differs from the physical angle
# under perspective. This is a sensitivity check, not a calibrated camera.
for H in (158.5, 159.5, 160.5, 161.5):
    t = np.linspace(-1.16, 1.16, 1550)
    z = 511 + 180j + W * (6 + 32.2 * np.cos(t) + 1j * (1.4 + H * np.sin(t)))
    c = polar(im, z[:, None] - W * np.arange(-1, 10, 0.5))[1]
    y = (c - gaussian_filter1d(c, 25, axis=0)).mean(axis=1)
    for a, b in [(-1.14, 1.14), (-0.99, 0.98), (-0.85, 0.85)]:
        cut = (t > a) & (t < b)
        n = np.arange(128, 185)
        # Relative perspective from the far side across the axis
        k = np.linspace(0, 0.108, 55)
        g = np.arccos(
            (np.cos(t[cut]) + k[:, None]) / (1 + k[:, None] * np.cos(t[cut]))
        ) * np.sign(t[cut])
        score = np.array([abs(np.exp(1j * n[:, None] * v) @ y[cut]) for v in g]) / sum(
            abs(y[cut])
        )
        take = np.argsort(-score.max(0))[:4]
        best, second = take[:2]
        w.writerow(
            [
                H,
                a,
                b,
                n[best],
                round(k[score.argmax(0)[best]], 3),
                round(score.max(0)[best], 4),
                n[second],
                round(score.max(0)[second], 4),
                round(score.max(0)[160 - n[0]], 4),
            ]
        )
