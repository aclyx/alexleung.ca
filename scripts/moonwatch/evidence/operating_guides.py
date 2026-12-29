"""Minimum distances to the upper pusher guides and pawl in the exported movement."""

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
    if group not in nearby and group not in ("startPivot", "pawl"):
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
        meta = scene.graph.transforms.edge_data[group, node]["metadata"]
        fixed = meta.get("fixed", False)
        pieces[group, fixed].append(mesh)
        finish = mesh.visual.material.name
        if group == "upperLever" and finish == "brushed":
            pieces["blade", fixed].append(mesh)
            origins["blade"] = origins[group]
        if group == "pawl" and finish == "polish":
            pieces["post", fixed].append(mesh)
            origins["post"] = origins[group]
        if group == "upperLever" and finish == "brushed":
            pieces["blade", fixed].append(mesh)
            origins["blade"] = origins[group]
        if group == "pawl" and finish == "polish":
            pieces["post", fixed].append(mesh)
            origins["post"] = origins[group]
        if group == "upperLever" and finish == "steel" and not meta.get("seat"):
            # The stud lies entirely at positive world Y, the cup at negative Y.
            # No triangle may straddle the space between it and the cup.
            fork = mesh.triangles[:, :, 1] < 0
            assert np.all(fork.all(axis=1) == fork.any(axis=1))
            assert fork.any() and not fork.all()
            pieces["cup", fixed].append(mesh.submesh([fork.all(axis=1)], append=True))
            origins["cup"] = origins[group]
            pieces["bare", fixed].append(mesh.submesh([~fork.all(axis=1)], append=True))
        elif group == "upperLever":
            pieces["bare", fixed].append(mesh)
            pieces["bare", fixed].append(mesh.submesh([~fork.all(axis=1)], append=True))
        elif group == "upperLever":
            pieces["bare", fixed].append(mesh)
        if group == "pawl" and finish == "brushed":
            pieces["web", fixed].append(mesh)
            origins["web"] = origins[group]

origins["bare"] = origins["upperLever"]
origins["bare"] = origins["upperLever"]
bodies = defaultdict(dict)
for (group, fixed), parts in pieces.items():
    mesh = trimesh.util.concatenate(parts)
    bodies[group][fixed] = fcl.CollisionObject(
        shape(mesh.vertices - origins[group], mesh.faces)
    )


def transform(name, pose):
    assert name not in pose["axial"]
    xy = pose["translation"].get(name, origins[name][:2])
    return (*xy, pose["rotation"].get(name, 0))


def place(name, state):
    x, y, angle = state
    c, s = np.cos(angle), np.sin(angle)
    for fixed, body in bodies[name].items():
        if not fixed:
            body.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))
        body.setTranslation(np.array([x, y, origins[name][2]]))


def measure(left, right, drive_left, drive_right):
    distances = {}
    times = []
    for bank in ("frames", "controls"):
        for label, pose in poses[bank].items():
            pair = transform(drive_left, pose), transform(drive_right, pose)
            if pair not in distances:
                place(left, pair[0])
                place(right, pair[1])
                distances[pair] = min(
                    fcl.distance(a, b)
                    for a in bodies[left].values()
                    for b in bodies[right].values()
                )
            times.append((distances[pair], label))
    low, label = min(times)
    high = max(distances.values())
    print(
        left, right, len(times), len(distances), f"{low:.7f}", f"{high:.7f}", label, sep=","
    )
    assert len(times) == 1052 and low > 0, (left, right, label, low)
    return low, high, len(distances)


print("guide,neighbour,poses,unique_transforms,minimum,maximum,closest")
for guide in guides:
    for name in nearby:
        measure(guide, name, guide, name)

# Check all faces including the raised post for clipping. Then isolate the
# working surfaces so a close pass by the post cannot hide a missing socket.
for name in ("upperLever", "pawl", "cup", "web"):
    assert set(bodies[name]) == {False}, name
measure("upperLever", "pawl", "upperLever", "pawl")
low, high, count = measure("cup", "web", "upperLever", "pawl")
assert count == 144, count
assert abs(low - 0.0088911) < 1e-5 and abs(high - 0.0088916) < 1e-5, (low, high)

