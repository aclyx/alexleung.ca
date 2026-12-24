"""Fit the visible escape pinion and long teeth in DTK 27.

Pass the original 1080 x 747 JPEG and optionally an SVG output path.
The coordinates trace the points of the rim, not the repeated dark
shadows. A one-pixel sensitivity scan is included for an edge spectrum
that can select the wrong count on the same image.
"""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

# Picks from a magnified 27 crop. Its (200,120) is (441,571).
tips = (
    np.array(
        [
            [314, 138],
            [289, 187],
            [241, 210],
            [190, 214],
            [139, 201],
            [98, 164],
            [86, 121],
            [99, 77],
            [137, 36],
            [188, 18],
            [241, 21],
            [280, 53],
            [314, 95],
        ]
    )
    - [200, 120]
) * 42 / 112 + [441, 571]
star = np.array(
    [
        [400, 474],
        [504, 485],
        [574, 557],
        [566, 652],
        [473, 715],
        [370, 709],
        [298, 623],
        [316, 532],
    ]
)


def fit(observed, period, index):
    a = index * (2 * np.pi / period)
    basis = np.c_[np.cos(a), np.sin(a), np.ones(len(a))]
    coeff = np.linalg.lstsq(basis, observed, rcond=None)[0]
    residues = observed - basis @ coeff
    # Linear leave-one-out prediction errors in the original pixel grid.
    influence = np.diag(basis @ np.linalg.pinv(basis))
    errors = np.linalg.norm(residues, axis=1) / (1 - influence)
    axes = np.linalg.svd(coeff[:2], compute_uv=False)
    return np.sqrt(np.mean(errors**2)), errors.max(), *coeff[2], *axes


def compare():
    # For each possible discarded mark, fit the same 12 observations.
    # For a 14-position fit two stations may be missing. The first
    # retained tip defines phase zero. Give each count its best fit.
    from itertools import combinations

    for drop in range(13):
        pts = np.delete(tips, drop, axis=0)
        for n in (12, 13, 14):
            trials = [
                fit(pts, n, np.array([0, *seq]))
                for seq in combinations(range(1, n), 11)
            ]
            yield drop + 1, n, min(trials)


def spectrum(gray):
    a = np.arange(720) * np.pi / 360
    r = np.linspace(0.80, 1.08, 50)[:, None]
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            p = map_coordinates(
                gray,
                [571 + dy + r * 37 * np.sin(a), 441 + dx + r * 42 * np.cos(a)],
                order=1,
            )
            e = (np.abs(np.fft.rfft(p, axis=1)) ** 2).sum(axis=0)
            yield int(np.argmax(e[7:21]) + 7)


def main():
    path = Path(sys.argv[1])
    img = Image.open(path)
    assert img.size == (1080, 747)
    print("DTK 27", hashlib.sha256(path.read_bytes()).hexdigest(), file=sys.stderr)
    print(
        "Intensity ranks first",
        list(spectrum(np.array(img.convert("L"), float))),
        file=sys.stderr,
    )
    w = csv.writer(sys.stdout)
    w.writerow(
        [
            "feature",
            "omitted",
            "period",
            "loo_rms_px",
            "loo_max_px",
            "cx",
            "cy",
            "major_radius_px",
            "minor_radius_px",
        ]
    )
    for name, pts in [("pinion", tips), ("long", star)]:
        n = len(pts)
        w.writerow([name, 0, n, *np.round(fit(pts, n, np.arange(n)), 4)])
    for drop, n, score in compare():
        w.writerow(["sensitivity", drop, n, *np.round(score, 4)])
    if len(sys.argv) > 2:
        svg = [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="280 453 320 286" role="img" aria-label="Eight long tips and the thirteen pinion marks">'
        ]
        for marks, color in [(star, "#1558ba"), (tips, "#ad3908")]:
            for j, (x, y) in enumerate(marks, 1):
                svg.append(
                    f'<circle cx="{x}" cy="{y}" r="3.2" fill="none" stroke="{color}" stroke-width="1.4"/>'
                )
        Path(sys.argv[2]).write_text("".join(svg) + "</svg>")


if __name__ == "__main__":
    main()
