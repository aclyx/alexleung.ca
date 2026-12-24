"""Minimum distances to both upper pusher guides in the exported movement."""

import json
import subprocess
from collections import defaultdict

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape

scene = trimesh.load_scene(MODEL, process=False)
poses = json.loads(subprocess.check_output(["node", POSES, "--minute"]))
guides = ("outer", "inner")
nearby = ("upperLever", "levers", "hammer", "hammerFeet", "tripSpring", "bridge")
pieces = defaultdict(list)
origins = {}
for node in scene.graph.nodes_geometry:
    group = scene.graph.transforms.parents[node]
    if group not in nearby and group != "startPivot":
        continue
    mat, key = scene.graph[node]
    mesh = scene.geometry[key].copy().apply_transform(mat)
    if group == "startPivot":
        # The exporter combines the two heads by finish. Split by axis.
        for i, name in enumerate(guides):
            mask = (mesh.triangles[:, :, 0] > -9) == i
            assert (mask.all(axis=1) == mask.any(axis=1)).all()
            if mask.any():
                pieces[name, True].append(mesh.submesh([mask.all(axis=1)], append=True))
                origins[name] = np.zeros(3)
    else:
        origins[group] = scene.graph[group][0][:3, 3]
        fixed = scene.graph.transforms.edge_data[group, node]["metadata"].get(
            "fixed", False
        )
        pieces[group, fixed].append(mesh)

bodies = defaultdict(dict)
for (group, fixed), parts in pieces.items():
    mesh = trimesh.util.concatenate(parts)
    bodies[group][fixed] = fcl.CollisionObject(
        shape(mesh.vertices - origins[group], mesh.faces)
    )

print("guide,neighbour,poses,unique_transforms,minimum,maximum,closest")
for guide in guides:
    for name in nearby:
        assert name in bodies, name
        distances = {}
        times = []
        for bank in ("frames", "controls"):
            for label, pose in poses[bank].items():
                origin = origins[name]
                xy = pose["translation"].get(name, origin[:2])
                angle = pose["rotation"].get(name, 0)
                assert name not in pose["axial"]
                transform = (*xy, angle)
                if transform not in distances:
                    c, s = np.cos(angle), np.sin(angle)
                    gaps = []
                    for fixed, body in bodies[name].items():
                        if not fixed:
                            body.setRotation(
                                np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
                            )
                        body.setTranslation(np.array([*xy, origin[2]]))
                        gaps.append(fcl.distance(bodies[guide][True], body))
                    distances[transform] = min(gaps)
                times.append((distances[transform], label))
        low, label = min(times)
        print(
            guide,
            name,
            len(times),
            len(distances),
            f"{low:.7f}",
            f"{max(distances.values()):.7f}",
            label,
            sep=",",
        )
        assert low > 0, (guide, name, label, low)
