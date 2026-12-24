"""Cross-check the cam and hammer states in independently framed casebacks.

Inputs are manual player or photo crop picks. Measurements use top-left pixel
origin. Each interval varies every coordinate by a pixel in both directions.
"""

import csv
import sys
from itertools import product

import numpy as np

# Cam screw, brake screw, index pin, hammer pivot, hammer point beside brake.
picks = {
    "upright crop 730x730": [
        [354, 595],
        [365, 503],
        [337, 633],
        [268, 619],
        [294, 464],
    ],
    "Beans and Bezels 13 s 967x544": [
        [379.5, 205],
        [421.5, 235],
        [373, 184],
        [390, 159],
        [458.5, 212],
    ],
    "webChronos 241 s 967x544": [
        [631, 360],
        [577, 326],
        [639, 387],
        [616, 417],
        [527, 352],
    ],
    "webChronos 246.6 s 967x544": [
        [633, 357],
        [579, 321],
        [651, 380],
        [618, 413],
        [551, 330],
    ],
}


# A local direction rather than a pose fit. Both ratios remove only roll and scale.
def angles(points):
    c, b, p, h, a = (points[..., 0] + 1j * points[..., 1]).T
    return np.degrees(np.angle(np.array([(p - c) / (b - c), (a - h) / (b - c)])))


steps = np.array(list(product((-1, 1), repeat=10))).reshape((-1, 5, 2))
writer = csv.writer(sys.stdout)
writer.writerow(
    [
        "view",
        "angle_relative_brake",
        "degrees",
        "min_pixel_perturbation",
        "max_pixel_perturbation",
    ]
)
for name, marks in picks.items():
    base = angles(np.array(marks))
    span = angles(steps + marks)
    for key, center, row in zip(["cam pin", "hammer point"], base, span):
        writer.writerow([name, key, *np.round([center, min(row), max(row)], 3)])
