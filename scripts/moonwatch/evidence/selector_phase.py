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


def check(centred):
    script = Path(__file__).with_name("selector_phase.mjs")
    command = ["node", script, "--poses"]
    if centred:
        command.append("--centred")
    print("Centred stock" if centred else "Driven reversal")
    samples = json.loads(subprocess.check_output(command))
    assert len(samples) == 1000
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
        if centred or pair[0] not in ("toe", "horn") or pair[1] == "floor":
            assert row.min() > 0.005
            continue
        # Retain the original clearance gate for centred stock above.
        # Operating riders must actually reach both shoulders in *each*
        # round trip, with the 0.0001 mm mesh film at the loaded face.
        assert np.all(np.abs(row.reshape(20, 50).min(axis=1) - 0.0001) < 2e-7)
        assert np.all(row.reshape(20, 50).max(axis=1) > 0.005)
    if not centred:
        distances = np.array(values)
        for start in (2, 5):
            # Never pinch a rider between the two thrust planes.
            assert np.all(distances[:, start:start + 2].max(axis=1) > 0.005)


if __name__ == "__main__":
    check(centred=True)
    check(centred=False)
