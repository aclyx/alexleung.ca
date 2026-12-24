"""Transfer the ruby center into two dial-side photographs of the empty plate.

The marked features are in the 800-pixel dtk photographs. This is a check on
the proxy used at 271 and 291 seconds, not an independent watch or a new fit
to the movement. The observations are approximate. Depth is not corrected.
"""

import csv
import sys
from itertools import combinations

import numpy as np

# Columns: installed ruby (4), hammer and recorder (39), setting wheels (42).
# Use the fixed landmarks around the opening. The protruding center arbor
# and other moving parts are poor anchors for the plate surface.
marks = np.array(
    [
        [[304, 299], [298, 289], [297, 292]],
        [[271, 235], [265, 221], [265, 224]],
        [[439, 156], [446, 141], [443, 142]],
        [[477, 267], [478, 259], [475, 263]],
        [[190, 161], [169, 130], [170, 133]],
        [[227, 312], [215, 300], [216, 303]],
        [[163, 352], [150, 341], [151, 346]],
        [[598, 212], [605, 194], [603, 199]],
        [[238, 123], [218, 90], [219, 93]],
        [[340, 107], [334, 76], [331, 78]],
        [[401, 114], [402, 84], [400, 87]],
        [[579, 276], [584, 272], [580, 276]],
    ],
    float,
)
# The third dial-side view has no cover. Check that the right-hand
# features refer to the same plate bearings before including them.
ruby = np.array([392.0, 447.0, 1.0])
output = csv.writer(sys.stdout)
output.writerow(
    [
        "photo",
        "controls",
        "aperture_x",
        "aperture_y",
        "predicted_x",
        "predicted_y",
        "offset_px",
        "residual_rms_px",
        "leave_two_low",
        "leave_two_high",
    ]
)
for col, name, target in [(1, "hourPlate", [400, 471]), (2, "motionPlate", [399, 469])]:
    eligible = list(range(11 if col == 2 else 12))
    points = np.column_stack((marks[:, 0], np.ones(len(marks))))

    def fit(keys, points=points, col=col, target=target):
        a = points[keys]
        b = marks[keys, col]
        matrix = np.linalg.lstsq(a, b, rcond=None)[0]
        center = ruby @ matrix
        return (
            center,
            np.linalg.norm(center - target),
            np.sqrt(np.mean(np.sum((a @ matrix - b) ** 2, axis=1))),
        )

    p, gap, rms = fit(eligible)
    gaps = [fit(list(keep))[1] for keep in combinations(eligible, len(eligible) - 2)]
    output.writerow(
        [
            name,
            len(eligible),
            *target,
            *[round(t, 3) for t in (*p, gap, rms, min(gaps), max(gaps))],
        ]
    )
