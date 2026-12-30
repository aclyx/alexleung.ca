"""Bound whole-staff lean and a single angular take-up at reset.

Run at the repository root. Assume both straight journals remain in their
respective circular seats. No edge wedging or change of tilt during slip.
"""

from math import atan, degrees

import numpy as np
import trimesh
from chrono_bridge import MODEL, solids
from pickup_crest import collar_bounds
from recorder_faces import section, staff_at
from shapely.geometry import Point


def radial_room(scene, group, z):
    origin = Point(0, 0)
    rings = []
    for mesh in solids(scene, group):
        if mesh.bounds[0, 2] < z < mesh.bounds[1, 2] and np.all(
            (mesh.bounds[0, :2] < 0) & (mesh.bounds[1, :2] > 0)
        ):
            _, holes = section(mesh, [0, 0], z)
            rings.extend(h for h in holes if h.contains(origin))
    bore = min(max(np.hypot(*h.exterior.xy)) for h in rings)
    shaft, _ = section(staff_at(scene, "runner", z), [0, 0], z)
    inner = shaft.exterior.distance(origin)
    print(group, z, "bore outer radius and shaft inradius", bore, inner)
    # An oblique cut of a straight cylinder still contains its inscribed
    # disk. Round both dimensions in favor of movement.
    assert bore > inner
    return bore - inner + 2e-6


def check(scene):
    lower = radial_room(scene, "center", -2.30)
    upper = radial_room(scene, "works", 3.90)
    slope = (lower + upper) / 6.20
    print("Upper slope, lean in degrees", slope, degrees(atan(slope)))
    assert slope < 0.006013
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    web, _, angular, *_ = collar_bounds(scene, bar)
    radius = np.linalg.norm(collar.vertices[:, :2], axis=1).max()
    # Direct each surface motion optimally. One full play traversal of
    # the collar is counted twice, once at each end face. No inertia.
    travel = 2 * radius * (web + 2 * angular)
    # Lower bound on thirteen individual returns from pickup_fork.py.
    print("Travel per take-up, required relative spin in degrees",
          travel, degrees(0.24590 / radius))
    assert travel < 0.056


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
