"""Measure the fixed-end seats of 080 and 082 in the actual export.

Run at the checkout root. Pass an optional raw GLB. --prior checks the
earlier unseated parts on a prior export rather than accepting them as
alternative passing geometries.
"""

import argparse
import json
import subprocess
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from keyless_contact import gap, pieces
from shapely import Point, Polygon
from shapely.ops import polygonize
from stop_drive import turn


def body(mesh, axis=None):
    if axis is None:
        axis = np.zeros(3)
    return fcl.CollisionObject(
        shape(mesh.vertices - axis, mesh.faces), fcl.Transform(turn(0), axis)
    )


def join(parts):
    return body(trimesh.util.concatenate(list(parts)))


def section(m, z):
    # Take the connected main skin (or the one annular land), keeping
    # openings as holes rather than filling all polygonized contours.
    faces = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
    return max(polygonize(faces[:, :, :2].round(6).tolist()), key=lambda p: p.area)


def planar_bounds(pin, socket, axis, z):
    # At a plane in both straight lands, sandwich the shaft and hole
    # between their inscribed and circumscribed circles. The upper bound
    # applies to any continuous lateral motion and every yaw. No tilt.
    center = Point(axis[:2])
    shaft = section(pin, z)
    assert shaft.contains(center)
    (bore,) = [p for p in section(socket, z).interiors if Polygon(p).contains(center)]

    def radius(curve):
        return np.linalg.norm(np.array(curve.coords) - axis[:2], axis=1).max()

    tol = 2e-6  # section rounding
    return bore.distance(center) - radius(shaft.exterior) - tol, radius(
        bore
    ) - shaft.exterior.distance(center) + tol


def check(model, prior):
    scene = trimesh.load_scene(model, process=False)
    lever = list(pieces(scene, "settingLever"))
    lp = scene.graph["settingLever"][0][:3, 3]
    wp = scene.graph["yokeSpring"][0][:3, 3]

    def centered(m, axis):
        return np.linalg.norm((m.bounds.mean(axis=0) - axis)[:2]) < 1e-5

    (upper,) = [m for m in lever if centered(m, lp) and m.extents[0] < 0.34]
    (lower,) = [m for m in lever if centered(m, lp) and 0.34 < m.extents[0] < 0.36]
    (shoulder,) = [m for m in lever if centered(m, lp) and m.extents[0] > 0.8]
    (wire,) = [
        m
        for m in pieces(scene, "yokeSpring")
        if centered(m, wp) and m.extents[0] < 0.30
    ]
    dial = list(pieces(scene, "dialPlate"))
    plate = join(dial)
    beds = list(pieces(scene, "plate"))
    base = join(beds)
    (fork,) = [m for m in pieces(scene, "settingBridge") if m.extents[0] > 8]
    fork = body(fork)
    u = body(upper, lp)
    l = body(lower, lp)
    s = body(shoulder, lp)
    w = body(wire, wp)
    a = body(trimesh.util.concatenate(lever), lp)
    poses = json.loads(
        subprocess.check_output(
            ["node", "scripts/moonwatch/evidence/selector_reversals.mjs", "--drive"]
        )
    )
    angles = np.unique([0] + [v["rotation"]["settingLever"] for v in poses])
    values = []
    for theta in angles:
        for obj in (u, l, s, a):
            obj.setRotation(turn(theta))
        values.append(
            [gap(u, fork), gap(l, plate), gap(l, base), gap(s, plate), gap(a, plate)]
        )
    print(
        "Lever positions, fork to upper pin, lower to dial plate and mainplate, shoulder to dial plate, entire lever to dial plate"
    )
    print(len(values), "min", np.min(values, axis=0), "max", np.max(values, axis=0))
    print("Post base, dialPlate, plate", wire.bounds[1, 2], gap(w, plate), gap(w, base))
    assert len(values) > 100 and np.min(values) > 0
    if prior:
        assert np.min(values, axis=0)[1] > 0.13 and np.min(values, axis=0)[2] > 0.16
        assert np.min(values, axis=0)[0] > 0.04
        assert (
            abs(wire.bounds[1, 2] + 2.094) < 1e-6 and abs(gap(w, plate) - 0.004) < 1e-6
        )
    else:
        (land,) = [
            m for m in dial if centered(m, lp) and abs(m.extents[0] - 0.87) < 1e-5
        ]
        assert gap(body(land), join(m for m in dial if m is not land)) == 0
        t = np.array(values)
        assert t[:, 1].min() > 0.014 and t[:, 1].max() < 0.016
        assert t[:, 3].min() > 0.007 and t[:, 3].max() < 0.009
        assert 0 < gap(w, plate) < 0.005 and 0 < gap(w, base) < 0.005
        # Straight overlap of the actual lips, excluding all bevels.
        (skin,) = [m for m in dial if m.extents[0] > 25 and m.extents[2] < 0.05]
        (bed,) = [
            m for m in beds if m.extents[0] > 25 and abs(m.bounds[0, 2] + 2.05) < 1e-6
        ]
        (next_bed,) = [
            m for m in beds if m.extents[0] > 25 and abs(m.bounds[0, 2] + 1.866) < 1e-6
        ]
        area = [
            section(land, z).intersection(section(skin, z)).area
            for z in (-2.085, -2.080, -2.075)
        ]
        print("Lever land tied into dial skin, common areas", area)
        assert min(area) > 0.045
        assert abs(gap(w, body(next_bed)) - 0.004) < 1e-6
        q = Point(wp[:2]).buffer(0.14, quad_segs=90)
        support = section(next_bed, -1.85).intersection(q).area / q.area
        print("Post footprint fraction above material at Z -1.85", support)
        assert support > 0.70
        for pin, socket, expected in [
            (lower, land, 0.616),
            (wire, skin, 0.022),
            (wire, bed, 0.164),
        ]:
            zlo, zhi = [np.unique(m.vertices[:, 2])[1:-1] for m in (pin, socket)]
            span = min(zlo[-1], zhi[-1]) - max(zlo[0], zhi[0])
            print("Axial overlap", span)
            np.testing.assert_allclose(span, expected, atol=1e-6, rtol=0)
            z = (min(zlo[-1], zhi[-1]) + max(zlo[0], zhi[0])) / 2
            lo, hi = planar_bounds(pin, socket, lp if pin is lower else wp, z)
            print("Planar play bounds", lo, hi)
            assert 0 < lo < hi < (0.018 if pin is lower else 0.006)
    for pin, axis, offset, receiver in [
        (l, lp, 0.019, plate),
        (w, wp, 0.007, plate),
        (w, wp, 0.007, base),
    ]:
        hits = 0
        for angle in np.arange(72) * np.pi / 36:
            pin.setTranslation(axis + turn(angle) @ [offset, 0, 0])
            hits += gap(pin, receiver) == 0
        print("Side probe", offset, "hits", hits)
        assert hits == (0 if prior else 72)
        pin.setTranslation(axis)
    s.setTranslation(lp + [0, 0, 0.012])
    assert (gap(s, plate) > 0) == prior


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("model", nargs="?", type=Path, default=MODEL)
    p.add_argument("--prior", action="store_true")
    args = p.parse_args()
    check(args.model, args.prior)
