"""Compare crown-wheel pitch estimates on DTK 30. Run with DTK and output directories.

The disc is below the camera control plane. Fit a local ellipse to the
gap spacing. The prior comes from the inner disc fit in bridge_under.py.
These are correlated sensitivity tests on a single image.
"""

import csv
import sys
from itertools import product
from pathlib import Path

import numpy as np
from barrel_edge import read
from bridge_service import AXES, measured, project
from bridge_under import CENTRES
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.optimize import least_squares
from scipy.signal import find_peaks

center = np.array([328.75, 367.73])


def rms(a):
    return np.sqrt(np.mean(a * a))


def minima(gray, cent, lo, hi, blur):
    angles = np.arange(-1100, 2500) * 0.1
    t = np.deg2rad(angles)
    px = (
        cent
        + np.stack([np.cos(t), np.sin(t)], axis=1)[:, None, :]
        * np.arange(lo, hi, 0.25)[None, :, None]
    )
    ring = map_coordinates(gray, px.transpose(2, 0, 1)[::-1], order=1).mean(1)
    y = gaussian_filter1d(ring, blur, mode="wrap")
    signal = gaussian_filter1d(y, 37, mode="wrap") - y
    p = find_peaks(np.tile(signal, 3), distance=60, prominence=5)[0]
    return angles[p[(p >= len(y)) & (p < 2 * len(y))] - len(y)]


def trial(gray, cent, lo, hi, blur, points=None):
    a = minima(gray, cent, lo, hi, blur)
    other = a[(a > 164.5) | (a < -103.0)]
    # One contiguous clear sector. Boundaries exclude low contrast notch from 163..216.
    a = a[(a >= -103.0) & (a <= 164.5)]
    if len(a) != 32:
        return []
    theta = np.deg2rad(a)
    # exact angle transform with a free center, rotation, affine ellipse, unit radius
    direc = np.stack([np.cos(theta), np.sin(theta)], axis=1)
    pts = cent + direc * 79
    # track radius according to disc perspective. Scale nominal 53px to 79.
    local = np.array([[1, 0.073], [0, 1.003]])
    q = (pts - center) @ local
    obs = center + 79 * (pts - center) / np.linalg.norm(q, axis=1)[:, None]

    # fit on first 28 + test tips via holdout
    def candidate(n):

        def errors(v):
            x, y, s, e, phi = v
            z = (obs - [x, y]) @ np.array([[1, s], [0, e]])
            p = np.unwrap(np.arctan2(z[:, 1], z[:, 0]))
            return 79 * (p - phi - 2 * np.pi / n * np.arange(len(p)))

        init = [*center, 0.073, 1.003, -1.71]

        def fit(indices, w):
            return least_squares(
                lambda v: np.r_[
                    errors(v)[indices],
                    w
                    * np.r_[
                        np.array(v[:2]) - center,
                        (v[2] - 0.073) * 79,
                        (v[3] - 1.003) * 79,
                    ],
                ],
                init,
            ).x

        # Use a camera measured on a concentric rim independently of
        # any pitch. In this comparison only rotation is adjustable.
        raw = errors(init)
        locked = rms(raw[28:] - raw[:28].mean())
        fixed = rms(raw - raw.mean())
        reg = fit(slice(28), 0.6)
        free = fit(slice(28), 0)
        regall = fit(slice(None), 0.6)

        def cv(k):
            train = np.ones(32, bool)
            train[k : k + 4] = False
            return errors(fit(train, 0.6))[~train]

        x, y, skew, scale, phi = regall
        pitch = 2 * np.pi / n
        pred = phi + pitch * np.arange(n)
        marks = [x, y] + 79 * np.c_[np.cos(pred), np.sin(pred)] @ np.linalg.inv(
            [[1, skew], [0, scale]]
        )
        angles = np.rad2deg(np.arctan2(*(marks - cent).T[::-1]))
        # In the obscured sector do not demand a one-to-one assignment.
        # Report misses for *all* remaining peaks against their nearest gap.
        miss = 79 * np.deg2rad(
            np.min(np.abs((angles[:, None] - other + 180) % 360 - 180), axis=0)
        )
        if points is not None:
            for i, (u, v) in enumerate(marks):
                points.writerow(
                    [
                        n,
                        i + 1,
                        round(u, 3),
                        round(v, 3),
                        round(float(a[i]), 2) if i < 32 else "",
                        round(float(angles[i]), 2),
                    ]
                )
        return [
            n,
            rms(errors(reg)[:28]),
            rms(errors(reg)[28:]),
            rms(errors(free)[28:]),
            rms(errors(regall)),
            rms(np.concatenate([cv(k) for k in range(0, 32, 4)])),
            rms(miss),
            *regall[:2],
            locked,
            fixed,
        ]

    return [candidate(n) for n in range(39, 47)]


