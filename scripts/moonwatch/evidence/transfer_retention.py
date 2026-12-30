"""Continuous geometric retention test for transfer wheel 034.

Run from repository root, optionally passing an earlier uncompressed GLB.
Allow arbitrary wheel rotation and lateral play. Starting in the assembled
position, can either straight pivot leave its jewel by translation or tilt?
The two rigid bridge bearings are fixed. No imposed force or preload.
"""

import argparse
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, solids
from chrono_bridge import distance as gap
from shapely import distance, points, polygons
from shapely.geometry import Point, Polygon
from stop_bearing import horizontal

EPS = 2e-6


def closed(mesh):
    # Remove only the zero-area triangles at the lathe axis.
    m = mesh.copy()
    m.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=6)
    m.update_faces(m.nondegenerate_faces())
    assert m.is_volume


def pivot(mesh, center):
    """Bound the solid prism between the two end bevels at every spin."""
    closed(mesh)
    _, lo, hi, _ = np.unique(mesh.vertices[:, 2])
    t = mesh.triangles
    sides = t[(t[:, :, 2].min(1) == lo) & (t[:, :, 2].max(1) == hi)]
    # Each side projects onto an edge of the same polygon at both
    # ends. The distance to the nearest edge gives an inscribed disk.
    xy = sides[:, :, :2] - center
    assert np.all(np.linalg.norm(xy, axis=2) > 0.05)
    inner = distance(polygons(xy), points(0, 0)).min()
    outer = np.linalg.norm(xy, axis=2).max()
    assert inner > 0
    return lo, hi, inner, outer


def bearing(mesh, center):
    """Recover the through bore between flares, excluding both bevels."""
    closed(mesh)
    r = np.linalg.norm(mesh.vertices[:, :2] - center, axis=1)
    land = r <= r.min() + EPS
    lo, hi = np.unique(mesh.vertices[land, 2])
    # The bore's straight wall joins both complete polygonal rings.
    wall = mesh.faces[land[mesh.faces].all(axis=1)]
    tri = mesh.vertices[wall]
    assert (tri[:, :, 2].min(axis=1) == lo).all() and (
        tri[:, :, 2].max(axis=1) == hi
    ).all()
    # Adjacent faces on the two ends can have separate vertex IDs.
    assert np.array_equal(
        np.unique(tri.reshape(-1, 3), axis=0), np.unique(mesh.vertices[land], axis=0)
    )
    return lo, hi, r[land].max()


def transport(z, origin, radius, cosine, sine, sign):
    """Extreme Z shift relative to the displaced upper shoulder."""
    return (
        np.maximum(z - origin, (z - origin) * cosine) + radius * sine
        if sign > 0
        else np.minimum(z - origin, (z - origin) * cosine) - radius * sine
    )


def centered(scene, upper, pins, stones):
    # Freeze the rest of the unposed export. Test centered vertical
    # withdrawal against every physical group, including the mating
    # counter and the pickup. Bound the swept distance on intervals.
    wheel = body(trimesh.util.concatenate(list(solids(scene, "transfer"))))
    pieces = []
    for node in scene.graph.nodes_geometry:
        name = scene.graph.transforms.parents[node]
        if name in ("transfer", "resetScale"):
            continue
        transform, key = scene.graph[node]
        m = scene.geometry[key].copy().apply_transform(transform)
        pieces.append(m)
    fixed = body(trimesh.util.concatenate(pieces))

    def clearance(z):
        wheel.setTranslation(np.array([0.0, 0.0, z]))
        return gap(wheel, fixed)

    def clear_interval(a, b):
        pending = [(a, b)]
        smallest = float("inf")
        while pending:
            lo, hi = pending.pop()
            mid = (lo + hi) / 2
            g = clearance(mid)
            assert g > 0
            if g > (hi - lo) / 2:
                smallest = min(smallest, g - (hi - lo) / 2)
            else:
                assert hi - lo > 1e-9
                pending.extend([(lo, mid), (mid, hi)])
        return smallest

    # Move by the full length inserted plus one micrometer. The
    # previous wheel could leave the bottom jewel before any impact.
    lost = stones[0].bounds[1, 2] - pins[0].bounds[0, 2] + 0.001
    print("Lift beyond lower jewel, clearance at that height", lost, clearance(lost))
    if clearance(lost) > 0:
        print("Lower pivot escaped, guaranteed clearance", clear_interval(0, lost))
    else:
        free = stones[1].bounds[0, 2] - upper
        down = (
            stones[0].bounds[1, 2]
            - next(solids(scene, "transfer", "chrome")).bounds[0, 2]
        )
        print(
            "Centred sweep inside both stops, minimum gap",
            clear_interval(down + 1e-5, free - 1e-5),
        )
        assert clearance(down - 1e-5) <= 0 and clearance(free + 1e-5) <= 0


