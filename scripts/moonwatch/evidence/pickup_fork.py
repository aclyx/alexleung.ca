"""Can the existing fork or tooth return the sliding minute pickup?

Run from the repo root with the assembly dependencies, Shapely 2 and
SciPy. The loaded fork is a counterfactual. The GLB has an axial gap.
"""

import json
import subprocess
import sys

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from gears import rotation
from pickup_drive import operating_angles
from pickup_seat import bore, nose_circle, slide_axis
from scipy.optimize import brentq
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient


def reset_samples():
    # With the minute heart returning from beyond half an hour the
    # transfer crosses the nose repeatedly before the seconds heart moves.
    code = """
    import {initialClock,push,pose,advance,resetTime}
      from "./src/features/moonwatch/mechanism.ts";
    const c=initialClock(36), stop=16*60000+355*1000/6;
    push(c,"toggle",0); push(c,"toggle",stop); push(c,"reset",stop+350);
    const data=[];
    for (let i=0;i<=2000;i++) {
      advance(c,stop+350+1000*resetTime(i/2000));
      const {rotation:r, translation:t}=pose(c);
      data.push([r.finger,r.runner,r.heart,r.transfer,...t.finger]);
    }
    console.log(JSON.stringify(data));
    """
    samples = subprocess.check_output(["node", "--input-type=module", "-e", code])
    return np.asarray(json.loads(samples))


def reset_strokes(direction):
    data = reset_samples()
    held = np.radians(-5)
    radial = rotation(held, False)[:2, :2] @ direction
    stroke = -data[:, 4:] @ radial
    np.testing.assert_allclose(data[:, 4:], -np.outer(stroke, radial), atol=1e-8)
    assert stroke.min() >= -1e-9 and stroke[0] == stroke[-1] == 0
    starts = np.flatnonzero(np.diff((stroke > 1e-8).astype(int)) == 1)
    ends = np.flatnonzero(np.diff((stroke > 1e-8).astype(int)) == -1) + 1
    assert len(starts) == len(ends) == 13
    active = data[starts[0]:ends[-1] + 1]
    np.testing.assert_allclose(active[:, :3], held, atol=1e-10, rtol=0)
    assert np.all(np.diff(active[:, 3]) < 0)
    peaks = [stroke[i:j].max() for i, j in zip(starts, ends)]
    assert min(peaks) > 0.018 and 0.01898 < max(peaks) < 0.019
    print("Stationary runner, returns, min/max peak, sum (mm)",
          len(peaks), min(peaks), max(peaks), sum(peaks))
    return max(peaks)


def reachable_normals(bar, wheel, center, direction, stroke, coarse):
    # The vertical extrusion of the transfer covers the whole nose.
    # Its contacts therefore reduce to the planar outline of the bar.
    low, high = bar.bounds[:, 2]
    assert wheel.bounds[0, 2] < low < high < wheel.bounds[1, 2]
    z = wheel.triangles[:, :, 2]
    overlap = (z.max(axis=1) > low) & (z.min(axis=1) < high)
    assert np.all(wheel.face_normals[overlap, 2] == 0)
    # Vertical faces project to segments, not valid polygons. Union
    # the positive areas and check that all actual vertices are inside.
    faces = shapely.polygons(bar.triangles[:, :, :2])
    shape = shapely.union_all(faces[shapely.area(faces) > 0])
    assert shape.covers(shapely.MultiPoint(bar.vertices[:, :2]))
    assert shape.equals(shape.convex_hull)
    points = np.asarray(orient(shape).exterior.coords)
    # Even the withdrawn heel lies on the positive side. All vertex
    # radii decrease on withdrawal. The norm on an edge is convex.
    assert np.min(points @ direction) > stroke
    limit = np.linalg.norm(center) - np.linalg.norm(
        wheel.vertices[:, :2] - center, axis=1
    ).max()
    radii = np.linalg.norm(points, axis=1)
    visible = np.maximum(radii[1:], radii[:-1]) >= limit
    dx, dy = np.diff(points, axis=0)[visible].T
    outward = np.column_stack((dy, -dx)) / np.hypot(dx, dy)[:, None]
    # Any corner normal is a nonnegative combination of the adjacent
    # normals. The same lower bound applies after normalization.
    least = np.min(outward @ direction)
    assert visible.sum() == (10 if coarse else 100) and least > 0.634

    # A tooth can bear anywhere on an exposed segment. The farthest
    # point from the intended nose center is an endpoint, and the
    # distance to the supporting line bounds all points from below.
    # Include the less accessible endpoint on each boundary edge too.
    radius, tip = nose_circle()
    edges = np.stack([points[:-1][visible], points[1:][visible]], axis=1) - tip
    distances = np.linalg.norm(edges, axis=2)
    support = (edges * outward[:, None]).sum(axis=2)
    error = np.maximum(radius - support.min(), distances.max() - radius)
    # The direction of a segment's radius varies monotonically along
    # the segment. At a vertex include both flanking normal limits.
    angle = np.degrees(np.arccos(np.min(support / distances)))
    print("Reachable edges, maximum radius error (mm), normal error (deg)",
          visible.sum(), error, angle)
    if coarse:
        assert error > 0.00022 and angle > 5.6
    else:
        # Allow 0.05 degrees above the nominal half-degree angle for
        # subtraction of Float32 coordinates on a 0.00096 mm edge.
        assert error < 0.01 * 0.0003 and angle < 0.55
    print("Transfer bound (mm), least inward normal, minimum friction for reversal",
          limit, least, least / np.sqrt(1 - least**2))


