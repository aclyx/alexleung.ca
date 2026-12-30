"""Check whole-solid containment separately from the assembly surface sweep.

Usage: python scripts/moonwatch/evidence/solids.py > solids.csv
Triangles from a single extrusion stay together after GLB material batching.
Parity tests assume a closed mesh. Mixed results require visual inspection.
"""

import csv
import json
import subprocess
import sys
from collections import Counter

import numpy as np
import trimesh
from assembly import MODEL, POSES
from catch_leg import catch_shapes
from ribbon import ribbons
from yoke_leaf import REAR_LEAVES, leaf_shapes


def inside(triangles, point, direction):
    # Cast an oblique ray to avoid edges on axial and planar primitives.
    a, b, c = triangles.transpose(1, 0, 2)
    e, f = b - a, c - a
    h = np.cross(direction, f)
    det = (e * h).sum(1)
    det[abs(det) < 1e-12] = np.nan
    s = point - a
    u = (s * h).sum(1) / det
    q = np.cross(s, e)
    v = (q * direction).sum(1) / det
    t = (f * q).sum(1) / det
    hits = t[(u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-7)]
    return len(np.unique(hits.round(7))) % 2


def screen():
    scene = trimesh.load_scene(MODEL, process=False)
    data = json.loads(subprocess.check_output(["node", POSES, "--mounts"]))
    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "assembly",
            "mesh",
            "piece",
            "mount",
            "fixed",
            "triangles",
            "xmin",
            "ymin",
            "zmin",
            "xmax",
            "ymax",
            "zmax",
        ]
    )
    names, pieces = [], []
    rear_spans = {}
    for node in scene.graph.nodes_geometry:
        parent = scene.graph.transforms.parents[node]
        transform, key = scene.graph[node]
        mesh = scene.geometry[key].copy().apply_transform(transform)
        extra = scene.graph.transforms.edge_data[parent, node]["metadata"]
        if parent == "tripSpring":
            leaf = mesh
        if parent == "minuteLeaf":
            blade = mesh
        if parent == "settingBridge" and not extra.get("fixed"):
            finger = mesh
        if parent == "yokeSpring" and not extra.get("fixed"):
            wire = mesh
        if parent == "lockSpring" and not extra.get("fixed") and mesh.visual.material.name == "steel":
            hour_leaf, hour_key = mesh, key
        if parent in REAR_LEAVES and not extra.get("fixed"):
            rear_spans[key] = (parent, mesh)
        spans = extra["solidFaces"]
        assert sum(spans) == len(mesh.faces)
        center = scene.graph[parent][0][:3, 3]
        start = 0
        for count in spans:
            assert count > 0
            points = mesh.vertices[mesh.faces[start : start + count]] - center
            pieces.append((parent, key, start, center, extra, points))
            names.append(parent)
            start += count
    # housing.mjs separates the single manifold middle by finish. An
    # individual brushed or polished patch is an open sheet. Restore
    # that shell for parity, retaining all three material records in CSV.
    bands = [
        i
        for i, (parent, _, _, _, _, pts) in enumerate(pieces)
        if parent == "caseBand" and np.ptp(pts[:, :, 2]) > 5.8
    ]
    assert len(bands) == 3
    names = np.array(names)
    detections = Counter()
    rays = np.array([[1, 0.3953, 0.1087], [0.1243, 1, -0.3725], [0.7413, -0.5937, 1]])
    states = [
        "ready",
        "start10",
        "start20",
        "stop58",
        "zero35",
        "zero47",
        "pull16",
        "pull32",
        "wind25",
        "set23",
        "run155",
    ]
    # With real eyes in the ribbon, the stored 36-hour mesh would give
    # spurious containment of the hook at other winding angles.
    frames = [data["frames"].get(k) or data["controls"][k] for k in states]
    rear_bends = {
        k: leaf_shapes(m, scene.graph[n][0][:3, 3], frames, driver=n)
        for k, (n, m) in rear_spans.items()
    }
    bends = leaf_shapes(leaf, scene.graph["tripSpring"][0][:3, 3], frames)
    fingers = leaf_shapes(finger, scene.graph["settingBridge"][0][:3, 3], frames, driver="settingLever")
    returns = leaf_shapes(wire, scene.graph["yokeSpring"][0][:3, 3], frames, driver="yokeSpring")
    minute_shapes = leaf_shapes(blade, scene.graph["minuteLeaf"][0][:3, 3], frames, driver="minuteJumper")
    hour_bends = leaf_shapes(hour_leaf, scene.graph["lockSpring"][0][:3, 3], frames, driver="lockSpring")
    strips, faces, _ = ribbons([p["compaction"] for p in frames])
    # Close the isolated moving leg for the parity test only. In the
    # surface sweeps its open root meets the fixed arc of boltGuide.
    legs, leg_faces = catch_shapes((p["rotation"]["boltSpring"] for p in frames), closed=True)
    candidates = 0
    for state, frame, strip in zip(states, frames, strips, strict=True):
        triangles, lo, hi = [], [], []
        for parent, key, start, center, meta, pts in pieces:
            axial = parent in frame["axial"]
            angle = (
                0
                if meta.get("fixed")
                else frame["axial" if axial else "rotation"].get(parent, 0)
            )
            if parent == "boltSpring":
                assert len(meta["solidFaces"]) == 1
                pts = legs[angle][leg_faces]
            if key in rear_bends:
                span = rear_spans[key][1]
                pts = rear_bends[key][angle][span.faces[start : start + len(pts)]]
            if parent == "minuteLeaf":
                pts = minute_shapes[frame["rotation"]["minuteJumper"]][blade.faces]
            if parent == "tripSpring":
                assert start == 0 and len(pts) == len(leaf.faces)
                pts = bends[frame["rotation"]["resetTrip"]][leaf.faces]
            if parent == "lockSpring" and key == hour_key:
                pts = hour_bends[angle][hour_leaf.faces[start : start + len(pts)]]
            if parent == "yokeSpring" and not meta.get("fixed"):
                pts = returns[angle][wire.faces[start : start + len(pts)]]
            if parent == "settingBridge" and not meta.get("fixed"):
                pts = fingers[frame["rotation"]["settingLever"]][finger.faces[start : start + len(pts)]]
            if parent == "coil":
                assert len(pts) == len(faces)
                pts = strip[faces]
            if meta.get("contact") == "windingHook":
                angle += frame["hookIndex"]
            if meta.get("contact") == "runnerStaff":
                angle = frame["rotation"]["heart"]
            rot = trimesh.transformations.rotation_matrix(
                angle, [1, 0, 0] if axial else [0, 0, 1]
            )[:3, :3]
            xy = (
                frame["coupling"]
                if parent == "coupling"
                else frame["translation"].get(parent, center[:2])
            )
            if (
                parent == "spring"
                and "hair" in frame
                and len(pts) == len(data["faces"]) // 3
            ):
                pts = np.array(data["springs"][frame["hair"]]).reshape(-1, 3)[
                    np.array(data["faces"]).reshape(-1, 3)
                ]
            t = pts @ rot.T + [*xy, center[2]]
            triangles.append(t)
            lo.append(t.min((0, 1)))
            hi.append(t.max((0, 1)))
            if state == "ready":
                out.writerow(
                    [
                        parent,
                        key,
                        start,
                        meta.get("seat", parent),
                        int(meta.get("fixed", False)),
                        len(t),
                        *np.round(np.r_[lo[-1], hi[-1]], 6),
                    ]
                )
        lo, hi = np.array(lo), np.array(hi)
        triangles[bands[0]] = np.concatenate([triangles[i] for i in bands])
        lo[bands[0]] = lo[bands].min(0)
        hi[bands[0]] = hi[bands].max(0)
        for i, outer in enumerate(triangles):
            if i in bands[1:]:
                continue
            if names[i] == "resetScale":
                continue
            mask = (
                (names != names[i])
                & (names != "resetScale")
                & (lo >= lo[i] - 1e-7).all(1)
                & (hi <= hi[i] + 1e-7).all(1)
            )
            mask[bands[1:]] = False
            for j in np.flatnonzero(mask):
                candidates += 1
                samples = triangles[j][[0, len(triangles[j]) // 2, -1], 0]
                if all(inside(outer, p, d) for p, d in zip(samples, rays)):
                    detections[names[j], names[i], j, i] += 1
        print(
            state,
            len(pieces),
            "construction solids",
            len(detections),
            "possible contained pieces so far",
            file=sys.stderr,
            flush=True,
        )
    print(len(states), "states", candidates, "bounding box candidates", file=sys.stderr)
    for (a, b, j, i), count in detections.items():
        print(a, j, "inside", b, i, "in", count, "states", file=sys.stderr)
    if detections:
        raise ValueError("Review possible whole-solid containment")


if __name__ == "__main__":
    screen()
