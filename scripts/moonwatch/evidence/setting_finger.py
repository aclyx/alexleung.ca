"""Check the two-pocket setting finger on the exported bridge.

Run with assembly.py's dependencies and Shapely. Use --rigid to
replay the pivot-only deformation from #454 on the same material stations.
"""

import argparse
import json
import subprocess
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape
from keyless_contact import gap, pieces
from shapely.geometry import Polygon
from yoke_leaf import leaf_shapes


def turn(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def check_banks(scene, axis, stud, frozen, controls):
    """Could the stem slot alone explain the travel limits at either end?"""
    (post,) = [m for m in pieces(scene, "settingLever") if m.extents[2] > 1.5]
    lower = fcl.CollisionObject(shape(post.vertices - axis, post.faces))
    lower.setTranslation(axis)
    stem = scene.graph["stem"][0][:3, 3]
    flanges = [m for m in pieces(scene, "stem") if m.extents[1] > 1.2]
    assert len(flanges) == 2
    collars = trimesh.util.concatenate(flanges)
    slot = fcl.CollisionObject(shape(collars.vertices - stem, collars.faces))
    for label, sign in (("pull0", 1), ("pull32", -1)):
        pose = controls[label]
        angle = pose["rotation"]["settingLever"]
        slot.setTranslation(np.r_[pose["translation"]["stem"], stem[2]])
        c, s = np.cos(pose["axial"]["stem"]), np.sin(pose["axial"]["stem"])
        slot.setRotation(np.array([[1, 0, 0], [0, c, -s], [0, s, c]]))

        def seat(pin, wall, direction, angle=angle):
            def clear(offset):
                pin.setRotation(turn(angle + direction * offset))
                return gap(pin, wall) > 0
            lo, hi = 0, 0.008
            assert clear(lo) and not clear(hi)
            for _ in range(23):
                mid = (lo + hi) / 2
                if clear(mid):
                    lo = mid
                else:
                    hi = mid
            return lo

        lip = seat(stud, frozen, sign)
        shoulder = seat(lower, slot, sign)
        # Reverse toward the other pocket. The stem banks first.
        reverse = seat(lower, slot, -sign)
        stud.setRotation(turn(angle - sign * reverse))
        remaining = gap(stud, frozen)
        print(label, "outward spring and stem bounds in rad, reverse pin gap",
              lip, shoulder, remaining)
        assert 0 < lip < shoulder and remaining > 0.007


def check(rigid):
    scene = trimesh.load_scene(MODEL, process=False)
    controls = json.loads(subprocess.check_output(["node", POSES]))["controls"]
    reversals = json.loads(subprocess.check_output([
        "node", Path(__file__).with_name("selector_reversals.mjs")
    ]))
    poses = [*controls.values(), *reversals]
    assert len(poses) == 892
    bridge = list(pieces(scene, "settingBridge"))
    (finger,) = [m for m in bridge if 4 < m.extents[0] < 8]
    (plate,) = [m for m in bridge if m.extents[0] > 10]
    (pin,) = [m for m in pieces(scene, "settingLever") if m.bounds[0, 1] > 4]
    base = scene.graph["settingBridge"][0][:3, 3]
    axis = scene.graph["settingLever"][0][:3, 3]
    rest = finger.vertices - base
    shapes = leaf_shapes(finger, base, poses, driver="settingLever")
    joined = finger.copy()
    joined.merge_vertices()
    assert joined.is_volume and len(joined.split()) == 1
    # The flat face of the straight neck has two vertices per
    # station. Keep the vertices on both faces for the winding check.
    # Read the beam axis used to generate the mesh. Check that the
    # actual mesh spans every station, including both limiting sections.
    code = """
    import {settingBeam} from './src/features/moonwatch/mechanism.ts';
    console.log(JSON.stringify(settingBeam));
    """
    beam = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", code])
    )
    direction = np.array([beam["dx"], beam["dy"]])
    lo, hi = beam["clamp"], beam["end"]
    station = rest[:, :2] @ direction
    neck = np.flatnonzero(
        (station > lo - 1e-6) & (station < hi + 1e-6) & (rest[:, 2] == rest[:, 2].min())
    )
    _, unique = np.unique(rest[neck], axis=0, return_index=True)
    neck = neck[unique]
    rows = neck[station[neck].argsort()].reshape(-1, 2)
    assert len(rows) == 13
    np.testing.assert_allclose(
        station[rows].T, np.tile(np.linspace(lo, hi, 13), (2, 1)), atol=1e-6, rtol=0
    )

    # Locate the entire shared root from a section midway through the
    # straight side walls. The cover edge lies inside the first station.
    def outline(part):
        path = part.section(plane_origin=[0, 0, -3.14], plane_normal=[0, 0, 1])
        return max((Polygon(ring[:, :2]) for ring in path.discrete), key=lambda p: p.area)

    root = outline(plate).intersection(outline(finger))
    reach = (np.array(root.exterior.coords) - base[:2]) @ direction
    assert root.area > 0.14 and reach.max() < station[rows[0]].min()
    print("Shared heel area and extent", root.area, reach.max())
    heel = station < lo + 1e-6
    lip = station > hi + 1e-6

    def lengths(xyz):
        line = xyz[rows].mean(axis=1)
        return np.linalg.norm(np.diff(line, axis=0), axis=1)

    def width(xyz):
        return np.linalg.norm(xyz[rows[:, 0]] - xyz[rows[:, 1]], axis=1)

    def triangles(xyz):
        a, b, c = xyz[finger.faces].transpose(1, 0, 2)
        return np.cross(b - a, c - a)

    frozen = fcl.CollisionObject(shape(rest + base, finger.faces))
    stud = fcl.CollisionObject(shape(pin.vertices - axis, pin.faces))
    stud.setTranslation(axis)
    gaps, fixed, drift, stretch, widths, lip_motion = [], [], [], [], [], []
    normals = triangles(rest)
    for pose in poses:
        angle = pose["rotation"]["settingLever"]
        stud.setRotation(turn(angle))
        rotation = turn(pose["rotation"]["settingBridge"])
        local = rest if rigid else shapes[angle]
        xyz = local @ rotation.T
        drift.append(np.linalg.norm(xyz[heel] - rest[heel], axis=1).max())
        stretch.append(abs(lengths(xyz) / lengths(rest) - 1).max())
        widths.append(abs(width(xyz) - width(rest)).max())
        assert np.all((triangles(xyz) * normals).sum(axis=1) > 0)
        center = (pin.bounds.mean(axis=0) - axis) @ turn(angle).T + axis - base
        # The rigid tip retains the prescribed pin position in its
        # local frame throughout the correction to the beam slope.
        distance = np.linalg.norm(xyz[lip] - center, axis=1)
        old = np.linalg.norm(rest[lip] @ rotation.T - center, axis=1)
        lip_motion.append(abs(distance - old).max())
        body = fcl.CollisionObject(shape(xyz + base, finger.faces))
        gaps.append(gap(body, stud))
        fixed.append(gap(frozen, stud))

    print("Poses, lever angles", len(poses), len(shapes))
    print("Heel motion, peak centreline strain, width change",
          max(drift), max(stretch), max(widths))
    print("Stud clearance and maximum pocket error", min(gaps), max(gaps), max(lip_motion))
    print("Frozen finger interference at pull samples",
          [i for i in range(33) if fixed[list(controls).index(f"pull{i}")] <= 0])
    assert max(drift) < 1e-6
    assert max(stretch) < 0.001 and max(widths) < 1e-6
    assert min(gaps) > 0.007 and max(gaps) < 0.011 and max(lip_motion) < 1e-6
    check_banks(scene, axis, stud, frozen, controls)
    for phase in ("pull", "in"):
        for i in (0, 16, 32):
            assert (fixed[list(controls).index(f"{phase}{i}")] <= 0) == (i == 16)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rigid", action="store_true")
    check(parser.parse_args().rigid)
