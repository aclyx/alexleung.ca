"""Check both rear hearts, counter stack and underside in the exported GLB.

Run at the repo root with the environment for chrono_bridge.py. All lengths
are model mm. An optional first argument selects an alternate asset.
"""

import sys
from math import cos, radians, sin

import numpy as np
import trimesh
from shapely.geometry import Point, Polygon

from chrono_bridge import MODEL, axis, solids


def section(mesh, center, z):
    cuts = mesh.section(plane_normal=[0, 0, 1], plane_origin=[0, 0, z])
    assert cuts is not None
    paths = sorted(
        (Polygon(p[:, :2] - center) for p in cuts.discrete),
        key=lambda p: -p.area,
    )
    assert paths and all(p.is_valid for p in paths)
    return paths[0], paths[1:]


def mounted(mesh, staff, center, z, openings):
    outer, holes = section(mesh, center, z)
    assert len(holes) == openings + 1, ("missing central bore or opening", z)
    seats = [p for p in holes if p.contains(Point(0, 0))]
    assert len(seats) == 1, ("staff must pass through a central bore", z)
    (seat,) = seats
    shaft, voids = section(staff, center, z)
    assert not voids
    # Compare the full fitted sections, including both sides of both flats.
    # The allowance exceeds the Float32 error at these model coordinates.
    err = shaft.boundary.hausdorff_distance(seat.boundary)
    assert err < 3e-6, ("interference or unsupported seat", z, err)
    return Polygon(outer.exterior, [p.exterior for p in holes])


def staff_at(scene, group, z):
    (staff,) = [
        m
        for m in solids(scene, group)
        if m.bounds[0, 2] < z < m.bounds[1, 2] and m.extents[0] < 0.7
    ]
    return staff


def depth(mesh, center, xy):
    # Probe planar triangles directly. No ray tracing backend required.
    t = mesh.triangles
    e = t[:, 1:, :2] - t[:, :1, :2]
    inside = np.abs(np.linalg.det(e)) > 1e-10
    uv = np.linalg.solve(
        e[inside].transpose(0, 2, 1), (center + xy - t[inside, 0, :2])[..., None]
    )[..., 0]
    weights = np.c_[1 - uv.sum(axis=1), uv]
    z = np.sum(weights * t[inside, :, 2], axis=1)
    hits = z[weights.min(axis=1) >= -1e-6]
    assert hits.size, ("missing surface", xy)
    return hits.min(), hits.max()


def hearts(scene):
    for cam, group, xy in (
        ("heart", "runner", [0.876176, 0.790452]),
        ("minuteHeart", "counter", [0.083181, 1.125913]),
    ):
        center = axis(scene, group)
        (plate,) = solids(scene, cam, "brushed")
        (hub,) = solids(scene, cam, "chrome")
        staff = staff_at(scene, group, 3.2)
        mounted(plate, staff, center, 2.98, 0)
        mounted(hub, staff, center, 3.2, 0)
        assert abs(hub.bounds[0, 2] - plate.bounds[1, 2]) < 2e-6
        # The underside must continue across the entire offset circle.
        for a in np.arange(12) * np.pi / 6:
            for r, top in ((0, 3.065), (0.241, 3.065), (0.326, 3.11)):
                lower, upper = depth(plate, center, xy + r * np.array([cos(a), sin(a)]))
                assert max(abs(lower - 2.88), abs(upper - top)) < 2e-6, (cam, a, r)
        print(cam, "staff and hub fitted, blind floor 3.065, face 3.110")


def counter(scene):
    center = axis(scene, "counter")
    staff = staff_at(scene, "counter", 3.2)
    (wheel,) = solids(scene, "counter", "gold")
    (deck,) = solids(scene, "counter", "brass")
    (ring,) = solids(scene, "counter", "steel")
    (cam,) = solids(scene, "minuteHeart", "brushed")
    stack = [wheel, deck, ring, cam]
    for a, b in zip(stack, stack[1:]):
        assert abs(a.bounds[1, 2] - b.bounds[0, 2]) < 2e-6
    outer, holes = section(wheel, center, 2.37)
    assert len(holes) == 1, "expected one recess below the deck"
    (inset,) = holes
    # DTK 19. The underside inset is a single opening. Allow for
    # polygon chords when comparing the relief and the tooth tips.
    radius = np.max(np.linalg.norm(outer.exterior.coords, axis=1))
    ratios = np.linalg.norm(inset.exterior.coords, axis=1) / radius
    assert ratios.min() > 0.65 and ratios.max() < 0.68
    metal = mounted(deck, staff, center, 2.59, 2)
    seat, (bore,) = section(ring, center, 2.827)
    heart, _ = section(cam, center, 2.91)
    assert heart.contains(seat) and metal.contains(seat.difference(bore))
    for angle in range(-18, 342, 5):
        a = radians(angle)
        for r in (1.02, 1.28, 1.48, 1.61, 1.75, 1.93):
            if angle == 167:
                continue  # avoid the exact cut edge
            opening = (-10 < angle < 46 and 1.1 < r < 1.786) or (
                129 < angle < 167 and 1.1 < r < 1.545
            )
            point = Point(r * cos(a), r * sin(a))
            assert metal.contains(point) != opening, (angle, r)
            if r == 1.93:
                assert outer.contains(point) and not inset.contains(point)
    print("counter fitted at deck and shoulder, inset/tip", round(ratios.max(), 5))


if __name__ == "__main__":
    scene = trimesh.load_scene(sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False)
    hearts(scene)
    counter(scene)