def check(path):
    scene = trimesh.load_scene(path, process=False)
    center = axis(scene, "transfer")
    stones = []
    for group in ("centerBridge", "works"):
        (stone,) = [
            m
            for m in solids(scene, group, "ruby")
            if np.linalg.norm(m.bounds.mean(0)[:2] - center) < 0.001
        ]
        stones.append(stone)
    (shaft,) = solids(scene, "transfer", "chrome")
    closed(shaft)
    pins = sorted(solids(scene, "transfer", "polish"), key=lambda m: m.bounds[0, 2])
    starts, ends, inner, outer = np.array([pivot(m, center) for m in pins]).T
    bottoms, tops, holes = np.array([bearing(m, center) for m in stones]).T
    seats = np.array([stones[0].bounds[1, 2], stones[1].bounds[0, 2]])
    lower, upper = shaft.bounds[:, 2]
    centered(scene, upper, pins, stones)

    # Exclude a first exit from this trial box: displacement of the
    # upper shoulder centre, and the angle of the staff to the axis.
    down, up = -0.035, 0.044
    lean = np.radians(1.5)
    c, s = np.cos(lean), np.sin(lean)
    cuts = np.array([2.123, 3.900])
    # These horizontal planes cut only the straight journal and bore
    # throughout the box. Use the full pivot radius on each side.
    zmin = upper + up + transport(starts, upper, outer, c, s, +1)
    zmax = upper + down + transport(ends, upper, outer, c, s, -1)
    assert np.all(np.maximum(zmin, bottoms) + EPS < cuts)
    assert np.all(cuts + EPS < np.minimum(zmax, tops))

    # Each oblique cut of the pivot contains its inscribed disk.
    # Thus the two axis offsets cannot differ by more than the sum
    # of the radial allowances. A continuous motion cannot reach lean.
    play = holes - inner + EPS
    assert min(play) > 0
    limit = np.arctan(play.sum() / np.diff(cuts)[0])
    assert limit < lean
    print("Axis offset bounds, tilt bound in degrees", play, np.degrees(limit))

    # Both shoulder centres stay between the two cuts. Their offsets
    # interpolate the two axis offsets and are bounded by the larger.
    assert cuts[0] < lower + down and upper + up < cuts[1]
    ring = 0.18
    margins = []
    for z, stone, seat in zip((lower, upper), stones, seats, strict=True):
        face = horizontal(shaft, z)
        assert face.geom_type == "Polygon" and face.contains(Point(center))
        assert face.boundary.distance(Point(center)) > ring + EPS
        annulus = horizontal(stone, seat)
        assert annulus.geom_type == "Polygon"
        (hole,) = annulus.interiors
        assert Point(center).within(Polygon(hole))
        inside = np.linalg.norm(np.array(hole.coords) - center, axis=1).max()
        outside = annulus.exterior.distance(Point(center))
        # Projected radii of *every* point on the material ring.
        margins.append(min(ring * c - inside, outside - ring) - play.max() - EPS)
    print("Radial margins over lower and upper flat jewel faces", np.array(margins))
    assert min(margins) > 0, "Shoulder ring misses a flat jewel seat"

    # The high point at the top and low point at the bottom must
    # cross the respective annuli before either axial boundary.
    assert upper + up > seats[1] + EPS
    assert upper + down - (upper - lower) * c < seats[0] - EPS
    # Hence at tilt a the upper shoulder centre stays at least
    # ring*sin(a) below its seat, and the lower stays that far above.
    # This more than covers the tilted end of either straight pivot,
    # including the loss in axial span h*(1-cos(a)).
    spans = np.maximum(upper - starts, ends - lower)
    assert np.all(outer + spans * np.tan(lean / 2) < ring)
    high_start = seats[1] - (upper - starts)
    low_end = seats[0] + (ends - lower)
    engagement = np.minimum(low_end, tops) - np.maximum(high_start, bottoms) - EPS
    print("Centred travel down, up", lower - seats[0], seats[1] - upper)
    print("Guaranteed straight overlap, lower and upper", engagement)
    assert min(engagement) > 0, "Loss of straight journal engagement"
    # Project the whole tooth plate at either axial limit. Inclination
    # raises the outer edge but also banks the shoulder earlier. The
    # inner interval is common to every possible height of this plate.
    (wheel,) = solids(scene, "transfer", "brass")
    (counter,) = solids(scene, "counter", "gold")
    (finger,) = solids(scene, "finger", "chrome")
    radius = np.linalg.norm(wheel.vertices[:, :2] - center, axis=1).max()
    edge = (radius - ring) * np.sin(limit)
    bottom = seats[1] + (wheel.bounds[0, 2] - upper) * np.cos(limit) + edge
    top = seats[0] + (wheel.bounds[1, 2] - lower) * np.cos(limit) - edge
    mid = finger.bounds[:, 2].mean()
    print(
        "Common tooth height, pickup midplane, margin",
        bottom,
        top,
        mid,
        min(mid - bottom, top - mid),
    )
    assert counter.bounds[0, 2] < bottom < mid < top < counter.bounds[1, 2]
    assert top - bottom > 0.048
    return cuts, limit, bottom, top


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", type=Path, default=MODEL)
    check(parser.parse_args().model)
