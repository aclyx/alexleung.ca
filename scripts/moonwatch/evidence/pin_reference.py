"""Measure the elongated red feature on the loose DTK 22 balance.

Run python pin_reference.py /path/to/img-038.jpg with NumPy and Pillow.
Use the 800 px JPEG from the article PDF. Pixel centers are half-integers.
The dark lines and outer edges are alternate readings of the same image.
Neither identifies a loaded contact face or a factory dimension.
"""

import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image

DIGEST = "81055d26b285d2eb386cf7b4d27eb725d664df84b5d7dc0f3eca000efdb4584e"
ANGLES = 138.6 + np.arange(-2, 3)  # degrees from +X toward image +Y
RADII = np.arange(32, 34.01, 0.25)  # nine sections clear of the broad base
V = np.arange(-10, 10.001, 0.05)
LEVELS = (80, 95, 110, 125)


def sample(gray, xy):
    x, y = (xy - 0.5).T
    i, j = x.astype(int), y.astype(int)
    a, b = x - i, y - j
    top = gray[j, i] * (1 - a) + gray[j, i + 1] * a
    bottom = gray[j + 1, i] * (1 - a) + gray[j + 1, i + 1] * a
    return (1 - b) * top + b * bottom


def widths(profile):
    # Bracket the two dark lines on either side of the central reflection.
    left = (V >= -5.7) & (V <= -1.95)
    right = (V >= 0.75) & (V <= 4.2)
    lo = V[left][np.argmin(profile[left])]
    hi = V[right][np.argmin(profile[right])]
    # Compare their spacing with the steepest outward rises nearby.
    gradient = np.gradient(profile)
    left = (V < lo) & (V > lo - 3.5)
    right = (V > hi) & (V < hi + 3.5)
    a = V[left][np.argmin(gradient[left])]
    b = V[right][np.argmax(gradient[right])]
    out = [hi - lo, b - a]
    for level in LEVELS:
        # First bright sample outside each dark line.
        x = V[(V < lo) & (profile > level)]
        y = V[(V > hi) & (profile > level)]
        out.append(y[0] - x[-1])
    return out


def measure(gray, angle, dx, dy):
    origin = np.array([309 + dx, 202 + dy])
    a = np.radians(angle)
    along = np.array([np.cos(a), np.sin(a)])
    across = V[:, None] * np.array([-along[1], along[0]])
    scans = [sample(gray, origin + r * along + across) for r in RADII]
    return np.median([widths(row) for row in scans], axis=0)


def scales():
    # Semiaxes in native px and roll in degrees from oscillator_fit.py RIMS.
    # Keep its two rim thickness assumptions. Estimate the in-plane transverse
    # scale and the contribution from a full 0.087 model mm axial thickness.
    rims = [
        (203.894, 189.302, -2.785),
        (203.179, 188.060, -2.110),
        (202.431, 186.817, -1.629),
    ]
    radius = 5.56
    for (major, minor, roll), half, angle in product(rims, (0, 0.215), ANGLES):
        tilt = minor / major
        tilt -= half * np.sqrt(1 - tilt**2) / radius
        a = np.radians(angle - roll)
        scale = major / radius
        yield (
            scale * np.hypot(np.sin(a), tilt * np.cos(a)),
            scale * 0.087 * np.sqrt(1 - tilt**2) * abs(np.cos(a)),
        )


def main(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected DTK 22, the original 800 px img-038.jpg")
    gray = np.asarray(Image.open(path).convert("RGB")) @ [0.299, 0.587, 0.114]
    print("Pixel spans, median of nine sections per fit")
    print("Origin   dark lines   gradient   gray thresholds", *LEVELS)
    for label, offsets in [("fixed", [0]), ("jitter", [-0.5, 0, 0.5])]:
        rows = [measure(gray, *p) for p in product(ANGLES, offsets, offsets)]
        bounds = np.round([np.min(rows, axis=0), np.max(rows, axis=0)], 3)
        print(label, len(rows), "fits, min / max")
        print(bounds)
    scale, axial = np.array(list(scales())).T
    print("Transverse px per model mm", np.round([min(scale), max(scale)], 3))
    for width in (0.18172, 0.25016):
        print(
            width,
            "model mm in plane, px",
            np.round(width * np.array([min(scale), max(scale)]), 3),
        )
    print("Axial span before bevel, px", np.round([min(axial), max(axial)], 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    main(parser.parse_args().image)