def axial_face(mesh, side):
    triangles = mesh.triangles
    mask = np.all(abs(triangles[:, :, 2] - mesh.bounds[side, 2]) < 1e-7, axis=1)
    return shapely.union_all(shapely.polygons(triangles[mask, :, :2]))


def continuous_face(foot):
    # The historical GLB split the nominally level bearing into two
    # patches with diagonal cap triangles. Keep that control distinct
    # from the single U on the longitudinally tessellated spring.
    if foot.geom_type == "Polygon":
        assert not foot.interiors and abs(foot.area - 0.7792152) < 1e-6
        return True
    assert len(foot.geoms) == 2 and abs(foot.area - 0.56349) < 1e-5
    return False


def drag(foot, ring, direction, angle, slide=0):
    # Uniform pressure, pure positive rotation around the staff. Per
    # unit local friction the force on the collar is (y/r, -x/r).
    # Green's theorem gives the area integral as -integral r (dx, dy)
    # along the positively oriented boundary of each contact patch.
    turn = rotation(angle, False)[:2, :2]
    radial = turn @ direction
    moving = affine_transform(ring, (*turn.ravel(), *(slide * radial)))
    nodes, weights = np.polynomial.legendre.leggauss(8)
    forces, areas = [], []
    for prong in shapely.get_parts(foot):
        patch = prong.intersection(moving)
        assert patch.geom_type == "Polygon" and not patch.interiors
        path = np.asarray(orient(patch).exterior.coords)
        step = np.diff(path, axis=0)
        p = path[:-1, None, :] + (nodes + 1)[None, :, None] * step[:, None, :] / 2
        radius = np.linalg.norm(p, axis=2)
        forces.append(-(radius @ weights) @ (step @ radial) / 2)
        areas.append(patch.area)
    return sum(forces) / sum(areas)


def check(scene, *, coarse=False):
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    (fork,) = solids(scene, "levers", "brushed", "runnerSpring")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (wheel,) = solids(scene, "transfer", "brass")
    center = axis(scene, "transfer")
    planes = bore(collar)
    direction = slide_axis(collar, bar)
    stroke = reset_strokes(direction)
    reachable_normals(bar, wheel, center, direction, stroke, coarse)

    assert abs(collar.bounds[0, 2] - fork.bounds[1, 2] - 0.003) < 1e-7
    foot, ring = axial_face(fork, 1), axial_face(collar, 0)
    joined = continuous_face(foot)
    contact = foot.intersection(ring)
    assert contact.geom_type == foot.geom_type
    area = 0.3827592 if joined else 0.3519548
    assert abs(contact.area - area) < 1e-6
    print("Centered contact area (mm²)", contact.area)
    # Hypothetically close the axial gap. Probe the sign away from
    # tooth engagement with the finger both centered and withdrawn.
    for slide in (0, -stroke):
        lap = [drag(foot, ring, direction, a, slide) for a in np.radians(range(360))]
        assert lap[150] < -0.5 and lap[330] > 0.5
        print("Slide (mm), min/max radial drag per unit friction", slide, min(lap), max(lap))

    # Solve how far the displayed collar could move OUT along the
    # slot before the first staff vertex meets a bore plane.
    normal = planes[:, :2] @ direction
    offsets = staff.vertices[:, :2] @ planes[:, :2].T + planes[:, 2]
    assert offsets.max() < 0
    stop = (offsets[:, normal < 0] / normal[normal < 0]).min()
    assert 0.02499 < stop < 0.02501
    nose = body(bar)
    teeth = body(wheel.apply_translation(-np.r_[center, 0]))
    teeth.setTranslation(np.r_[center, 0])
    _, steps = operating_angles()
    contacts, loads = [], []
    for _, angle, transfer in steps.reshape(-1, 3):
        loads.append(drag(foot, ring, direction, angle))
        teeth.setRotation(rotation(transfer, False))
        turn = rotation(angle, False)
        nose.setRotation(turn)
        radial = turn @ np.r_[direction, 0]

        def gap(s, direction=radial):
            nose.setTranslation(s * direction)
            return distance(nose, teeth)

        assert 0 < gap(0) < 0.0006 and gap(stop) <= 0
        contacts.append(brentq(lambda s: gap(s) - 1e-7, 0, stop))
    assert len(contacts) == 63
    if coarse:
        assert 0.0004 < min(contacts) < max(contacts) < 0.00082
    else:
        assert 0.00031 < min(contacts) < max(contacts) < 0.00047
    if joined:
        assert 0.4426 < min(loads) < 0.4427 and 0.4761 < max(loads) < 0.4762
    else:
        assert 0.40 < min(loads) < max(loads) < 0.44
    print("Loaded forward drag per unit friction", min(loads), max(loads))
    print("Outward near-contact (mm), slot stop (mm)", min(contacts), max(contacts), stop)


if __name__ == "__main__":
    check(trimesh.load_scene(sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False))
