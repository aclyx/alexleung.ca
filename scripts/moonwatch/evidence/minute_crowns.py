"""Check the shape of exposed minute counter teeth in the 07:01 service print.

Use the original 891 by 501 print exported from the geometry audit. A
threshold on yellow separates the visible upper edge from the steel plate.
The staff projects above this plane, so do not center the ellipse on it.
"""

import argparse
from itertools import product
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image
from scipy.ndimage import map_coordinates

from assembly import MODEL
from chrono_bridge import axis, solids


# Both old and new profiles meet the rim within this angular offset.
# Compare the height lost from the crown at equal angles on each side.
OFFSET = 0.018


def image_sags(rgb, cutoff=36, shift=0, scale=1):
    # Seven consecutive, exposed teeth up to the hammer. Approximate
    # ellipse on the counter rim itself. Axes are in source pixels.
    centers = np.array([193, 205, 216, 228, 239, 249, 260])
    a = np.deg2rad(centers[:, None] + np.linspace(-4, 4, 161))
    samples = np.linspace(0.89, 1.16, 136)
    x = 537 + shift + (95 * scale * np.cos(a) - 2 * np.sin(a))[..., None] * samples
    y = 240 + (82 * scale * np.sin(a) - 2 * np.cos(a))[..., None] * samples
    r, g, b = [map_coordinates(ch, [y, x], order=1) for ch in rgb.transpose(2, 0, 1)]
    yellow = (np.minimum(r, g) - b) * np.minimum(g / 100, 1)
    idx = np.maximum(1, np.argmax(yellow < cutoff, axis=2))
    # Interpolate first outward threshold crossings. Very low initial
    # values at the sides of the window remain below the top selection.
    inner = np.take_along_axis(yellow, idx[..., None] - 1, axis=2)[..., 0]
    outer = np.take_along_axis(yellow, idx[..., None], axis=2)[..., 0]
    t = np.clip((inner - cutoff) / np.maximum(inner - outer, 1e-6), 0, 1)
    edges = samples[idx - 1] + t * (samples[1] - samples[0])
    sag = []
    for angles, radius in zip(a, edges, strict=True):
        mid = angles[radius > radius.max() - 0.02].mean()
        assert angles[0] < mid - OFFSET < mid + OFFSET < angles[-1]
        low, peak, high = np.interp(mid + np.array([-OFFSET, 0, OFFSET]), angles, radius)
        sag.append(1 - (low + high) / (2 * peak) * np.cos(OFFSET))
    return np.array(sag)


def mesh_sags(path):
    scene = trimesh.load_scene(path, process=False)
    (gear,) = solids(scene, "counter", "gold")
    points = gear.vertices[:, :2] - axis(scene, "counter")
    radii = np.linalg.norm(points, axis=1)
    angles = np.arctan2(points[:, 1], points[:, 0])
    tips = angles[radii > radii.max() - 1e-5]
    phase = np.angle(np.mean(np.exp(30j * tips))) / 30
    result = []
    for i in range(30):
        turn = phase + i * np.pi / 15
        delta = np.angle(np.exp(1j * (angles - turn)))
        mask = (abs(delta) < 0.05) & (radii > 2.2)
        a, h = delta[mask], radii[mask]
        u, v = h * np.cos(a), h * np.sin(a)
        order = np.argsort(a)
        # A ray crosses the side where the perpendicular coordinate
        # changes sign. Interpolate the coordinate along the tooth axis.
        left, peak, right = [
            np.interp(0, (v - u * np.tan(q))[order], u[order])
            for q in [-OFFSET, 0, OFFSET]
        ]
        result.append(1 - (left + right) / (2 * peak))
    assert np.ptp(result) < 1e-5
    return np.median(result)


def check(photo, path):
    rgb = np.asarray(Image.open(photo).convert("RGB"), dtype=float)
    assert rgb.shape == (501, 891, 3)
    sag = mesh_sags(path)
    print("Exported median normalized sag", sag)
    print("Seven cuts", image_sags(rgb))
    cases = np.array([
        image_sags(rgb, *args)
        for args in product([30, 36, 42], [-2, 0, 2], [0.98, 1, 1.02])
    ])
    medians = np.median(cases, axis=1)
    print("27 median sags", medians.min(), medians.max())
    error = np.abs(cases - sag).mean(axis=1)
    chord = np.abs(cases).mean(axis=1)
    print("Mean absolute error, planar and exported", np.median(chord), np.median(error))
    print("Better fits", (error < chord).sum())
    assert (error < chord).all() and np.median(error) < 0.003


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    parser.add_argument("--model", type=Path, default=MODEL)
    args = parser.parse_args()
    check(args.photo, args.model)
