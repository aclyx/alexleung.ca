"""Sample the exported balance rim from the caseback in the GLB's rest pose."""

import argparse
import csv
import itertools
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree


def determinant(a, b):
    return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]


def visible_parts(scene, points):
    """Intersect vertical rays with projected triangles, keeping the highest hit."""
    index = cKDTree(points)
    depth = np.full(len(points), -np.inf)
    labels = np.full(len(points), "", object)
    for node in scene.graph.nodes_geometry:
        name = scene.graph.transforms.parents[node]
        if name in {"caseBand", "rearGlass", "frontGlass", "resetScale", "rim"}:
            continue
        matrix, mesh = scene.graph[node]
        triangles = scene.geometry[mesh].copy().apply_transform(matrix).triangles
        xy = triangles[:, :, :2]
        centers = xy.mean(axis=1)
        radii = np.linalg.norm(xy - centers[:, None], axis=2).max(axis=1)
        pairs = index.query_ball_point(centers, radii + 1e-7)
        faces = np.repeat(np.arange(len(centers)), [len(p) for p in pairs])
        if not len(faces):
            continue
        rays = np.fromiter(itertools.chain.from_iterable(pairs), int)
        a, u, v = np.swapaxes(triangles[faces], 0, 1)
        u -= a
        v -= a
        w = points[rays] - a[:, :2]
        area = determinant(u, v)
        with np.errstate(invalid="ignore", divide="ignore"):
            h = determinant(w, v) / area
            k = determinant(u, w) / area
            z = a[:, 2] + h * u[:, 2] + k * v[:, 2]
            hit = (h >= 0) & (k >= 0) & (k + h <= 1) & (z > depth[rays])
        np.maximum.at(depth, rays[hit], z[hit])
        labels[rays[hit]] = name
    if not np.isfinite(depth).all():
        raise ValueError("A sample missed the movement")
    return labels, depth


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "asset",
        nargs="?",
        type=Path,
        default=Path("public/assets/moonwatch/movement.glb"),
    )
    scene = trimesh.load_scene(parser.parse_args().asset)
    center = scene.graph["balance"][0][:2, 3]
    gold = [
        scene.geometry[scene.graph[node][1]]
        for node in scene.graph.nodes_geometry
        if scene.graph.transforms.parents[node] == "balance"
        and scene.geometry[scene.graph[node][1]].visual.material.name == "gold"
    ]
    radius = max(np.linalg.norm(mesh.vertices[:, :2], axis=1).max() for mesh in gold)
    angles = np.radians(np.arange(360))
    # In the registered rear image zero is twelve o'clock and angles increase clockwise.
    points = center + (radius - 0.14) * np.stack(
        (-np.sin(angles), -np.cos(angles)), axis=-1
    )
    labels, depth = visible_parts(scene, points)
    writer = csv.writer(sys.stdout)
    writer.writerow(["degree", "front", "z_model_mm"])
    for i, (part, z) in enumerate(zip(labels, depth, strict=True)):
        writer.writerow([i, part, round(z, 6)])
    print(f"Radius {radius:.3f} mm, {Counter(labels)}", file=sys.stderr)


if __name__ == "__main__":
    main()
