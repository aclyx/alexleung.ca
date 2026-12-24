"""Check fitting labels against the actual head material, in parent axes.

The axial interval comes from the fitting record. A ray that only meets
another part or meets the plate outside that interval does not count.
This cannot verify the thread or determine what the real head retains.
"""

import csv
import json
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
import trimesh

model = Path("public/assets/moonwatch/movement.glb")
binary = model.read_bytes()
nodes = json.loads(binary[20 : 20 + int.from_bytes(binary[12:16], "little")])["nodes"]
scene = trimesh.load_scene(model, process=False)
groups = defaultdict(list)
for key in scene.graph.nodes_geometry:
    parent = scene.graph.transforms.parents[key]
    matrix, mesh = scene.graph[key]
    origin = scene.graph[parent][0][:3, 3]
    groups[parent].append(
        scene.geometry[mesh].copy().apply_transform(matrix).triangles - origin
    )


def section(triangles, item):
    x, y, z, r, height = (item[k] for k in ("x", "y", "z", "r", "height"))
    points = triangles - [x, y, z]
    lo, hi = points.min(axis=1), points.max(axis=1)
    candidates = points[
        np.all((hi >= [-r, -r, -0.0001]) & (lo <= [r, r, height + 0.0001]), axis=1)
    ]
    a, b, c = candidates.transpose(1, 0, 2)
    u, v = b - a, c - a
    det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    det[np.abs(det) < 1e-13] = np.nan
    hits = []
    for radius in [0.2, 0.5, 0.75]:
        count = 0
        for theta in (np.arange(12) + 0.25) * np.pi / 6:
            dx = radius * r * np.cos(theta) - a[:, 0]
            dy = radius * r * np.sin(theta) - a[:, 1]
            s = (v[:, 1] * dx - v[:, 0] * dy) / det
            t = (u[:, 0] * dy - u[:, 1] * dx) / det
            depth = a[:, 2] + s * u[:, 2] + t * v[:, 2]
            count += int(
                np.any(
                    (s >= 0)
                    & (t >= 0)
                    & (s + t <= 1)
                    & (depth >= -0.0001)
                    & (depth <= height + 0.0001)
                )
            )
        hits.append(count)
    return hits


out = csv.writer(sys.stdout)
out.writerow(
    ["id", "name", "x", "y", "z", "radius", "height", "hits_20", "hits_50", "hits_75"]
)
count = 0
misses = []
for node in nodes:
    for i, item in enumerate(node.get("extras", {}).get("fittings", []), 1):
        key = node["name"]
        identifier = f"{key}.seat.{i}"
        hits = section(np.concatenate(groups[key]), item)
        out.writerow(
            [
                identifier,
                item["title"],
                *[item[k] for k in ("x", "y", "z", "r", "height")],
                *hits,
            ]
        )
        count += 1
        # The four sideways timing masses are narrow bars at the rim.
        # A tubular bearing must leave its center open to the counter.
        if item["title"] == "Balance timing screw":
            valid = hits[0] == 12 and hits[1] >= 8 and 0 < hits[2] < hits[1]
        elif item["title"] == "Crown wheel bearing":
            valid = hits[0] == 0 and hits[2] == 12
        else:
            valid = min(hits) == 12
        if not valid:
            misses.append(identifier)
assert count == 47, count
assert not any(
    f["title"] == "Recessed support screw"
    for node in nodes
    for f in node.get("extras", {}).get("fittings", [])
)
assert not misses, misses
