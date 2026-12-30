"""Bound pressure centers with distributed compression on the actual flat faces."""

import numpy as np
from chrono_bridge import solids
from pickup_fork import axial_face
from shapely.geometry import Point, Polygon


def backing_limit(scene, travel=0.025):
    # Bound every azimuth by circumscribing the hole and inscribing
    # the outer edge. Allow any direction of relative motion in plane.
    center = Point(0, 0)
    (collar,) = solids(scene, "finger", "silver")
    (backing,) = solids(scene, "runner", "silver")
    inner, outer = 0.0, np.inf
    for face, shift in ((axial_face(collar, 1), travel), (axial_face(backing, 0), 0)):
        (hole,) = face.interiors
        assert face.geom_type == "Polygon" and Polygon(hole).contains(center)
        r = np.linalg.norm(np.array(hole.coords), axis=1).max()
        R = face.exterior.distance(center)
        print("Hole max and outside min radii (mm)", r, R)
        inner = max(inner, r + shift)
        outer = min(outer, R - shift)
    print("Common flat annulus (mm)", inner, outer)
    a, b = 0.38, 0.58
    assert inner < a < b < outer
    # Two opposite 90-degree sectors, aligned with the requested
    # pressure center. Both can carry uniform normal pressure.
    half = np.pi / 4
    radius = 2 / 3 * (b**3 - a**3) / (b**2 - a**2) * np.sin(half) / half
    print("Largest pressure-center offset in this construction (mm)", radius)
    return radius


def backing_loads(center, limit):
    # Fractions of the total axial reaction. At zero offset the
    # orientation does not matter. The centroid need not lie on metal.
    t = np.linalg.norm(center) / limit
    assert 0 <= t <= 1
    return (1 + t) / 2, (1 - t) / 2


if __name__ == "__main__":
    import trimesh
    from chrono_bridge import MODEL

    backing_limit(trimesh.load_scene(MODEL, process=False))
