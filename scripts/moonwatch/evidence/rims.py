"""Measure loose 3861 wheels on the original 800 px service photographs.

python rims.py PHOTO_DIRECTORY NEW_RESULTS_DIRECTORY
Install NumPy, SciPy and Pillow. No network access or image output.
See REVISION-9.md for the original sources and the limits of this count.
"""

import argparse
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.signal import find_peaks

# Raw JPEG digests prevent accidental resampling or a switch to another crop.
PHOTOS = {
    "barrel": "32488b2e58d014d18b03ff57a791c6ddfe4248f5dd84ec2ef3d7e9afc54e323d",
    "ratchet": "677e7b045b8e4aaf0f9c106ead9018da47da064541873b8b1f1c1e7bc5d9c45e",
    "hour": "b4a0f9248ad9109911cb8d7dcc1d728bfff12b88de3c01577b83c4648038f965",
    "motion": "d3812c6b6aca53a543669639e550b42decb272bcdfe500d540752fb952ff9207",
    "hourWheel": "e9cfeba48098632b1a40b5859614da84d83d58d7d7aab2ed2bad031b672fa13d",
}
# Filename, approximate center and search annulus in pixels.
BANDS = {
    "barrel": ("barrel", 598, 234, 139, 182),
    "ratchet": ("ratchet", 185, 206, 115, 160),
    "motion": ("motion", 140, 216, 87, 135),
    "settingIdler": ("motion", 317, 337, 29, 60),
    "settingGear": ("motion", 550, 380, 29, 60),
    "hourWheel": ("hourWheel", 514, 216, 140, 196),
}
# The measurement never reads a model tooth count.
EXPECTED = {
    "barrel": 86,
    "ratchet": 56,
    "motion": 36,
    "settingIdler": 14,
    "settingGear": 14,
    "hourWheel": 48,
    "hourRecorder": 72,
}
N = 2880
angle = np.arange(N) * 2 * np.pi / N
direction = np.stack((np.cos(angle), np.sin(angle)))


def tips(signal, spacing, prominence):
    # Find peaks on the middle copy so that no end point is special.
    idx = find_peaks(np.tile(signal, 3), distance=spacing, prominence=prominence)[0]
    return idx[(idx >= N) & (idx < 2 * N)] - N


def residual(points, period):
    """Leave each tip out in turn, using the linear least-squares hat diagonal."""
    t = np.arange(len(points)) * 2 * np.pi / period
    design = np.column_stack(
        [np.ones(len(t)), np.sin(t), np.cos(t), np.sin(2 * t), np.cos(2 * t)]
    )
    q = np.linalg.qr(design, mode="reduced")[0]
    error = (points - q @ (q.T @ points)) / (1 - (q * q).sum(axis=1))[:, None]
    return np.sqrt(np.mean(np.sum(error**2, axis=1)))


def silhouette(name, images):
    key, x, y, lo, hi = BANDS[name]
    center = np.array([x, y])[:, None]
    radii = np.arange(lo, hi, 0.4)
    xy = center[:, None, :] + radii[None, :, None] * direction[:, None, :]
    values = map_coordinates(images[key][:, :, 2], xy[::-1], order=1)
    ratchet = name == "ratchet"
    for threshold in (165, 190, 210):
        dark = values < threshold
        assert np.all(dark.any(axis=0))
        radial = radii[::-1][np.argmax(dark[::-1], axis=0)]
        for sigma in (2.5, 3.0, 4.0) if ratchet else (1.5, 3.0):
            profile = gaussian_filter1d(radial, sigma, mode="wrap")
            idx = tips(
                profile, N / 90 if ratchet else N * 0.0032, 4 if ratchet else 1.2
            )
            points = (center + direction[:, idx] * profile[idx]).T
            yield (
                f"blue<{threshold} sigma={sigma}",
                idx,
                points,
                threshold == 190 and sigma == 3,
            )


def steel(image):
    # Low-contrast teeth on the steel register. Use integrated darkness across
    # the rim instead of a threshold. These points indicate angles on the
    # sampled ellipse, not independently measured radii or tooth profiles.
    origin = (
        np.array([[122.3], [246.0]]) + np.array([[85.0, 1.5], [1.5, 80.0]]) @ direction
    )
    xy = (
        origin[:, None, :]
        + np.arange(-8, 8, 0.25)[None, :, None] * direction[:, None, :]
    )
    for channel in [0, 2]:
        values = map_coordinates(image[:, :, channel], xy[::-1], order=1)
        for start in [10, 17, 24]:
            dark = -values[start : start + 25].sum(axis=0)
            signal = gaussian_filter1d(dark, 2, mode="wrap") - gaussian_filter1d(
                dark, N / 117, mode="wrap"
            )
            idx = tips(signal, N * 0.55 / 78, np.std(signal) * 0.45)
            yield (
                f"{'RGB'[channel]} band={start}",
                idx,
                origin[:, idx].T,
                channel == 2 and start == 17,
            )


def measure(folder, output):
    imgs = {}
    for key, digest in PHOTOS.items():
        f = folder / (key + ".jpg")
        if sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{f} does not match the reference JPEG")
        imgs[key] = np.asarray(Image.open(f).convert("RGB"), float)
    output.mkdir()
    with (
        (output / "rims.csv").open("w", newline="") as report,
        (output / "tips.csv").open("w", newline="") as samples,
    ):
        rows = csv.writer(report)
        pts = csv.writer(samples)
        rows.writerow(
            [
                "part",
                "method",
                "primary",
                "count",
                "min_step",
                "max_step",
                "loo_minus_one_px",
                "loo_px",
                "loo_plus_one_px",
            ]
        )
        pts.writerow(["part", "index", "angle_deg", "x_px", "y_px"])
        for name, expected in EXPECTED.items():
            tests = (
                steel(imgs["hour"])
                if name == "hourRecorder"
                else silhouette(name, imgs)
            )
            counts = []
            selected = 0
            for method, idx, p, primary in tests:
                n = len(idx)
                counts.append(n)
                steps = np.diff(np.r_[idx, idx[0] + N]) * n / N
                errors = [residual(p, n + j) for j in (-1, 0, 1)]
                rows.writerow(
                    [
                        name,
                        method,
                        int(primary),
                        n,
                        *[round(x, 4) for x in [steps.min(), steps.max(), *errors]],
                    ]
                )
                if primary:
                    selected += 1
                    assert n == expected and errors[1] < min(errors[0], errors[2]), (
                        name,
                        n,
                        errors,
                    )
                    for i, (a, (x, y)) in enumerate(zip(idx, p, strict=True)):
                        pts.writerow([name, i, a * 360 / N, round(x, 3), round(y, 3)])
            print(name, counts)
            assert selected == 1 and counts.count(expected) >= len(counts) - 1


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("photos", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    measure(args.photos, args.output)
