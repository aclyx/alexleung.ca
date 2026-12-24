"""Check phase coherence on partly obscured rims. A diagnostic, not a count.
Use the original photographs and dependencies from REVISION-9.md.
Usage: python rim_periods.py PHOTO_DIRECTORY > periods.csv
"""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from rims import PHOTOS, direction
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.optimize import minimize

EXTRA = {
    "ring": "849e7214a42e78740affdfe200b1dad10ec07a15982033e9cd2d761b934c2857",
    "train": "f30b5972ed975b0cbf0b003cbde6705141ea3b857772b43069032799fafbc3f3",
}
# 500 initial corrections for elliptical projection and centering errors.
# Normalize the amplitude before scoring coherent sinusoidal repetition.
rng = np.random.default_rng(1234)


def check(sig, mid, l, h):
    n = len(sig)
    x = np.arange(n) * 2 * np.pi / n
    basis = np.vstack((np.cos(x), np.sin(x), np.cos(2 * x), np.sin(2 * x)))
    y = sig - gaussian_filter1d(sig, n / mid * 0.4, mode="wrap")
    y = y / np.maximum(
        gaussian_filter1d(y**2, n / mid, mode="wrap") ** 0.5, np.std(y) * 0.5
    )
    sc = 1 / (y @ y * n)

    def fit(a, m):
        t = x * m + a @ basis
        b = y * np.cos(t)
        c = y * np.sin(t)
        return -sc * (b.sum() ** 2 + c.sum() ** 2), 2 * sc * (
            b.sum() * c - c.sum() * b
        ) @ basis.T

    a = (rng.random((500, 4)) - 0.5) * np.array([6.0, 6.0, 3.0, 3.0])
    search = np.exp(-1j * a @ basis)
    r = []
    for m in range(l, h):
        ph = np.abs(search @ (y * np.exp(-1j * m * x)))
        score = []
        for p in a[np.argsort(-ph)[:2]]:
            attempt = minimize(fit, p, jac=True, args=(m,), method="BFGS")
            score.append((-attempt.fun, attempt.x))
        msc, pa = max(score, key=lambda s: s[0])
        r.append((round(float(msc), 4), m, pa.round(2).tolist()))
    return sorted(r, reverse=True)[:3]


def main(root):
    output = csv.writer(sys.stdout)
    output.writerow(
        [
            "part",
            "image",
            "start",
            "top",
            "score",
            "runner_up",
            "score2",
            "third",
            "score3",
        ]
    )
    for part, f, k, x, y, rx, ry, off in [
        ("windingWheel", "ring", 44, 244, 273, 60.5, 58, -1),
        ("hourClutch", "barrel", 43, 217, 196, 32, 29, 2),
        ("motionPinion", "motion", 12, 140, 204, 31, 27, -1),
        ("ratchet", "train", 56, 360, 143, 103, 97, 0),
        ("center", "train", 80, 404, 287, 90, 85, 0),
        ("third", "train", 75, 302, 313, 70, 68, 0),
        ("fourth", "train", 60, 280, 397, 65, 61, 0),
    ]:
        path = root / (f + ".jpg")
        if hashlib.sha256(path.read_bytes()).hexdigest() != (EXTRA | PHOTOS)[f]:
            raise ValueError(f"Unexpected input {f}")
        xy = (
            np.array([x, y])[:, None, None]
            + (np.array([[rx, off], [off, ry]]) @ direction)[:, None, :]
            + np.arange(-9, 9, 0.25)[None, :, None] * direction[:, None, :]
        )
        im = map_coordinates(
            np.asarray(Image.open(path), float)[:, :, 0], xy[::-1], order=1
        )
        for j in [9, 19, 33]:
            ranks = check(im[j : j + 25].sum(0)[::4], k, k - 4, k + 5)
            output.writerow(
                [part, f, j, *[v for score, count, _ in ranks for v in (count, score)]]
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
