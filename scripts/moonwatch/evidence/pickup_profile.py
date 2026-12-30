"""Can any phase of the exported finger cover the whole DTK 19 shoulder?

Supply the 1080 px JPEG extracted from audit page 13 and optionally a GLB.
Fit only the remote rim. No port, wall, rib or pickup landmark sets phase.
"""

import itertools
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, solids
from pickup_seat import bore
from pickup_shoulder import radius, rim_fit
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import brentq
from scipy.spatial import ConvexHull


def shoulder(im, phi, cutoff):
    # Sample the original raster. Coordinates and tolerances are in
    # the same 800 by 450 reference frame as the earlier registration.
    x, y = np.meshgrid(np.arange(20, 50, 0.025), [20, 48])
    c, s = np.cos(phi), np.sin(phi)
    row = (s * x + c * y + 134) * im.shape[0] / 450 - 0.5
    col = (c * x - s * y + 378) * im.shape[1] / 800 - 0.5
    dark = map_coordinates(im, [row, col], order=1) < cutoff
    return np.where(dark, x, -1).max(axis=1)


def bar_bounds(scene):
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    (shaft,) = solids(scene, "runner", "steel", "runnerStaff")
    (fork,) = solids(scene, "levers", "brushed", "runnerSpring")
    # Replace the shaft by its smaller inscribed circle and enclose
    # the slot in a disk. This overestimates the possible displacement
    # even if the flats on the staff are free to turn within the slot.
    core = -ConvexHull(shaft.vertices[:, :2]).equations[:, 2].max()
    r = np.linalg.norm(collar.vertices[:, :2], axis=1)
    outer = radius(bar) + r[r < 0.35].max() - core
    planes = bore(collar)
    pair = planes[np.argsort(-planes[:, 2])[:2]]
    assert pair[0, :2] @ pair[1, :2] < -0.999999
    lateral = max(-pair[:, 2]) - core
    half = np.abs(bar.vertices[:, :2] @ pair[0, :2]).max() + lateral
    travel = collar.bounds[0, 2] - fork.bounds[1, 2]
    z = bar.bounds[0, 2] - travel
    print("Generous radius, width, lowest Z (mm)", outer, 2 * half, z)
    return outer, half, z


def check(scene, path):
    expected = "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940"
    assert sha256(path.read_bytes()).hexdigest() == expected
    with Image.open(path) as photo:
        gray = photo.convert("L")
        native = np.asarray(gray, float)
        small = np.asarray(gray.resize((800, 450), Image.Resampling.LANCZOS), float)

    web = max(solids(scene, "runner", "brass"), key=radius)
    outer, half, z = bar_bounds(scene)
    stats = {2: [], 3: []}
    for roll, cutoff, fixed in itertools.product(
        (14.75, 15, 15.25, 15.375), (145, 175, 205, 215), (False, True)
    ):
        phi = np.radians(roll)
        thickness = fixed * web.extents[2] / radius(web)
        rim, _, _, residual = rim_fit(small, phi, cutoff, thickness)
        _, b, q, cy, r = rim
        scale, u = r / radius(web), np.sqrt(1 - q**2)
        edge = shoulder(native, phi, cutoff)
        assert residual < 1.1 and min(edge) > 35
        for error, rows in stats.items():
            # A point with signed in-plane depth D projects at
            # x = b + scale * (q D + u (web underside - point Z)).
            # Maximize the possible axial contribution separately for
            # each point. Both points must still lie on the near side.
            depth = ((edge - error - b) / scale - u * (web.bounds[0, 2] - z)) / q
            assert min(depth) > half
            # The lower landmark needs at least this azimuth inside
            # the bounding circle. The upper one has a maximum azimuth
            # given its minimum depth. Neither can deviate from the
            # unknown common bar direction by more than asin(half / D).
            lower = np.arcsin((48 - error - cy) / scale / outer)
            y = (20 + error - cy) / scale

            def excess(extra):
                d = depth - extra * u / q
                return lower - np.arctan2(y, d[0]) - np.arcsin(half / d).sum()

            assert excess(0) > 0
            # Sensitivity to an unobserved lower seat in a loose part.
            extra = brentq(excess, 0, (min(depth) - 2 * half) * q / u)
            rows.append((np.degrees(excess(0)), extra))

    for error, rows in stats.items():
        assert len(rows) == 32
        print("Pixel allowance, incompatible degrees and extra depth (mm) min/max",
              error, np.min(rows, axis=0), np.max(rows, axis=0))


if __name__ == "__main__":
    scene = trimesh.load_scene(sys.argv[2] if len(sys.argv) > 2 else MODEL, process=False)
    check(scene, Path(sys.argv[1]))
