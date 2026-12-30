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


def check():
    script = Path(__file__).with_name("selector_phase.mjs")
    samples = json.loads(subprocess.check_output(["node", script, "--poses"]))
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
        assert row.min() > 0.005


if __name__ == "__main__":
    check()
