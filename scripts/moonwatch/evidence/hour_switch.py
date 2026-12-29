"""Test the hour recorder pickup on the exported triangles.

Run from the repository root with the dependencies of dial_journals.py.
An optional GLB argument allows the previous asset as a negative control.
The dtK 3861 observations, fit limits and model dimensions are in HOUR-SWITCH.md.
"""

import json
import subprocess
import sys

import numpy as np
import trimesh
from chrono_bridge import MODEL, POSES, axis, body, distance, solids
from dial_journals import radial
from gears import rotation


def cylinder_center(mesh):
    return mesh.bounds.mean(axis=0)[:2]


def flanks(blade, origin, head):
    # Cut the actual web, independently of the slotted head and eye ring.
    # Positive u runs to the small head. Signed v distinguishes a mirror
    # image from the outside flank seen on the loose dtK 3 switch.
    q = head - origin
    frame = np.column_stack([q, (-q[1], q[0])]) / (q @ q)
    segments = trimesh.intersections.mesh_plane(blade, [0, 0, 1], [0, 0, -2.61])
    uv = (segments[:, :, :2] - origin) @ frame
    # Model regression windows at stations visible in the loose photograph.
    for u, low, high in (
        (-0.75, -0.21, -0.025),
        (-0.6, -0.236, -0.03),
        (-0.45, -0.234, -0.01),
        (-0.3, -0.231, 0.031),
        (0.3, -0.211, 0.043),
        (0.5, -0.158, 0.045),
        (0.7, -0.096, 0.092),
    ):
        x, y = uv[:, :, 0].T
        mask = (x < u) != (y < u)
        a, b = uv[mask, :, 1].T
        v = np.sort(a + (b - a) * (u - x[mask]) / (y[mask] - x[mask]))
        print("web", u, v.round(4))
        assert len(v) == 2 and np.max(abs(v - [low, high])) < 0.026, (u, v)
    points = (blade.vertices[:, :2] - origin) @ frame
    reach = np.linalg.norm(points[points[:, 0] < 0], axis=1).max()
    print("input reach / captive screw span", reach)
    assert 1.05 < reach < 1.08


def passage(scene, group):
    # Keep every face that can be near the pin. This includes the bevel,
    # channel walls and both faces of the plate, even if batched together.
    mesh = trimesh.util.concatenate(list(solids(scene, group)))
    bounds = mesh.triangles[:, :, :2]
    keep = np.all(bounds.max(axis=1) >= [10.7, 0.1], axis=1) & np.all(
        bounds.min(axis=1) <= [13.4, 2.8], axis=1
    )
    mesh.update_faces(keep)
    mesh.remove_unreferenced_vertices()
    if group in ("plate", "dialPlate"):
        for z in ([-1.97, -1.52, -1.07] if group == "plate" else [-2.072]):
            rim = radial(mesh, [12.01, 1.4], z)
            # The 0.008 slab bevel leaves a working radius of 0.702.
            # The 72 chords lose at most 0.00068 at this radius.
            assert np.max(abs(rim - 0.702)) < 0.001, (group, z, rim)
    return body(mesh)


def movable(mesh, pivot):
    origin = np.r_[pivot, 0]
    obj = body(mesh.copy().apply_translation(-origin))
    obj.setTranslation(origin)
    return obj


def force(driver, driven, shift):
    original = driver.getTranslation()
    driver.setTranslation(original + np.r_[shift, 0])
    assert distance(driver, driven) <= 0, "forced overtravel did not reach the working face"
    driver.setTranslation(original)


def check(scene):
    yoke = axis(scene, "switchTail")
    center = axis(scene, "hourSwitch")
    lock = axis(scene, "hourLock")
    (shaft,) = [s for s in solids(scene, "switchTail", "steel") if s.extents[2] > 5]
    (arm,) = solids(scene, "switchTail", "brushed")
    (web,) = [s for s in solids(scene, "hourSwitch", "brushed") if s.extents[0] > 3]
    (cap,) = [s for s in solids(scene, "hourSwitch", "silver") if s.extents[2] > 0.3]
    (land,) = [
        s for s in solids(scene, "hourLock", "steel")
        if abs(s.bounds[1, 2] + 2.757) < 1e-5
    ]
    pin_center = cylinder_center(shaft)
    screw = cylinder_center(cap)
    np.testing.assert_allclose(center, [9.2, -2.84], atol=1e-6)
    np.testing.assert_allclose(screw, [7.25004, -7.30048], atol=1e-6)
    np.testing.assert_allclose(yoke, [9.585, -4.941], atol=1e-6)
    assert distance(body(shaft), body(arm)) <= 0
    assert distance(body(web), body(cap)) <= 0
    np.testing.assert_allclose(shaft.bounds[:, 2], [-2.719, 2.758], atol=2e-6)
    for z in (-2.615, -1.8, 1.5, 2.68):
        radius = radial(shaft, pin_center, z)
        ratio = 2 * radius / np.linalg.norm(pin_center - yoke)
        assert np.all((0.122 < ratio) & (ratio < 0.124)), (z, ratio)
    flanks(web, center, screw)

    port = [passage(scene, g) for g in ("plate", "dialPlate", "bridge", "centerBridge")]
    pin = movable(shaft, yoke)
    blade = movable(web, center)
    head = movable(cap, center)
    stop = movable(land, lock)
    poses = json.loads(subprocess.check_output(["node", POSES]))
    angles = {
        tuple(round(p["rotation"][k], 10) for k in ("switchTail", "hourSwitch", "hourLock"))
        for tab in ("frames", "controls", "clutch")
        for p in poses[tab].values()
    }
    gaps = []
    opened = []
    distinct = set()
    for a, b, c in sorted(angles):
        pin.setRotation(rotation(a, False))
        blade.setRotation(rotation(b, False))
        head.setRotation(rotation(b, False))
        stop.setRotation(rotation(c, False))
        d = distance(head, stop)
        if b == 0 and c < 0:
            opened.append(d)
            continue
        distinct.add((a, b))
        g = distance(pin, blade)
        clear = [distance(pin, s) for s in port]
        gaps.append([g, d, *clear])
        # An extra 0.012 toward either loaded face must cause interference.
        force(pin, blade, [-0.010, 0.0066])
        force(head, stop, [0.0, -0.012])
    lo, hi = np.min(gaps, axis=0), np.max(gaps, axis=0)
    print(len(distinct), "pin, screw, plate, dial plate, bridge, upper port")
    print("min", lo.round(7), "max", hi.round(7))
    print(len(opened), "reset separations", min(opened), max(opened))
    assert len(distinct) >= 30 and len(opened) >= 10
    assert lo[0] > 0.0049 and hi[0] < 0.0053
    assert lo[1] > 0.0049 and hi[1] < 0.007
    assert np.min(lo[2:]) > 0.015
    assert min(opened) > hi[1] and max(opened) > 0.1


if __name__ == "__main__":
    check(trimesh.load_scene(sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False))
