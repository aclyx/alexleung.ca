"""Repick the opposite face visible in the 3861 parts tray using hour_leaf.py conventions."""

import csv
import json
import sys
from pathlib import Path

import hour_leaf as leaf
import numpy as np
from hour_leaf import lower, rms, screw, upper
from PIL import Image
from scipy.ndimage import binary_fill_holes, label
from scipy.optimize import least_squares

views = {
    271: (
        645.5 + 333j,
        717 + 383j,
        657 + 317j,
        [
            (659, 336.5),
            (663, 337.5),
            (667, 338),
            (671, 339),
            (675, 340.5),
            (679, 342),
            (683, 344),
            (687, 346.5),
            (691, 349.5),
            (695, 352.5),
            (699, 357),
            (703, 362.5),
            (706, 367),
            (709, 374),
        ],
    ),
    273: (
        318.5 + 408j,
        390 + 467j,
        335 + 389j,
        [
            (336, 413),
            (340, 413.5),
            (344, 414),
            (348, 415.5),
            (352, 417),
            (356, 419),
            (360, 421.5),
            (364, 425),
            (368, 428.5),
            (372, 432.5),
            (376, 439),
            (380, 446),
            (383, 453),
        ],
    ),
}


def solve(view, c, d, off=0j, tip_offset=0j):
    eye, tip, ear, path = views[view]
    tip += tip_offset
    line = np.array([x + 1j * y for x, y in path] + [tip])

    def transfer(x, p):
        z = x - eye - off
        v = (
            (z.real * c[0] + z.imag * c[1] - 1j * (z.real * c[1] + z.imag * c[2]))
            * p[0]
            * np.exp(1j * p[1])
        )
        return v.real + 1j * v.imag * d + screw

    def residual(p):
        curve = transfer(line, p)

        def predict(ys):
            return np.interp(ys, curve.imag, curve.real)

        return np.r_[
            predict(upper[3:, 0]) - upper[3:, 1:].mean(axis=1),
            predict(lower[:, 0]) - lower[:, 1] - 7,
        ]

    s = least_squares(residual, [4.1, 2.34], bounds=([2, 1.7], [7, 2.9]))
    return (
        s.x,
        transfer(tip, s.x),
        transfer(ear, s.x),
        rms(s.fun),
        transfer(line, s.x)[0].imag,
    )


# Symmetric stretch estimate from the adjacent round wheel after filling
# its bore. Try the uncorrected readings too.
corrections = {271: (1.048, -0.101, 1.21), 273: (1, 0.003, 1.072)}


def check_wheel(directory):
    """Optional check against 898-by-505 public player observations."""
    for view, x, y, level in ((271, 733, 304, 150), (273, 430, 378, 170)):
        image = Image.open(Path(directory) / f"frame-{view}.png")
        assert image.size == (898, 505)
        labels, _ = label(np.asarray(image.convert("L")) < level)
        assert labels[y, x] != 0
        rows, cols = np.nonzero(binary_fill_holes(labels == labels[y, x]))
        w, m = np.linalg.eigh(np.cov(np.stack([cols, rows])))
        matrix = m @ np.diag(np.sqrt(w.max() / w)) @ m.T
        assert np.allclose(
            matrix[np.triu_indices(2)], corrections[view], atol=0.0006
        ), matrix


if len(sys.argv) > 3:
    check_wheel(sys.argv[3])
# Exported readings use displayed player coordinates, 898 x 505 with
# top-left origin. Video source in the public player was 640 x 360.
leaf.folder = Path(sys.argv[1])
leaf.manifest = json.loads(Path(sys.argv[2]).read_text())
for i in (0, 2, 4):
    leaf.photo(i)
yy, xx = np.mgrid[200:787, 425:915]
leaf.grid = xx + yy * 1j
parts, _, _ = leaf.parts()
fields = {k: leaf.signed(v) for k, v in parts.items()}
bridge = (leaf.photo(0)[552:648, 695:795] > 176).argmax(axis=0) + 552
out = csv.writer(sys.stdout)
out.writerow(
    [
        "t",
        "rectify",
        "front_y",
        "eye_dx",
        "eye_dy",
        "tip_dx",
        "tip_dy",
        "rms",
        "tip_x",
        "tip_y",
        "ear_x",
        "ear_y",
        "edge_depth",
        *fields,
    ]
)
trials = []
for view in views:
    for correct in (True, False):
        c = corrections[view] if correct else (1, 0, 1)
        for d in [0.94, 1]:
            for off, delta in [
                (0, 0),
                *[(m, 0) for m in (1, -1, 1j, -1j)],
                *[(0, m) for m in (1, -1, 1j, -1j)],
            ]:
                p, t, h, e, y = solve(view, c, d, off, delta)
                x1, y1 = np.rint([t.real, t.imag]).astype(int)
                depth = t.imag - bridge[x1 - 695]
                values = [
                    e,
                    t.real,
                    t.imag,
                    h.real,
                    h.imag,
                    depth,
                    *[v[y1 - 200, x1 - 425] for v in fields.values()],
                ]
                trials.append(values)
                out.writerow(
                    [
                        view,
                        int(correct),
                        d,
                        off.real,
                        off.imag,
                        delta.real,
                        delta.imag,
                        *np.round(values, 3),
                    ]
                )
                assert y < 332 and 695 <= x1 < 795

# Flag a regression if this range collapses into a universal contact
# or if the tip now reaches the long arm away from the curled heel.
assert len(trials) == 72
for candidate in ("heel39", "slide39_plate", "slide39_end"):
    values = np.asarray(trials)[:, 6 + list(fields).index(candidate)]
    assert values.min() < 0 < values.max()
assert np.asarray(trials)[:, 6 + list(fields).index("arm40")].max() < -14
