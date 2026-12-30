"""Check two held-out tooth tips in the runner port, Bilibili 07:01.

Use ref-040.jpg from pdfimages -j on the 26-page audit. Coordinates are
pixel centers with (0, 0) at upper left. No watch dimensions enter the fit.
"""

import itertools
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.optimize import least_squares


def ray(angle):
    return np.stack((np.cos(angle), np.sin(angle)), axis=-1)


def sample(channel, points):
    return map_coordinates(channel, np.moveaxis(points[..., ::-1], -1, 0), order=1)


def cross(channel, level, origin, directions, steps):
    points = origin + directions[..., None, :] * steps[:, None]
    values = sample(channel, points)
    i = (values < level).argmax(axis=-1)
    before = np.take_along_axis(values, (i - 1)[..., None], axis=-1)[..., 0]
    after = np.take_along_axis(values, i[..., None], axis=-1)[..., 0]
    frac = (before - level) / np.where(i == 0, 1, before - after)
    return np.where(i == 0, np.nan, steps[i - 1] + (steps[1] - steps[0]) * frac)


def crowns(channel, level, band):
    # The rough center and size only select search windows. The fit below
    # is free to translate, shear, turn and scale the tip circle.
    origin = np.array([401, 281])
    theta = np.radians(np.arange(20) * 18)[:, None] + np.linspace(-0.125, 0.125, 121)
    directions = ray(theta) * [64, 57]
    height = cross(channel, level, origin, directions, np.arange(0.83, 1.15, 0.0025))
    picks = np.full((20, 2), np.nan)
    for i, h in enumerate(height):
        valid = np.flatnonzero((h > 0.91) & (h < 1.07))
        if valid.size < 3:
            continue
        # Split at occlusions. Take the segment nearest the search ray,
        # then take the midpoint of the angular band near the peak.
        pieces = np.split(valid, np.flatnonzero(np.diff(valid) > 1) + 1)
        arc = min(pieces, key=lambda a: abs(a - 60).mean())
        top = h[arc].max()
        angle = theta[i, arc[h[arc] >= top - band]].mean()
        picks[i] = origin + ray(angle) * [64, 57] * top
    return picks


def transfer(red, chroma, threshold, yellow, band):
    # Lower teeth face a dark field. The four near the top have a bright
    # background. Neither the port nor the two trial tips constrain the fit.
    observed = crowns(red, threshold, band)
    observed[15:19] = crowns(chroma, yellow, band)[15:19]
    design = np.c_[ray(np.radians(np.arange(20) * 18)), np.ones(20)]
    use = np.isfinite(observed[:, 0])
    use[[10, 11, 12, 13, 14, 19]] = False
    assert use.sum() >= 11

    def residual(v):
        return (design[use] @ v.reshape(3, 2) - observed[use]).ravel()

    fit = least_squares(residual, [64, 0, 0, 57, 401, 281], loss="soft_l1", f_scale=0.5)
    predicted = design @ fit.x.reshape(3, 2)
    errors = np.linalg.norm(predicted - observed, axis=1)
    assert np.isfinite(errors[12:14]).all()
    return predicted, observed, errors, use


def runner(red):
    # Follow local angular contrast in a narrow annulus. This does not
    # assume a tooth count or require identifying each fine tooth.
    theta = np.radians(np.arange(3600) / 10)
    steps = np.arange(0.80, 1.20, 0.002)
    offsets = ray(theta) * [115, 101]
    points = [284, 194] + offsets[:, None, :] * steps[:, None]
    v = sample(red, points)
    high = v - gaussian_filter1d(v, 9, axis=0, mode="wrap")
    strength = np.sqrt(gaussian_filter1d(high**2, 12, axis=0, mode="wrap"))
    idx = np.argmax(strength, axis=1)
    use = (steps[idx] > 0.94) & (steps[idx] < 1.04) & (strength.max(axis=1) > 9)
    picks = points[use, idx[use]]

    def residual(v):
        dx, dy, a, b, skew = v
        x, y = (picks - [dx, dy]).T
        return (np.hypot((x + y * skew) / a, y / b) - 1) * a

    fit = least_squares(residual, [284, 194, 115, 101, 0], loss="soft_l1", f_scale=0.35)
    x, y, a, b, skew = fit.x
    return np.array([x, y]), np.array([[1, skew], [0, a / b]])


def port(red, threshold, correction):
    # Use the upper arc and left wall. Exclude the gold spots and glare
    # around the dark circular feature in the lower part of the port.
    theta = np.radians(np.r_[147:219, 244:375])
    directions = ray(theta) * [29, 26]
    origin = [343, 225]
    height = cross(red, threshold, origin, directions, np.arange(1.25, 0.80, -0.001))
    points = origin + directions * height[:, None]
    picks = points[np.isfinite(height)]

    def residual(v):
        return np.linalg.norm((picks - v[:2]) @ correction.T, axis=1) - v[2]

    fit = least_squares(residual, [342, 225, 29], loss="soft_l1", f_scale=0.5)
    return fit.x[:2]


def angle(vector):
    return np.degrees(np.arctan2(vector[1], vector[0]))


def main(path):
    digest = "aeaed242fed94636f0589bac3ec7957006ecde25bb78744d9d85ba4589471364"
    assert sha256(path.read_bytes()).hexdigest() == digest
    with Image.open(path) as image:
        red, _, blue = np.asarray(image.convert("RGB"), float).transpose(2, 0, 1)
    chroma = red - blue
    predicted, observed, errors, use = transfer(red, chroma, 130, 50, 0.02)
    print("Controls", np.flatnonzero(use), "median / p90", np.percentile(errors[use], [50, 90]))
    print("Predicted, observed", predicted[12:14], observed[12:14])
    cases = [
        transfer(red, chroma, *choice)
        for choice in itertools.product((110, 130, 150, 170), (35, 50, 65), (0.015, 0.02, 0.025))
    ]
    held = np.array([case[2][12:14] for case in cases])
    print("Held-out min, median, max", np.percentile(held, [0, 50, 100], axis=0))
    wrong = min(
        np.linalg.norm(p[np.arange(20) != j] - o[j], axis=1).min()
        for p, o, _, _ in cases for j in (12, 13)
    )
    assert held.max() < wrong
    print("Distance to closest wrong tooth", wrong)
    center, correction = runner(red)
    marks = [port(red, t, correction) for t in (100, 120, 145, 165)]
    angles = [angle(correction @ (mark - center)) for mark in marks]
    print("Runner center, local rectification", center, correction)
    print("Port center min / max", np.min(marks, axis=0), np.max(marks, axis=0))
    print("Port clockwise from rectified image right", min(angles), max(angles))
    print("Port radius from runner axis, px", np.linalg.norm((marks - center) @ correction.T, axis=1))
    for x, y in [(350, 249), (364, 239), (419, 282), (333, 222), (354, 218)]:
        print("Median red minus blue", x, y, np.median(chroma[y - 1:y + 2, x - 1:x + 2]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
