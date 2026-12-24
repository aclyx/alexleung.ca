"""Test two interpretations of a one degree clockwise shift seen through the back."""

import csv
import json
import sys
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import fcl
import numpy as np
import trimesh

sys.path.insert(0, str(Path("scripts/moonwatch/evidence").resolve()))
from assembly import shape

# This historical negative control changes only the old raised angle.
# Never combine the new geometry with the old registration.
if len(sys.argv) != 2:
    raise SystemExit("Pass the validation kit root containing edition28.")
results = Path(sys.argv[1]) / "edition28/results"
frames = json.loads((results / "v28/poses.json").read_text())["frames"]
with ZipFile(results / "source-v28.zip") as bundle:
    model = BytesIO(bundle.read("alexleung.ca/public/assets/moonwatch/movement.glb"))
parts = [
    "hammer",
    "hammerFeet",
    "hammerBolt",
    "brake",
    "cam",
    "upperLever",
    "pawl",
    "lowerLever",
    "resetTrip",
    "hammerSpring",
    "tripSpring",
    "boltSpring",
    "boltGuide",
    "heart",
    "minuteHeart",
    "bridge",
    "works",
    "startPivot",
    "supports",
    "levers",
    "buttonScrews",
    "camPivot",
    "brakePivot",
]
mesh = trimesh.load_scene(model, file_type="glb", process=False)
objects = defaultdict(list)
axes = {}
for node in mesh.graph.nodes_geometry:
    k = mesh.graph.transforms.parents[node]
    if k not in parts:
        continue
    transform, key = mesh.graph[node]
    fixed = mesh.graph.transforms.edge_data[k, node]["metadata"].get("fixed", False)
    axes[k] = mesh.graph[k][0][:3, 3]
    objects[k, fixed].append(mesh.geometry[key].copy().apply_transform(transform))
bodies = {}
for (k, fixed), arr in objects.items():
    m = trimesh.util.concatenate(arr)
    bodies[k, fixed] = fcl.CollisionObject(shape(m.vertices - axes[k], m.faces))
nodes = ["hammer", "hammerFeet"]


def distances(name, angle, spring):
    pose = frames[name]
    assert pose["rotation"]["hammer"] == 0 and pose["rotation"]["hammerFeet"] == 0
    for (k, fixed), obj in bodies.items():
        a = pose["rotation"].get(k, 0)
        if k in nodes:
            a = angle
        if k == "hammerSpring":
            a = spring
        c, s = np.cos(a), np.sin(a)
        obj.setRotation(
            np.eye(3) if fixed else np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        )
        z = axes[k]
        obj.setTranslation(
            z.copy() if fixed else np.array([*pose["translation"].get(k, z[:2]), z[2]])
        )
    for k in nodes:
        for j in parts:
            if j in nodes:
                continue
            members = [o for (u, _), o in bodies.items() if j == u]
            collisions = any(
                fcl.collide(
                    bodies[k, False], o, fcl.CollisionRequest(), fcl.CollisionResult()
                )
                for o in members
            )
            yield (
                k,
                j,
                min(
                    fcl.distance(
                        bodies[k, False], o, fcl.DistanceRequest(), fcl.DistanceResult()
                    )
                    for o in members
                ),
                collisions,
            )


grid = np.array([0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.15, 0.2, 0.25, 0.5, 0.75, 1, 1.1])
angles = np.radians(np.r_[-grid, grid])
# Historical v28 constants. Re-evaluate the old spring triangle only,
# so this negative control does not silently adopt later geometry.
scale = 0.027 * 502 / 343
pad = complex(230 - 365.5, 371 - 647) * scale
pivot = complex(-134, -357) * 0.027
root = complex(321, -297) * 0.027
toe = complex(-5.21, -11.64) - root
v = pivot - root + (pad - pivot) * np.exp(1j * (angles + 0.112))
d, r = abs(toe), np.abs(v)
springs = (
    np.angle(v) + np.arccos((d * d + r * r - 0.541**2) / (2 * d * r)) - np.angle(toe)
)
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(
    ["pose", "delta_deg", "group", "neighbor", "distance_model_mm", "intersection"]
)
for i, (a, t) in enumerate(zip(angles, springs, strict=True)):
    label = "held" if i < len(grid) else "run2"
    for k, j, d, collisions in distances(label, a, t):
        out.writerow(
            [
                label,
                round(float(np.degrees(a)), 3),
                k,
                j,
                round(float(d), 7) if d >= 0 else "",
                int(collisions),
            ]
        )
