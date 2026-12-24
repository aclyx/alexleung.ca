"""Check visible arcs and two jewels. Usage: python photographs.py A B C"""
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.optimize import least_squares

A = np.array([[1.78455785, .69323746], [-.86696167, 1.93461616]])
B = np.array([[1.88955229, -.06973271], [-.00994651, 1.72433933]])
SAMPLES = 1440
HASHES = [
    "190bcc3317e9dcc54fc9d0f71be4418945f25a02829d8c3cbcff67f1b27534da",
    "bfa439494a9f2b66a84a49a2fc2c2d289f68c149a90920f0fa3986b8244ab113",
    "07f4ef4bf8eb7c611430e3972830b2b61a200a84186fba3dfe35afe9e8cdd45f",
]


def photo(path, expected):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected source file {path}")
    return Image.open(path).convert("RGB")


def scan(image, matrix, center, radius, sector, band):
    """Unwrap a family of rectified circles back in the raw photo.

    A sector masks occlusions. Return the peak cycles per revolution in
    four different radial bands to expose sensitivity to sampling depth.
    """
    angles = np.arange(SAMPLES) * (2 * np.pi / SAMPLES)
    offsets = np.column_stack([np.cos(angles), np.sin(angles)]) @ np.linalg.inv(matrix)
    xy = center + (radius + np.arange(-20, 21)[:, None, None]) * offsets
    rgb = np.asarray(image, float)
    contrast = rgb[:, :, 0] - .25 * rgb[:, :, 2]
    y = map_coordinates(contrast, np.moveaxis(xy[:, :, ::-1], -1, 0), order=3)
    y -= gaussian_filter1d(y, 22, axis=1, mode="wrap")
    mask = np.zeros(SAMPLES)
    mask[slice(*sector)] = 1
    power = np.abs(np.fft.rfft(y * mask, axis=1)) ** 2
    return [int(np.argmax(power[i:j, slice(*band)].mean(axis=0)) + band[0])
            for i, j in [(10, 24), (13, 19), (16, 22), (19, 25)]]


def drive_check(image, matrix, radius):
    """Fit gradients of the uncased drive rim before measuring its tooth period.

    Retain three starting radii. The strongest result is sensitive to a few
    pixels of uncertainty in this heavily foreshortened view.
    """
    angle = np.arange(SAMPLES) * 2 * np.pi / SAMPLES
    dirs = np.column_stack([np.cos(angle), np.sin(angle)])
    offsets = np.arange(-20, 21)
    origin = np.array([223.5, 140.])
    rgb = np.asarray(image, float)

    def sample(center, r, transform):
        xy = center + (r + offsets[:, None, None]) * (dirs @ np.linalg.inv(transform))
        channels = np.moveaxis(xy[:, :, ::-1], -1, 0)
        return map_coordinates(.85*rgb[:, :, 0] - .3*rgb[:, :, 2], channels, order=3)

    gradient = gaussian_filter1d(-sample(origin, radius, matrix), 2, order=1, axis=0)
    peaks = np.argmax(gradient * np.exp(-(offsets[:, None]/9)**2), axis=0)
    keep = gradient.max(axis=0) > 5
    shape = np.column_stack([dirs, np.ones(SAMPLES), np.cos(2*angle), np.sin(2*angle)])
    fitted = least_squares(lambda p: shape[keep] @ p - offsets[peaks[keep]],
                           np.zeros(5), loss="soft_l1", f_scale=2)
    x, y, dr, u, v = fitted.x
    r = radius + dr
    center = origin + np.array([x, y]) @ np.linalg.inv(matrix)
    corrected = matrix @ np.linalg.inv([[1+u/r, v/r], [v/r, 1-u/r]])
    rim = sample(center, r, corrected)[17:24]
    residual = rim - gaussian_filter1d(rim, 13, axis=1, mode="wrap")
    power = np.mean(np.abs(np.fft.rfft(residual, axis=1))**2, axis=0)
    return int(44 + np.argmax(power[44:106]))


def fit(name, controls, target, pivots):
    src = np.array([x for x, _ in controls])
    dst = np.array([y for _, y in controls])
    matrix = np.linalg.lstsq(np.c_[src, np.ones(len(src))], dst, rcond=None)[0]
    points = np.c_[target, np.ones(len(target))] @ matrix
    print(name, "matrix", matrix.round(8), "projected points", points.round(2),
          "offsets per 1000", np.linalg.norm(points - pivots, axis=1).round(2))


    return matrix


def main(paths):
    if len(paths) != 3:
        raise SystemExit(__doc__)
    a, b, c = [photo(path, h) for path, h in zip(paths, HASHES)]
    a = a.transpose(Image.Transpose.ROTATE_180).crop((130, 0, 790, 550))
    b = b.crop((330, 240, 1010, 960))
    print("Rim spectra, estimated cycles per full turn")
    for label, args in [
        ("A minute", (a, A, (258, 318), 91, (21, 414), (20, 48))),
        ("B minute", (b, B, (205, 366), 90, (500, 825), (20, 48))),
        ("A coupling", (a, A, (470, 322), 80, (373, 1440), (38, 100))),
        ("B coupling", (b, B, (408, 462), 83, (477, 788), (38, 100))),
        ("A drive", (a, A, (498, 236), 114, (10, 1430), (38, 100))),
    ]:
        print(label, scan(*args))
    # Coordinates in C are manual picks, zero based, at native resolution.
    print("C native pixels", c.size)
    fit("Upper bridge", [
        ((106, 71), (249, 500)), ((165, 104), (500, 500)),
        ((164, 42), (318, 311))],
        [[151.5, 72.5], [158.5, 86.5]], [[378, 428], [434, 458]])
    plane = fit("Lower plane", [
        ((244, 72), (593, 207)), ((88, 173), (489, 821)),
        ((308, 119), (891, 236)), ((226, 13), (364, 48)),
        ((64, 65), (101, 522)), ((205, 192), (855, 683))],
        [[259, 126]], [[772, 350]])
    print("C drive, varying starting radius",
          [drive_check(c, plane[:2], r) for r in (112, 116, 120)])


if __name__ == "__main__":
    main(sys.argv[1:])
