"""Screen the minute-wheel support and exterior interfaces in the GLB.

Run from the repository root with the assembly.py environment. For the
negative control, pass an older GLB without a minute-wheel bearing.
"""

import argparse
from collections import defaultdict
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from bank_registration import affine


def register(scene):
    # Native 800 x 640 DTK plate views, exported PDF images 059 and
    # 062. Hold the minute-wheel centre out of every camera. The first
    # five controls stay on the train side. Add two setting-side posts
    # and then the apparent yoke pivot to test registration sensitivity.
    controls = (
        "center",
        "fourth",
        "third",
        "intermediate",
        "balance",
        "counter",
        "settingIdler",
        "yoke",
    )
    installed = [
        (399, 303),
        (266, 223),
        (297, 292),
        (305, 159),
        (442, 142),
        (536, 374),
        (537, 325),
        (668, 280),
    ]
    bare = [
        (402, 302),
        (276, 208),
        (300, 281),
        (322, 147),
        (463, 145),
        (531, 389),
        (537, 337),
        (672, 310),
    ]
    wheel, post = (475, 263), (482, 272)
    model = [scene.graph[k][0][:2, 3] for k in controls]
    axis = scene.graph["motion"][0][:2, 3]
    for n in range(5, 9):
        errors = [
            np.linalg.norm(np.r_[p, 1] @ affine(a[:n], b[:n]) - target)
            for a, b, p, target in (
                (installed, bare, wheel, post),
                (model, installed, axis, wheel),
                (model, bare, axis, post),
            )
        ]
        print(n, "controls, transfer / wheel / post error px", *np.round(errors, 3))


def surfaces(scene):
    groups = defaultdict(list)
    for node in scene.graph.nodes_geometry:
        part = scene.graph.transforms.parents[node]
        if part == "resetScale":
            continue
        data = scene.graph.transforms.edge_data[part, node]["metadata"]
        t, key = scene.graph[node]
        m = scene.geometry[key].copy().apply_transform(t)
        if part == "motion" and data.get("fixed"):
            part = "fixed on motion"
        groups[part].append(m)
    return {k: trimesh.util.concatenate(v) for k, v in groups.items()}


def window(mesh, center, half):
    # Clip actual triangles to the square. A vertex-only selection would
    # miss broad plate faces, and a bounding box could fill an open bore.
    v = mesh.vertices
    tri = v[mesh.faces, :2] - center[:2]
    keep = ((tri.min(1) <= half) & (tri.max(1) >= -half)).all(1)
    faces = mesh.faces[keep]
    for normal in np.r_[np.eye(3)[:2], -np.eye(3)[:2]]:
        if not len(faces):
            return None
        v, faces, _ = trimesh.intersections.slice_faces_plane(
            v, faces, normal, center - half * normal
        )
    if len(faces):
        z = v[faces, 2]
        return z.min(1), z.max(1)


def support(scene, groups, part, half):
    center = scene.graph[part][0][:3, 3]
    a, b = window(groups[part], center, half)
    low, high = a.min(), b.max()
    print(part, "local axial range", *np.round([low, high], 5))
    before, after, inside = [], [], set()
    for name, mesh in groups.items():
        if name == part:
            continue
        local = window(mesh, center, half)
        if local is None:
            continue
        lo, hi = local
        if (hi < low).any():
            before.append((low - hi[hi < low].max(), name))
        if (lo > high).any():
            after.append((lo[lo > high].min() - high, name))
        if np.any((hi >= low) & (lo <= high)):
            inside.add(name)
    if not inside and before and after:
        for side, (gap, name) in (("dial", min(before)), ("back", min(after))):
            print(side, name, round(gap, 6))
    print("overlapping surfaces", sorted(inside))
    return inside


