"""Exploratory image-line measurement. Optional arguments are SMZDM 9 and 4."""

import argparse
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image


def measure(gray, center, angle, shift, threshold):
    # Pixel centers have integer coordinates, with Y increasing downwards.
    a = np.deg2rad(angle)
    axis = np.array([np.cos(a), np.sin(a)])
    origin = center + shift * np.array([-axis[1], axis[0]])
    t = np.arange(-6000, 6001) / 100
    x, y = (origin + t[:, None] * axis).T
    i, j = np.floor([x, y]).astype(int)
    dx, dy = x - i, y - j
    top = gray[j, i] * (1 - dx) + gray[j, i + 1] * dx
    bottom = gray[j + 1, i] * (1 - dx) + gray[j + 1, i + 1] * dx
    metal = top * (1 - dy) + bottom * dy >= threshold
    crossings = t[:-1][metal[:-1] != metal[1:]] + 0.005
    # Dark slot containing the pick, bright strip, then the dark notch.
    if metal[len(t) // 2] or not np.any(crossings < 0) or sum(crossings > 0) < 2:
        raise ValueError((angle, shift, threshold, crossings))
    left = crossings[crossings < 0][-1]
    right, root = crossings[crossings > 0][:2]
    return root - right, right - left


def report(path, size, center, angle, thresholds):
    with Image.open(path) as image:
        assert image.size == size, (path, image.size, size)
        gray = np.asarray(image.convert("L"), dtype=float)
    strip, slot = measure(gray, center, angle, 0, thresholds[1])
    ratios = []
    for delta, shift, threshold in product((-3, 0, 3), (-1, 0, 1), thresholds):
        width, length = measure(gray, center, angle + delta, shift, threshold)
        ratios.append(width / length)
    print(f"{path}: {strip:.2f} / {slot:.2f} px = {strip/slot:.3f}, "
          f"sensitivity {min(ratios):.3f}–{max(ratios):.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smzdm9", type=Path)
    parser.add_argument("--smzdm4", type=Path)
    args = parser.parse_args()
    report(Path(__file__).with_name("72-operating-lever.png"), (1200, 911),
           (778.2, 265.4), 178, (95, 135, 165))
    if args.smzdm9:
        report(args.smzdm9, (1000, 784), (696.4, 398.8), 123, (95, 135, 175))
    if args.smzdm4:
        report(args.smzdm4, (748, 1000), (285.05, 393.45), 24, (45, 65, 85))
