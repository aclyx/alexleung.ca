"""Check the upper shoulder against held-out DTK 19 silhouette samples.

Pass ref-042.jpg from pdfimages -j on the full audit. Use --before for
the prior export, optionally --model for an alternate current export.
"""

import argparse
import itertools
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, solids
from heart_visibility import photo
from pickup_shoulder import landmarks, radius, registration, rim_fit
from PIL import Image
from scipy.ndimage import map_coordinates

# Avoid the narrow projecting pivot and the steep sides of the shoulder.
ROWS = np.r_[-10:-6, 7:11]


def observe(im, roll, cy, cutoff):
    # Read at native sampling using the 800 x 450 print coordinates.
    x = np.arange(-37, -15, 0.02)
    y = ROWS[:, None] + cy
    c, s = np.cos(roll), np.sin(roll)
    row = (s * x + c * y + 134) * im.shape[0] / 450 - 0.5
    col = (c * x - s * y + 378) * im.shape[1] / 800 - 0.5
    dark = map_coordinates(im, [row, col], order=1) < cutoff
    assert dark.any(axis=1).all() and not dark[:, 0].any()
    return x[dark.argmax(axis=1)]


def edges(meshes):
    # All triangle edges, including bevels and nonconvex features.
    return np.vstack([m.vertices[m.edges_unique] for m in meshes])


def first(lines, angle, camera, scale, datum):
    # Intersection with each image row. X increases toward the long
    # staff. Only the first intersection on the short end is visible.
    a, _, q, _, _ = camera
    n, m = np.cos(angle), np.sin(angle)
    x, y, z = lines.transpose(2, 0, 1)
    v = scale * (m * x - n * y)
    valid = (v.min(axis=1) < ROWS.max()) & (v.max(axis=1) >= ROWS.min())
    x, y, z, v = [array[valid] for array in (x, y, z, v)]
    u = a + scale * (q * (n * x + m * y) + np.sqrt(1 - q * q) * (datum - z))
    row, seg = np.where((v[:, 0] < ROWS[:, None]) != (v[:, 1] < ROWS[:, None]))
    t = (ROWS[row] - v[seg, 0]) / (v[seg, 1] - v[seg, 0])
    result = np.full(len(ROWS), np.inf)
    np.minimum.at(result, row, u[seg, 0] * (1 - t) + u[seg, 1] * t)
    assert np.isfinite(result).all()
    return result


def axial(scene):
    # The heart and staff move together relative to the toothed web.
    return edges(
        [*solids(scene, "heart"), *solids(scene, "runner", contact="runnerStaff")]
    )


def rim(scene):
    web, rib = sorted(solids(scene, "runner", "brass"), key=radius, reverse=True)
    (lip,) = solids(scene, "runner", "gold")
    return web, rib, lip, edges([web, rib, lip])


def check(path, model, before):
    digest = "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940"
    gray = photo(path, digest).convert("L")
    im = np.asarray(gray.resize((800, 450), Image.Resampling.LANCZOS), float)
    native = np.asarray(gray, float)
    current = trimesh.load_scene(model, process=False)
    web, rib, lip, gear = rim(current)
    moving = [axial(current)]
    if before:
        prior = trimesh.load_scene(before, process=False)
        np.testing.assert_allclose(gear, rim(prior)[-1], rtol=0, atol=1e-6)
        moving.insert(0, axial(prior))
    marks = landmarks(web, rib)
    z = web.bounds[1, 2]
    dz = lip.bounds[1, 2] - z
    ratios = np.array([0, web.extents[2], z - rib.bounds[0, 2]]) / radius(web)
    scores = []
    for roll, cut, ratio in itertools.product(
        (14.75, 15, 15.25, 15.375), (145, 175, 205, 215), ratios
    ):
        phi = np.radians(roll)
        camera, _, _, err = rim_fit(im, phi, cut, ratio)
        _, _, q, cy, r = camera
        assert err < 1.1
        scale = r / radius(web)
        data = observe(native, phi, cy, cut)
        for low in (90, 105, 120):
            angle, bearing = registration(im, phi, low, camera, scale, marks)
            direction = angle + bearing
            outside = first(gear, direction, camera, scale, z)
            for shift in np.radians([-2.42, 0, 2.42]):
                staff = np.array(
                    [first(obj, direction + shift, camera, scale, z) for obj in moving]
                )
                error = np.minimum(staff, outside) - data
                # The remote rim estimate could instead locate the rear
                # face of the raised lip. Hold the same choice on both.
                offsets = (
                    dz
                    * scale
                    * np.sqrt(1 - q * q)
                    * np.array([0.0, 1.0])[:, None, None]
                )
                scores.append(np.sqrt(np.mean((error + offsets) ** 2, axis=2)))
    scores = np.array(scores)
    assert len(scores) == 432
    for i, datum in enumerate((z, z + dz)):
        rows = scores[:, i]
        print(
            "Datum Z, median RMS px (before if supplied, then current)",
            datum,
            np.median(rows, axis=0),
        )
        if before:
            gain = rows[:, 0] - rows[:, 1]
            print(
                "Improved out of 432, min/max RMS change",
                np.sum(gain > 0),
                gain.min(),
                gain.max(),
            )
            assert np.median(gain) > 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--before", type=Path)
    args = parser.parse_args()
    check(args.photo, args.model, args.before)