def compare_ports(out):
    marks, _ = measured()
    design = np.c_[list(AXES.values()), np.ones(5)]
    # Top and bottom of the fixed disc and the line towards the recorder.
    # Use the marks on the bridge separately. Concentricity is a hypothesis.
    photos = {
        28: [(709, 212), (759, 219), (757, 265), (707, 259)],
        29: [(676, 171), (715, 179), (714, 210), (676, 206)],
        30: [(319, 344), (306, 379), (339, 392), (354, 358)],
    }
    with (out / "crown-ports.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "source",
                "mean_x",
                "mean_y",
                "small_half_span",
                "large_half_span",
                "staff_x",
                "staff_y",
                "spindle_x",
                "spindle_y",
            ]
        )
        for i, src in photos.items():
            c = np.linalg.lstsq(
                design,
                [marks[i][k] for k in AXES] if i != 30 else list(CENTRES.values()),
                rcond=None,
            )[0]
            pts = project(np.linalg.inv(np.c_[c, [0, 0, 1]]), src)
            writer.writerow(
                [
                    i,
                    *np.round(
                        np.r_[
                            pts.mean(0),
                            np.linalg.norm(pts[2:] - pts[:2], axis=1) / 2,
                            pts[-1],
                            pts.mean(0) - [-7.75, 0],
                        ],
                        4,
                    ),
                ]
            )


def main(folder, out):
    gray = read(30, folder)
    compare_ports(out)
    with (out / "crown-gap-picks.csv").open("w") as f:
        p = csv.writer(f)
        p.writerow(
            [
                "count",
                "index",
                "predicted_x",
                "predicted_y",
                "observed_deg",
                "predicted_deg",
            ]
        )
        ref = trial(gray, center, 71, 81, 6, p)
    assert len(ref) == 8
    runs = []
    with (out / "crown-trials.csv").open("w") as f:
        t = csv.writer(f)
        t.writerow(
            [
                "x",
                "y",
                "inner",
                "outer",
                "blur",
                "selected_gaps",
                "best_last_four",
                "best_blocks",
            ]
        )
        for origin, (lo, hi), b in product(
            [center, [330, 368.5], [329, 368], [329.5, 368.25]],
            [(71, 81), (72, 83), (69, 84)],
            (5, 6, 7),
        ):
            result = trial(gray, origin, lo, hi, b)
            a = minima(gray, origin, lo, hi, b)
            t.writerow(
                [
                    *origin,
                    lo,
                    hi,
                    b,
                    np.count_nonzero((a >= -103.0) & (a <= 164.5)),
                    *(
                        np.argmin(np.array(result)[:, [2, 5]], axis=0) + 39
                        if result
                        else ["", ""]
                    ),
                ]
            )
            if result:
                runs.append(result)
    u = np.array(runs)
    with (out / "crown-counts.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "teeth",
                "fit28",
                "test4",
                "test4_free",
                "fit32",
                "block_test",
                "other_nearest",
                "x",
                "y",
                "locked4",
                "locked32",
                "test4_wins",
                "block_wins",
                "locked4_wins",
                "locked32_wins",
                "other_nearest_wins",
                "used",
                "attempts",
            ]
        )
        for i, row in enumerate(ref):
            wins = (np.argmin(u[:, :, [2, 5, 9, 10, 6]], axis=1) == i).sum(0)
            w.writerow([row[0], *np.round(row[1:], 4), *wins, len(runs), 36])


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
