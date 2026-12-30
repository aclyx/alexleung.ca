"""Cross-check the transfer arbor silhouette against DTK 19.

Run at the repository root in the assembly environment. Pass ref-042.jpg
from pdfimages -j on the audit. Optionally pass the former GLB as --before.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import ConvexHull


def samples(path):
    digest = "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940"
    assert sha256(path.read_bytes()).hexdigest() == digest
    with Image.open(path) as im:
        assert im.size == (1080, 607)
        red = np.asarray(im.convert("RGB"), float)[:, :, 0]

    # Reuse the rim and endpoint camera from transfer_face.py. Sample
    # the source directly, converting its pixel centers to the 800 grid.
    azimuth = np.radians(-111.304)
    along = np.array([np.cos(azimuth), np.sin(azimuth)])
    across = np.array([-along[1], along[0]])

    def read(a, t):
        p = [569.273, 369.924] + (a[..., None] * along + t[..., None] * across) / 1.35
        p = p * [1080 / 800, 607 / 450] - 0.5
        return map_coordinates(red, p.transpose(2, 0, 1)[::-1], order=1)

    # Register the transverse position using seven cross sections of
    # the shaft. Withhold its upper edge from this fit.
    lateral = np.arange(-20, 20, 0.05)
    rows = read(np.arange(13, 20)[:, None], lateral)
    x = np.r_[-11:-4, 5:12]
    obs = []
    for level in (130, 145, 160):
        inside = rows < level
        left = lateral[inside.argmax(axis=1)]
        right = lateral[-1 - inside[:, ::-1].argmax(axis=1)]
        center = np.median((left + right) / 2)
        # Omit the thin end pivot and the two steep margins. Search
        # from above the arbor toward the wheel for the first dark edge.
        q = np.arange(45, 18, -0.02)
        dark = read(q[:, None], x + center) < level
        assert dark.any(axis=0).all()
        obs.append(q[dark.argmax(axis=0)])
        print(
            "Red, median width and transverse correction (px)",
            level,
            np.round([np.median(right - left), center], 3),
        )
    return x, np.array(obs)


def check(scene, x, observed):
    c = axis(scene, "transfer")
    (gear,) = solids(scene, "transfer", "brass")
    (staff,) = solids(scene, "transfer", "chrome")
    radius = np.linalg.norm(gear.vertices[:, :2] - c, axis=1).max()
    scale = 68.601 * 1.35 / radius
    tilt = np.radians(22.905)
    v = staff.vertices
    xy = v[:, :2] - c
    # The staff’s upper end is convex. Project its actual 20-sided
    # silhouette over one full facet period at unknown angular phase.
    size = np.linalg.norm(xy, axis=1).max()
    corners = xy[(np.linalg.norm(xy, axis=1) > size - 1e-6) & (v[:, 2] > 3)]
    assert len(np.unique(corners, axis=0)) == 20
    print(
        "Scale, diameter, shoulder Z, shift per .020 mm (px)",
        scale,
        2 * size * scale,
        v[:, 2].max(),
        0.020 * scale * np.sin(tilt),
    )
    trials = []
    for phase in np.radians(np.arange(18)):
        normal = np.array([np.cos(phase), np.sin(phase)])
        a = xy @ normal
        t = xy @ np.array([-normal[1], normal[0]])
        # Unknown sampling depth of the reference tooth tips. Compare
        # each wheel face and the midplane under the same projection.
        errors = []
        for datum in (*gear.bounds[:, 2], gear.bounds[:, 2].mean()):
            q = a * np.cos(tilt) + (v[:, 2] - datum) * np.sin(tilt)
            planes = ConvexHull(np.column_stack((t, q)) * scale).equations
            u, w, b = planes[planes[:, 1] > 1e-8].T
            edge = (-(u[:, None] * x + b[:, None]) / w[:, None]).min(axis=0)
            errors.append(np.sqrt(np.mean((observed - edge) ** 2, axis=1)))
        trials.append(errors)
    scores = np.asarray(trials)
    print("RMS by red threshold at midplane, min/median/max (px)")
    print(np.percentile(scores[:, 2], [0, 50, 100], axis=0))
    print("Overall range (px)", scores.min(), scores.max())
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--before", type=Path)
    args = parser.parse_args()
    values = samples(args.photo)
    after = check(trimesh.load_scene(args.model, process=False), *values)
    if args.before:
        before = check(trimesh.load_scene(args.before, process=False), *values)
        print("RMS improvement (px)", (before - after).min(), (before - after).max())
        assert np.all(after < before)
