"""Track visible features on the same 3861 during two consecutive presses.
Usage: python3 operating_trace.py /path/to/frames > /path/to/operating.csv
Use player stills from the webChronosTV rear sequence at 967 by 544.
"""

import csv
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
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


def track(t):
    frame = load(directory / ("sweep-" + format(t, ".6g") + ".png"))
    cam = match(base, frame, 631, 360, 13, 14)
    brake = match(base, frame, 577, 326, 11, 14)
    pin = match(base, frame, 639, 387, 4, 17)
    # Seek a bright-to-dark boundary in the strip beside the cam.
    # Restrict to four rows where the lower plate does not mask it.
    rows, cols = np.mgrid[2:6, -47:-23]
    band = map_coordinates(frame, [cam[1] + rows, cam[0] + cols])
    slope = -gaussian_filter1d(band, 0.9, order=1, axis=1)
    x = cols[0, slope.argmax(axis=1)]
    blur = slope.max(axis=1).min()
    edge = np.median(x) if blur >= 12 else np.nan
    # Removing the instantaneous screw baseline also removes roll.
    angle = np.degrees(
        np.angle(complex(*(pin - cam)[:2]) / complex(*(brake - cam)[:2]))
    )
    return [t, *cam, *brake, *pin, *(pin - cam)[:2], angle, edge, blur]


writer = csv.writer(sys.stdout)
writer.writerow(
    [
        "time_s",
        "cam_x",
        "cam_y",
        "cam_match",
        "brake_x",
        "brake_y",
        "brake_match",
        "pin_x",
        "pin_y",
        "pin_match",
        "pin_dx",
        "pin_dy",
        "pin_angle_relative_brake",
        "edge_dx",
        "weakest_gradient",
    ]
)
for start, count in [(239.25, 28), (241.6, 86)]:
    for index in range(count):
        writer.writerow(np.round(track(start + 0.04 * index), 4))
