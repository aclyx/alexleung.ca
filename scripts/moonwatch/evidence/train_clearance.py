"""Check both meshes at the proposed intermediate bearing on the finished GLB.

Run from the repository root with the same dependencies as assembly.py.
This supplements the whole-watch poses with small steps within a tooth pitch.
"""

import json
import math
import subprocess

import fcl
import numpy as np
from assembly import POSES
from gears import PAIRS
from trimesh import load_scene
from trimesh.util import concatenate


def component(scene, name):
    center = scene.graph[name][0][:3, 3]
    geometry = []
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] == name:
            matrix, key = scene.graph[node]
            geometry.append(scene.geometry[key].copy().apply_transform(matrix))
    mesh = concatenate(geometry)
    model = fcl.BVHModel()
    model.beginModel(len(mesh.faces), len(mesh.vertices))
    model.addSubModel(mesh.vertices - center, mesh.faces)
    model.endModel()
    body = fcl.CollisionObject(model)
    body.setTranslation(center)
    return body


def audit():
    scene = load_scene("public/assets/moonwatch/movement.glb", process=False)
    bodies = {
        key: component(scene, key) for key in ("fourth", "intermediate", "escape")
    }
    frames = json.loads(subprocess.check_output(["node", POSES]))["frames"]
    for a, b, teeth, leaves, direction, pose in PAIRS:
        if a not in bodies or b not in bodies:
            continue
        initial = frames[pose]["rotation"]
        gaps = []
        for t in np.linspace(0, math.tau / teeth, 481):
            for key, angle in [
                (a, initial[a] + t),
                (b, initial[b] + direction * t * teeth / leaves),
            ]:
                u, v = math.cos(angle), math.sin(angle)
                bodies[key].setRotation(np.array([[u, -v, 0], [v, u, 0], [0, 0, 1]]))
            gaps.append(
                fcl.distance(
                    bodies[a], bodies[b], fcl.DistanceRequest(), fcl.DistanceResult()
                )
            )
        print(a, b, len(gaps), "minimum", min(gaps), "maximum", max(gaps))
        if min(gaps) <= 0:
            raise ValueError(f"Check hub and tooth clearance between {a} and {b}")


if __name__ == "__main__":
    audit()
