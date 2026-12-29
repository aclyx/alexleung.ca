"""Test the loose dial-side openings and their assembled counterparts.

From the repository root, run with the dependencies of chrono_bridge.py.
Optional argument is a different GLB, for example an earlier negative control.
Measurements are in model millimetres. The service photographs show pierced
blanks and part ownership, not factory bore sizes or running clearances.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import trimesh

from chrono_bridge import MODEL, POSES, axis, body, distance, solids


def pieces(scene, name, stationary):
    """Remove the tagged hardware, preserving every triangle of the blank."""
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != name:
            continue
        meta = scene.graph.transforms.edge_data[name, node]["metadata"]
        if bool(meta.get("fixed")) == stationary:
            transform, key = scene.graph[node]
            yield scene.geometry[key].copy().apply_transform(transform)


def through_radius(mesh, xy):
    # Collapse every non-edge-on triangle onto the plane of the part.
    # This rejects a web hidden under a ring, even a very thin one.
    tri = mesh.triangles.copy()
    tri[:, :, 2] = 0
    tri = tri[trimesh.triangles.area(tri) > 1e-12]
    p = np.r_[xy, 0]
    hits = trimesh.triangles.closest_point(tri, np.broadcast_to(p, (len(tri), 3)))
    return np.linalg.norm(hits - p, axis=1).min()


def radial(mesh, xy, level, outer=False):
    segments = (
        trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, level])[:, :, :2] - xy
    )
    # Stagger the cuts away from the tessellation seams.
    a = (np.arange(72) + 0.31) * np.pi / 36
    u = np.column_stack([np.cos(a), np.sin(a)])
    v = np.column_stack([-np.sin(a), np.cos(a)])
    results = []
    for direction, normal in zip(u, v):
        x, y = (segments @ normal).T
        hit = (x < 0) != (y < 0)
        p, q = (segments[hit] @ direction).T
        t = p + x[hit] / (x[hit] - y[hit]) * (q - p)
        assert np.any(t > 0), (xy, level, direction)
        results.append((max if outer else min)(t[t > 0]))
    return np.asarray(results)


def check(scene):
    fixed = list(solids(scene, "dialPlate"))
    lock = axis(scene, "hourLock")
    # Openings of the loose parts in DTK 3, 38, 41 and 43. The shelf
    # post is distinct from both the lock pivot and its moving tail pin.
    locator = np.array([5.30, -10.56])
    yoke = axis(scene, "yoke")
    centers = {
        "hourLock": lock,
        "hourSwitch": axis(scene, "hourSwitch"),
        "lockSpring": axis(scene, "lockSpring"),
        "hourBridge": locator,
        "yoke": yoke,
        "settingBridge": yoke,
    }
    # Nominal opening bands are deliberately wider than the polygon
    # chord error. For a 72-sided r=0.61 bore that error is 0.00059.
    checks = [
        ("hourLock", -3.058, 0.606, 0.590),
        ("hourSwitch", -2.620, 0.502, 0.487),
        ("lockSpring", -3.126, 0.341, 0.324),
        ("hourBridge", -2.980, 0.297, 0.257),
        ("yoke", -2.650, 0.234, 0.219),
        ("settingBridge", -3.135, 0.248, 0.219),
    ]
    blanks = {}
    studs = {}
    for name, level, bore, radius in checks:
        xy = centers[name]
        if name in ("hourBridge", "settingBridge"):
            blank = trimesh.util.concatenate(list(solids(scene, name)))
        else:
            stock = list(pieces(scene, name, False))
            if name == "lockSpring":
                # Its broad stationary heel is attached to the slender span.
                stock.extend(solids(scene, name, "brushed"))
            blank = trimesh.util.concatenate(stock)
        blanks[name] = blank
        opening = through_radius(blank, xy)
        assert bore - 0.002 < opening < bore + 0.002, (name, "open eye", opening)
        pool = (
            list(solids(scene, name, "steel"))
            if name in ("hourLock", "hourSwitch", "lockSpring")
            else fixed
        )
        (pin,) = [
            m
            for m in pool
            if np.linalg.norm(m.bounds.mean(axis=0)[:2] - xy) < 1e-4
            and m.bounds[0, 2] < level < m.bounds[1, 2]
            and abs(m.extents[0] / 2 - radius) < 0.001
        ]
        studs[name] = pin
        wall = radial(blank, xy, level)
        shaft = radial(pin, xy, level)
        assert np.max(abs(wall - bore)) < 0.002, (name, wall)
        assert np.max(abs(shaft - radius)) < 0.002, (name, shaft)
        gap = wall - shaft
        assert gap.min() > 0.012 and gap.max() < 0.042
        support, moving = body(pin), body(blank)
        assert distance(support, moving) > 0.012
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            support.setTranslation((bore - radius + 0.005) * np.array([dx, dy, 0]))
            assert distance(support, moving) <= 0, (name, "no bearing", dx, dy)
        print(
            f"{name} through radius {opening:.5f}, gap {gap.min():.5f}–{gap.max():.5f}"
        )

    for name in ("hourLock", "hourSwitch", "lockSpring"):
        # A journal with no support below the shank cannot pass.
        xy = centers[name]
        hardware = trimesh.util.concatenate(list(pieces(scene, name, True)))
        head = body(hardware)
        (boss,) = [
            m for m in fixed if np.linalg.norm(m.bounds.mean(axis=0)[:2] - xy) < 1e-4
        ]
        low = boss.bounds[0, 2]
        length = hardware.bounds[1, 2] - low
        assert length > 0.34, (name, length)
        for z in np.linspace(low + 0.04, low + length - 0.04, 5):
            pilot = radial(hardware, xy, z, outer=True)
            seat = radial(boss, xy, z)
            assert np.all((seat - pilot > 0.01) & (seat - pilot < 0.071))
        bearing = body(boss)
        assert 0.00499 < distance(head, bearing) < 0.00501
        head.setTranslation(np.array([0, 0, 0.007]))
        assert distance(head, bearing) <= 0, name
        print(f"{name} pilot overlap {length:.4f}")

    # Check the pin left behind in DTK 39, 42 and 45 through the second
    # port of the moving lock during start, stop and reset. The aperture
    # is a relief, not the working pivot, so the separation changes.
    pin = body(studs["hourBridge"])
    arm = body(blanks["hourLock"].copy().apply_translation(-np.r_[lock, 0]))
    arm.setTranslation(np.r_[lock, 0])
    poses = json.loads(subprocess.check_output(["node", POSES]))
    angles = {
        p["rotation"]["hourLock"]
        for series in ("frames", "controls")
        for p in poses[series].values()
    }
    gaps = []
    for angle in angles:
        c, s = np.cos(angle), np.sin(angle)
        arm.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))
        gaps.append(distance(arm, pin))
    assert len(angles) >= 10
    assert 0.06 < min(gaps) < 0.08 and 0.14 < max(gaps) < 0.15
    print(f"{len(angles)} lock angles, locator {min(gaps):.5f}–{max(gaps):.5f}")


if __name__ == "__main__":
    check(
        trimesh.load_scene(
            Path(sys.argv[1]) if len(sys.argv) > 1 else MODEL, process=False
        )
    )
