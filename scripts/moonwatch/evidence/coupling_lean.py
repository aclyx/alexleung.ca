"""Can a tilted coupling clear the raised runner?

Run at the repository root. Local geometric counterexample with parallel
runner and drive axes. No loads are assigned. This test uses the same
post-restart pose as chrono_states.py.
"""

import json
import subprocess
from math import cos, tan

import numpy as np
import trimesh
from chrono_bridge import MODEL, POSES, axis, body, distance
from chrono_states import Surface
from gears import rotation
from scipy.spatial.transform import Rotation


def check(scene, pose):
    def get(name):
        pieces = []
        center = np.r_[axis(scene, name), 0]
        for node in scene.graph.nodes_geometry:
            if scene.graph.transforms.parents[node] != name:
                continue
            a, k = scene.graph[node]
            tag = scene.graph.transforms.edge_data[name, node]["metadata"].get(
                "contact"
            )
            if name == "runner" and tag == "runnerStaff":
                continue
            pieces.append(scene.geometry[k].copy().apply_transform(a))
        geo = trimesh.util.concatenate(pieces).apply_translation(-center)
        b = body(geo)
        xy = (
            pose["coupling"]
            if name == "coupling"
            else pose["translation"].get(name, center[:2])
        )
        b.setTranslation(np.r_[xy, 0.0])
        b.setRotation(rotation(pose["rotation"].get(name, 0), False))
        return geo, b

    mobile, wheel = get("coupling")
    web, runner = get("runner")
    fixed = {
        n: get(n)[1]
        for n in (
            "arm",
            "drive",
            "centerBridge",
            "bridge",
            "brake",
            "hammer",
            "hammerFeet",
            "works",
            "clutchSpring",
        )
    }
    a = wheel.getTranslation().copy()
    d = runner.getTranslation() - a
    span = np.linalg.norm(d)
    turn = wheel.getRotation().copy()
    normal = np.cross([0.0, 0.0, 1.0], d / span)
    pivot = np.array([0.0, 0.0, 2.596])
    # Hold 0.001 in reserve at both ends. Lean the coupling toward
    # the runner and raise its centre to clear its lower shoulder.
    lift = 0.042
    lean = 0.008
    start = -0.039
    dr = 0.32 * lean
    r_max = np.linalg.norm(mobile.vertices - pivot, axis=1).max()

    def place(f):
        t = f * lean
        T = Rotation.from_rotvec(t * normal).as_matrix()
        wheel.setRotation(T @ turn)
        wheel.setTranslation(
            a + pivot - T @ pivot + np.array([0.0, 0.0, start + f * dr])
        )
        runner.setTranslation(np.array([0.0, 0.0, lift]))

    def gaps():
        return np.array([distance(wheel, b) for b in [runner, *fixed.values()]])

    place(0)
    original = runner.getRotation().copy()
    half = rotation(np.pi / 160, False)
    runner.setRotation(half @ original)
    assert distance(wheel, runner) <= 0
    runner.setRotation(original)
    # Distance can decrease by at most the arc plus the translation.
    N = 48
    samples = []
    for f in (np.arange(N) + 0.5) / N:
        place(f)
        samples.append(gaps())
    lower = np.min(samples, axis=0) - (dr + r_max * lean) / (2 * N)
    print("Continuous lean from parallel displaced axes. Pairs", ["runner", *fixed])
    print("Minimum distance bounds", lower)
    assert lower.min() > 0
    place(1)
    runner.setRotation(half @ original)
    print("Half-pitch control, gap at tilt", distance(wheel, runner))
    assert distance(wheel, runner) > 0.003
    # In the near half plane any part of 023 that can meet 026
    # must project at least span - radius toward its axis. Maximize
    # the tilted height at that lower bound on horizontal distance.
    band = Surface(scene, "runner", "brass", 160)
    gear = Surface(scene, "coupling", "gold", 60)
    # Include complete triangles crossing either plane. The rib below
    # the web is closer to the mesh than the circular backing.
    below = web.triangles[:, :, 2].min(1) < band.z[0] - 1e-6
    inner = np.linalg.norm(web.triangles[below, :, :2], axis=2).max()
    above = mobile.triangles[:, :, 2].max(1) > gear.z[1] + 1e-6
    pin = np.linalg.norm(mobile.triangles[above, :, :2], axis=2).max()
    assert np.linalg.norm(web.vertices[:, :2], axis=1).max() <= band.radius + 1e-6
    assert np.linalg.norm(mobile.vertices[:, :2], axis=1).max() <= gear.radius + 1e-6
    print("Radii outside the two working heights", inner, pin)
    assert (
        gear.radius + r_max * lean + inner < span
        and pin + r_max * lean + band.radius < span
    )
    ceiling = (
        pivot[2]
        + start
        + dr
        + (gear.z[1] - pivot[2]) / cos(lean)
        - (span - band.radius) * tan(lean)
    )
    free = band.z[0] + lift - ceiling - 3e-6
    print("Coupling ceiling below runner, all-angle axial separation", ceiling, free)
    assert free > 0.0038


if __name__ == "__main__":
    pose = json.loads(subprocess.check_output(["node", POSES, "--minute"]))["frames"][
        "resume"
    ]
    check(trimesh.load_scene(MODEL, process=False), pose)
