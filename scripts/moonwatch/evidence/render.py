"""Measure the simulated travel in the delivered 1440 x 960 recording.

For this exact video only. The fixed camera, wheel colours and regions are
specific to the rendered Clutch view. No clock, pose or scene data are read.
Run python scripts/moonwatch/evidence/render.py Clutch-3861.mp4
"""
import subprocess
import sys

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares


def center(image, x, y, radius, exclude):
    # Fit the outer envelope independently of spoke and label positions.
    a = np.linspace(-np.pi, np.pi, 1800, endpoint=False)
    for direction in exclude:
        a = a[np.cos(a - direction) < 0.88]
    unit = np.stack([np.cos(a), np.sin(a)])
    distance = np.arange(radius - 14, radius + 12, 0.25)
    samples = np.array([x, y])[:, None, None] + unit[:, :, None] * distance
    red, blue = [map_coordinates(image[:, :, i], samples[::-1], order=1,
                                  output=float) for i in (0, 2)]
    mask = (red > 92) & (red - blue > 28)
    outer = np.max(mask * distance, axis=1)
    valid = (outer > 0) & (outer < distance[-1])
    boundary = (unit * outer)[:, valid]
    if valid.sum() < 800:
        raise ValueError("Insufficient exposed arcs")
    # Symmetrical tooth crests alternate with valleys. Fit the middle.
    def residual(params):
        dx, dy, r = params
        return np.hypot(boundary[0] - dx, boundary[1] - dy) - r
    dx, dy, _ = least_squares(residual, [0, 0, radius], loss="soft_l1").x
    return np.array([x + dx, y + dy])


def travel(filename):
    # Eight evenly timed samples of each steady state at the same framing.
    results = []
    for state, first in [("open", 22), ("engaged", 394), ("stopped", 436)]:
        offsets = []
        for n in range(first, first + 16, 2):
            raw = subprocess.check_output([
                "ffmpeg", "-loglevel", "error", "-ss", f"{n * 0.03:.3f}",
                "-i", filename, "-threads", "1", "-frames:v", "1", "-pix_fmt", "rgb24",
                "-f", "rawvideo", "pipe:1",
            ])
            img = np.frombuffer(raw, np.uint8).reshape(960, 1440, 3)
            drive = center(img, 662, 358, 123, [2.27])
            coupling = center(img, 523, 520, 91, [-0.86, -2.31])
            offsets.append(coupling - drive)
        angles = np.degrees(np.arctan2(*np.array(offsets).T[::-1]))
        results.append(np.median(angles))
        print(f"{state}: median bearing {results[-1]:.3f}°, "
              f"range {angles.min():.3f}° to {angles.max():.3f}°")
    swing = results[1] - results[0]
    print(f"Rendered swing {swing:.3f}°, return error {results[2]-results[0]:.3f}°")
    return swing


if __name__ == "__main__":
    travel(sys.argv[1])