def bore(triangles, axis):
    # Distance from the axis to the closest projected triangle, including
    # chords between tessellated points and any face spanning the centre.
    a = triangles[:, :, :2] - axis
    e = np.roll(a, -1, axis=1) - a
    cross = a[:, :, 0] * e[:, :, 1] - a[:, :, 1] * e[:, :, 0]
    if ((cross > 0).all(1) | (cross < 0).all(1)).any():
        return 0
    t = np.clip(-(a * e).sum(2) / np.maximum((e * e).sum(2), 1e-18), 0, 1)
    return np.linalg.norm(a + e * t[:, :, None], axis=2).min()


def bearing(scene, groups):
    axis = scene.graph["motion"][0][:2, 3]
    moving = groups["motion"]
    posts, backing = [], []
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != "dialPlate":
            continue
        matrix, key = scene.graph[node]
        meta = scene.graph.transforms.edge_data["dialPlate", node]["metadata"]
        m = scene.geometry[key].copy().apply_transform(matrix)
        assert sum(meta["solidFaces"]) == len(m.faces)
        for tri in np.split(m.triangles, np.cumsum(meta["solidFaces"])[:-1]):
            xyz = tri.reshape(-1, 3)
            center = (xyz.min(0) + xyz.max(0)) / 2
            if np.linalg.norm(center[:2] - axis) < 0.005:
                posts.append(xyz)
            else:
                backing.append(xyz)
    assert len(posts) == 1, "Expected one fixed post at the minute-wheel axis"
    (post,) = posts
    r = np.linalg.norm(post[:, :2] - axis, axis=1).max()
    hole = bore(moving.triangles, axis)
    lo, hi = moving.bounds[:, 2]
    # Minimum rotating radius minus maximum stationary radius is a
    # conservative clearance bound for every turn and every wheel level.
    print("hub bore, post radius, radial margin", *np.round([hole, r, hole - r], 6))
    assert 0.01 < hole - r < 0.03, "Blocked or loose minute-wheel journal"
    assert post[:, 2].min() < lo < hi < post[:, 2].max(), "Short post"
    # Refill the hub axis in memory, like the earlier solid centre.
    plug = trimesh.creation.cylinder(radius=0.25, height=hi - lo)
    plug.apply_translation([*axis, (lo + hi) / 2])
    assert bore(np.concatenate([moving.triangles, plug.triangles]), axis) < 1e-8

    def body(v):
        return fcl.CollisionObject(shape(v, np.arange(len(v)).reshape(-1, 3)))

    assert fcl.distance(body(post), body(np.concatenate(backing))) <= 0
    assert fcl.distance(body(moving.triangles.reshape(-1, 3)), body(post)) > 0


def exterior(groups):
    pairs = [
        ("dialSupport", "subplate"),
        ("subplate", "dial"),
        ("dial", "bezel"),
        ("bezel", "caseBand"),
        ("caseBand", "rim"),
        ("frontGlass", "bezel"),
        ("rearGlass", "rim"),
        ("frontGlass", "sweep"),
        ("rearGlass", "works"),
    ]
    objects = {
        k: fcl.CollisionObject(shape(groups[k].vertices, groups[k].faces))
        for k in {name for pair in pairs for name in pair}
    }
    for a, b in pairs:
        gap = fcl.distance(objects[a], objects[b])
        assert gap > 0, (a, b, gap)
        print(a, b, "rest gap", round(gap, 6))
    # Verify that displacing each crystal sideways hits its own surround.
    for glass, seat in (("frontGlass", "bezel"), ("rearGlass", "rim")):
        objects[glass].setTranslation(np.array([0.25, 0.0, 0.0]))
        assert fcl.distance(objects[glass], objects[seat]) <= 0, glass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", type=Path, default=MODEL)
    scene = trimesh.load_scene(parser.parse_args().model, process=False)
    groups = surfaces(scene)
    register(scene)
    exterior(groups)
    # Positive control, a known two-ended pivot. At the motion axis
    # compare both the original solid hub and the revised pierced stack.
    assert {"plate", "escapeBridge"} <= support(scene, groups, "fork", 0.14)
    assert "dialPlate" in support(
        scene, groups, "motion", 0.4
    ), "Missing motion bearing"
    bearing(scene, groups)
