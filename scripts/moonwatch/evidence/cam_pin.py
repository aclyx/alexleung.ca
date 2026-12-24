"""Compare the cam pin against its own pivot opening in three static views.

Run with the straight PNG, oblique uncased JPEG and steel reverse panda JPEG
in that order. See CONTROLS.md for links. Read-only, no model inputs.
"""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares


# Coordinates refer to the image crops in CONTROLS.md. Each seed gives
# center x, y and two radii. The last pair describes the register baseline.
SAMPLES = [
    ("Straight", "508f663d11c3fde86b6c2eef3a42b6a0595cfd2555882d85c3bfcf8985e0954d",
     (435, 608, 730, 730), (354, 595, 26, 26), (338, 632, 7.7, 7.7), (343, 0)),
    ("Uncased", "b7d603118cb453fc05b3baf2e5c5f4ecffd3779d85874ec3c372eeac632d665c",
     (345, 335, 520, 450), (510, 698, 37, 33), (469, 734, 11, 9.2), (474, 6)),
    ("Panda", "01a0b3b4d691aa6f952c2570fead7838a7884e4f7106607eef770904c59b94d1",
     (208, 240, 624, 624), (310, 456, 16.5, 18), (300, 482, 4.7, 5.3), (210.46, -2.43)),
]


def crop(file, name, box):
    image = Image.open(file).convert("L")
    if name == "Panda":
        image = image.transpose(Image.Transpose.ROTATE_90).resize(
            (1100, 1100), Image.Resampling.LANCZOS)
    x, y, w, h = box
    image = image.crop((x, y, x+w, y+h))
    if name == "Uncased":
        image = image.resize((2*w, 2*h), Image.Resampling.LANCZOS)
    return np.asarray(image, float)


def fit(image, seed, span):
    x, y, a, b = seed
    angles = np.arange(96) * 2 * np.pi / 96
    radii = np.linspace(1-span, 1+span, 81)
    xy = np.array([x, y]) + np.column_stack(
        [a*np.cos(angles), b*np.sin(angles)])[:, None, :] * radii[None, :, None]
    intensity = map_coordinates(image, xy[..., ::-1].T, order=1).T
    i = np.argmin(intensity, axis=1)
    # Ignore rays that reach a minimum on the boundary or lack contrast.
    ok = (i > 0) & (i < len(radii)-1) & (np.ptp(intensity, axis=1) > 5)
    if ok.sum() < 56:
        raise ValueError("Insufficient visible contour")
    points = xy[np.arange(96), i][ok]

    def residual(v):
        cx, cy, rx, ry, cross = v
        u, w = ((points-[cx, cy]) / [rx, ry]).T
        return (np.sqrt(u*u+w*w+cross*u*w)-1)*min(rx, ry)

    v = np.array([*seed, 0.])
    limits = np.array([2.5, 2.5, .3*a, .3*b, .25])
    solve = least_squares(residual, v, bounds=(v-limits, v+limits),
                          loss="soft_l1", f_scale=.3)
    cx, cy, rx, ry, cross = solve.x
    q = np.array([[1/rx**2, cross/(2*rx*ry)], [cross/(2*rx*ry), 1/ry**2]])
    eig, axes = np.linalg.eigh(q)
    # Transform the projected rim to a unit circle in the local affine plane.
    return np.array([cx, cy]), (axes*np.sqrt(eig)) @ axes.T


def bearing(delta):
    return np.degrees(np.arctan2(delta[1], delta[0]))


def measure(file, sample):
    name, expected, box, screw, pin, baseline = sample
    if sha256(file.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected input for {name}")
    image = crop(file, name, box)
    results = []
    for blur in (.65, .85, 1.05):
        grey = gaussian_filter(image, blur)
        for span in (.20, .24, .28):
            pivot, undo = fit(grey, screw, span)
            point, _ = fit(grey, pin, span+.08)
            raw = bearing(point-pivot)
            angle = bearing(undo @ (point-pivot)) - bearing(undo @ baseline)
            results.append(angle)
            if blur == .85 and span == .24:
                print(name, "pivot", pivot.round(2), "pin", point.round(2),
                      f"raw {raw:.2f} deg")
    print(f"  local estimate {np.median(results):.2f} deg, "
          f"spread {min(results):.2f} to {max(results):.2f}")
    # Stress test only. Move the two centers by one native pixel each
    # in opposite directions. Do not interpret this as a confidence interval.
    grey = gaussian_filter(image, .85)
    pivot, undo = fit(grey, screw, .24)
    point, _ = fit(grey, pin, .32)
    native = {"Straight": 1, "Uncased": 2, "Panda": 1100/2100}[name]
    angles = np.arange(360)*np.pi/180
    errors = 2*native*np.stack([np.cos(angles), np.sin(angles)])
    trials = bearing(undo @ ((point-pivot)[:, None]+errors)) - bearing(undo @ baseline)
    print(f"  opposing 1 px shifts {min(trials):.2f} to {max(trials):.2f} deg")
    return np.median(results)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Pass speed06.png speed04.jpg mono05.jpg")
    straight, uncased, panda = [measure(Path(f), s)
                                 for f, s in zip(sys.argv[1:], SAMPLES)]
    print(f"Uncased minus straight {uncased-straight:.2f} deg")
    print(f"Uncased minus steel reverse panda {uncased-panda:.2f} deg")
