"""Check the actual teeth and groove through the rapid reversal test.

Run from the project root with assembly.py's dependencies and SciPy.
"""

import json
import subprocess
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from keyless_contact import gap
from scipy.spatial.transform import Rotation
from stop_drive import components


def check(centred, seats=False):
    script = Path(__file__).with_name("stem_seats.mjs" if seats else "selector_phase.mjs")
    command = ["node", script, "--poses"]
    if centred:
        command.append("--centred")
    print("Half-pitch interruptions" if seats else ("Centred stock" if centred else "Driven reversal"))
    samples = json.loads(subprocess.check_output(command))
    cycles = (6, 640) if seats else (20, 50)
    assert len(samples) == np.prod(cycles)
    scene = trimesh.load_scene(MODEL, process=False)
    meshes = components(scene)
    origin = {g: scene.graph[g][0][:3, 3] for g in meshes}
    bodies = {
        name: fcl.CollisionObject(shape(m.vertices - origin[g], m.faces))
        for g, parts in meshes.items()
        for name, m in parts.items()
    }
    pairs = [
        ("slider", "windingPinion"),
        ("slider", "settingGear"),
        ("toe", "winding"),
        ("toe", "setting"),
        ("toe", "floor"),
        ("horn", "winding"),
        ("horn", "setting"),
        ("horn", "floor"),
        ("tip", "balance"),
    ]
    values = []
    for p in samples:
        for g, parts in meshes.items():
            xyz = origin[g].copy()
            if g in p["translation"]:
                xyz[:2] = p["translation"][g]
            if g in p["axial"]:
                rotation = Rotation.from_euler("x", p["axial"][g])
            else:
                rotation = Rotation.from_euler("z", p["rotation"][g])
            for name in parts:
                bodies[name].setRotation(rotation.as_matrix())
                bodies[name].setTranslation(xyz)
        values.append([gap(bodies[a], bodies[b]) for a, b in pairs])
    for pair, row in zip(pairs, np.array(values).T, strict=True):
        print(*pair, len(row), row.min(), row.max())
        if seats and pair == ("tip", "balance"):
            # These strokes reach both detents. The short reversals below
            # stay clear of the rim. Use the full-stroke hack and release
            # criteria from the independent keyless sweep at the two ends.
            assert row.min() > 0
            assert np.all(row[319::640] > 0.4)
            assert np.all((row[639::640] > 0.000098) & (row[639::640] <= 0.000152))
            continue
        if centred or pair[0] not in ("toe", "horn") or pair[1] == "floor":
            assert row.min() > 0.005
            continue
        # Retain the original clearance gate for centred stock above.
        # Operating riders must actually reach both shoulders in *each*
        # round trip, with the 0.0001 mm mesh film at the loaded face.
        assert np.all(np.abs(row.reshape(cycles).min(axis=1) - 0.0001) < 2e-7)
        assert np.all(row.reshape(cycles).max(axis=1) > 0.005)
    if not centred:
        distances = np.array(values)
        if seats:
            free = distances[:, :2].max(axis=1)
            print("Minimum clearance to the free gear", free.min())
            assert np.all(free > 0.005)
        for start in (2, 5):
            # Never pinch a rider between the two thrust planes.
            assert np.all(distances[:, start:start + 2].max(axis=1) > 0.005)


if __name__ == "__main__":
    check(centred=True)
    check(centred=False)
    check(centred=False, seats=True)
