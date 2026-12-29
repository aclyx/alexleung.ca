"""Check the exported 3861 upper balance pivot. Optional argument is a
directory with img-033.jpg and img-037.jpg from the supplied dtK PDF.
The photographs constrain the exposed face only. Depths are model mm.
"""

import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import Point

from assembly import MODEL
from chrono_bridge import axis, body, distance, flat_face, solids
from well_registration import movement_nodes


def compare_images(folder, radius, span):
    from PIL import Image
    from scipy.ndimage import map_coordinates

    # DTK 18 and 21. Calibrate only from the cap centre and cock fixing.
    angles = np.deg2rad(np.arange(360))
    r = np.arange(31)
    for image, n, x, y, u, v in (
        (18, 33, 484, 439, 665, 416),
        (21, 37, 470, 451, 649, 434),
    ):
        rgb = np.asarray(Image.open(folder / f"img-{n:03}.jpg").convert("RGB"), float)
        assert rgb.shape[:2] == (640, 800)
        samples = map_coordinates(
            np.maximum(rgb[:, :, 0] - rgb[:, :, 1], 0),
            [y + np.outer(np.sin(angles), r), x + np.outer(np.cos(angles), r)],
            order=1,
        )
        red = np.median(samples, axis=0)
        assert red[:10].mean() > red[23:].mean() + 20
        edge = np.argmin(np.gradient(red))
        predicted = radius * np.hypot(x - u, y - v) / span
        print(f"DTK {image} red boundary {edge} px, flat radius {predicted:.2f} px")
        # Allow for blur, retainer coverage, tilt and manual centering.
        assert abs(edge - predicted) < 3


def inspect(scene, folder=None):
    center = axis(scene, "balance")
    stones = sorted(solids(scene, "balanceCock", "ruby"), key=lambda m: m.bounds[0, 2])
    bearing, cap = stones
    (staff,) = [m for m in solids(scene, "balance", "steel") if m.extents[2] > 3]
    face = flat_face(cap, False)
    tip = flat_face(staff, True)
    assert face.contains(tip) and tip.contains(Point(center))
    # Both steel levels must be open, with the journal extending through
    # their common bore. Check the full solids for any wall crossing.
    seats = [
        m
        for m in solids(scene, "balanceCock", "steel")
        if np.linalg.norm(m.bounds.mean(0)[:2] - center) < 0.01
    ]
    assert len(seats) == 2
    (plate,) = solids(scene, "balanceCock", "stripes")
    relief = distance(body(plate), body(bearing))
    assert 0.028 < relief < 0.030, ("Cock plate against jewel", relief)

    def wall(mesh, inner):
        points = mesh.vertices[:, :2]
        radii = np.linalg.norm(points - center, axis=1)
        radius = radii.min() if inner else radii.max()
        return np.unique(points[abs(radii - radius) < 1e-6], axis=0)

    # Require the same polygonal contact surface on the journal and
    # steel rings. An undersized bore can give zero distance too.
    outer = wall(bearing, False)
    assert len(outer) == 80
    for ring in seats:
        assert np.array_equal(wall(ring, True), outer)
        assert not flat_face(ring, False).intersects(tip)
        assert distance(body(ring), body(staff)) > 0.1
        assert distance(body(ring), body(bearing)) < 1e-6
    support = max(seats, key=lambda m: m.bounds[1, 2])
    assert support.bounds[1, 2] == cap.bounds[0, 2]
    assert flat_face(support, True).intersection(face).area > 0.8
    radial = distance(body(staff), body(bearing))
    end = distance(body(staff), body(cap))
    assert 0.0188 < radial < 0.0191 and abs(end - 0.019) < 1e-6
    assert bearing.bounds[1, 2] < staff.bounds[1, 2] < cap.bounds[0, 2]
    print(f"Jewel to cock plate {relief:.6f}, two matching 80-sided bores")
    print(f"Staff to bearing {radial:.6f}, to cap {end:.6f}")
    if folder:
        (fix,) = [
            [f["x"], f["y"]]
            for n in movement_nodes(MODEL)
            for f in n.get("extras", {}).get("fittings", [])
            if f["title"] == "Balance cock screw"
        ]
        top = flat_face(cap, True)
        assert top.centroid.distance(Point(center)) < 0.001
        radius = np.linalg.norm(np.array(top.exterior.coords) - center, axis=1).mean()
        compare_images(folder, radius, np.linalg.norm(center - fix))


if __name__ == "__main__":
    inspect(
        trimesh.load_scene(MODEL, process=False),
        Path(sys.argv[1]) if len(sys.argv) > 1 else None,
    )