# Ablate only the hidden saddle. Include the entire visible pawl and
# pin, and every other surface of the lever, including the pusher stud.
# A near miss by the raised pin is not a substitute thrust contact.
for name in ("bare", "blade", "post"):
    assert set(bodies[name]) == {False}, name
for a, b in (("bare", "pawl"), ("blade", "web"), ("bare", "post")):
    minimum, maximum, count = measure(a, b, "upperLever", "pawl")
    assert count == 144
    if b == "web":
        assert abs(minimum - 0.084) < 1e-5 and abs(maximum - 0.084) < 1e-5
    else:
        assert minimum > 0.02, (a, b, minimum)


def check_thrust():
    # A lagging pawl should be caught by the inside of the socket.
    # Find that direction in the exported steel, independent of the pin.
    cup = pieces["cup", False][0]
    direction = cup.center_mass[:2] - origins["pawl"][:2]
    direction /= np.linalg.norm(direction)
    seen = set()
    for bank in ("frames", "controls"):
        for pose in poses[bank].values():
            driver = transform("upperLever", pose)
            driven = transform("pawl", pose)
            if (driver, driven) in seen:
                continue
            seen.add((driver, driven))
            a = driver[2]
            c, s = np.cos(a), np.sin(a)
            normal = np.array([[c, -s], [s, c]]) @ direction
            place("cup", driver)
            place("bare", driver)
            for shift in (-0.012, 0.012):
                state = (*np.array(driven[:2]) + normal * shift, driven[2])
                place("web", state)
                place("pawl", state)
                gap = fcl.distance(bodies["cup"][False], bodies["web"][False])
                absent = fcl.distance(bodies["bare"][False], bodies["pawl"][False])
                assert absent > 0, (driver, driven, absent)
                if shift > 0:
                    assert gap <= 0, (driver, driven, gap)
                else:
                    assert gap > 0.012, (driver, driven, gap)
    assert len(seen) == 144
    print("Thrust, release and missing socket control", len(seen), "poses")


check_thrust()

# Ablate only the hidden saddle. Include the entire visible pawl and
# pin, and every other surface of the lever, including the pusher stud.
# A near miss by the raised pin is not a substitute thrust contact.
for name in ("bare", "blade", "post"):
    assert set(bodies[name]) == {False}, name
for a, b in (("bare", "pawl"), ("blade", "web"), ("bare", "post")):
    minimum, maximum, count = measure(a, b, "upperLever", "pawl")
    assert count == 144
    if b == "web":
        assert abs(minimum - 0.084) < 1e-5 and abs(maximum - 0.084) < 1e-5
    else:
        assert minimum > 0.02, (a, b, minimum)


def check_thrust():
    # A lagging pawl should be caught by the inside of the socket.
    # Find that direction in the exported steel, independent of the pin.
    cup = pieces["cup", False][0]
    direction = cup.center_mass[:2] - origins["pawl"][:2]
    direction /= np.linalg.norm(direction)
    seen = set()
    for bank in ("frames", "controls"):
        for pose in poses[bank].values():
            driver = transform("upperLever", pose)
            driven = transform("pawl", pose)
            if (driver, driven) in seen:
                continue
            seen.add((driver, driven))
            a = driver[2]
            c, s = np.cos(a), np.sin(a)
            normal = np.array([[c, -s], [s, c]]) @ direction
            place("cup", driver)
            place("bare", driver)
            for shift in (-0.012, 0.012):
                state = (*np.array(driven[:2]) + normal * shift, driven[2])
                place("web", state)
                place("pawl", state)
                gap = fcl.distance(bodies["cup"][False], bodies["web"][False])
                absent = fcl.distance(bodies["bare"][False], bodies["pawl"][False])
                assert absent > 0, (driver, driven, absent)
                if shift > 0:
                    assert gap <= 0, (driver, driven, gap)
                else:
                    assert gap > 0.012, (driver, driven, gap)
    assert len(seen) == 144
    print("Thrust, release and missing socket control", len(seen), "poses")


check_thrust()
