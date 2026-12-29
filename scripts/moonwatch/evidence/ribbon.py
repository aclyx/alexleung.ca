"""Test the rendered mainspring over its full reserve, with the exported drum.

Measure the smooth lands here. The two lugs are tested separately in anchors.py.
"""

import csv
import json
import subprocess
import sys

import numpy as np
import trimesh
from assembly import MODEL


def ribbons(levels, release=0, *, trial_span=None):
    # Use the same Float32 vertices as the renderer. Send the topology once.
    data = subprocess.check_output(
        [
            "node",
            "--input-type=module",
            "-e",
            """
        import {readFileSync} from 'node:fs';
        import {mainspringRibbon,mainspringIndices,springSpec} from './src/features/moonwatch/mechanism.ts';
        const faces = Uint32Array.from(mainspringIndices());
        process.stdout.write(Buffer.from(new Uint32Array([faces.length,4*(springSpec.segments+1)]).buffer));
        process.stdout.write(Buffer.from(faces.buffer));
        const {levels, release, trial} = JSON.parse(readFileSync(0));
        // Negative control for coil_ridges.py in this child process only.
        if (trial !== null) springSpec.free = trial;
        for(const q of levels) {
          process.stdout.write(Buffer.from(mainspringRibbon(q,undefined,release).buffer));
        }
        """,
        ],
        input=json.dumps(
            {"levels": levels, "release": release, "trial": trial_span}
        ).encode(),
    )
    n = int(np.frombuffer(data, dtype=np.uint32, count=1)[0])
    faces = np.frombuffer(data, dtype=np.uint32, count=n, offset=8).reshape(-1, 3)
    points = np.frombuffer(data, dtype=np.float32, offset=4 * (n + 2))
    stations = int(np.frombuffer(data, dtype=np.uint32, count=1, offset=4)[0])
    return points.reshape(len(levels), -1, 3), faces, stations


def section(mesh, z):
    lines = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])[:, :, :2]
    p = lines[:, 0]
    v = lines[:, 1] - p
    t = np.clip(-(p * v).sum(1) / np.maximum((v * v).sum(1), 1e-20), 0, 1)
    return np.linalg.norm(p + v * t[:, None], axis=1).min(), np.linalg.norm(
        lines, axis=2
    ).max()


def between(src, dst, shift):
    # Intersect a ray through each corner with the edge one turn away.
    # Repeat on the opposite boundary so every edge break gets tested.
    def angles(p):
        return np.unwrap(np.arctan2(p[:, 1], p[:, 0]))

    def cross(a, b):
        return a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]

    a = angles(src) + shift * 2 * np.pi
    b = angles(dst)
    assert np.diff(a).min() > 0 and np.diff(b).min() > 0
    j = np.searchsorted(b, a)
    use = (j > 0) & (j < len(b))
    i = j[use]
    prev = dst[i - 1]
    side = dst[i] - prev
    ray = src[use]
    ratio = cross(prev, side) / cross(ray, side)
    return (shift * (ratio - 1) * np.linalg.norm(ray, axis=1)).min()


def audit():
    scene = trimesh.load_scene(MODEL, process=False)

    def group(name):
        return trimesh.util.concatenate(
            [
                scene.geometry[scene.graph[node][1]]
                for node in scene.graph.nodes_geometry
                if scene.graph.transforms.parents[node] == name
                and scene.graph.transforms.edge_data[name, node]["metadata"].get(
                    "contact"
                )
                not in ("windingHook", "wallCatch")
            ]
        )

    barrel = group("barrel")
    arbor = group("arbor")
    lid = group("lid")
    cover = lid.vertices[:, 2].min()
    # The barrel axis is pierced for the winding arbor. Sample the
    # inner rim of the floor, away from the outer wall and catch.
    base = barrel.vertices[np.linalg.norm(barrel.vertices[:, :2], axis=1) < 0.75]
    floor = base[:, 2].max()
    # Test the exported axial stack, independently of springSpec. Every
    # section must have a full bore. A second partition blocks a turn.
    strip = group("coil")
    low, high = strip.bounds[:, 2]
    assert 1.26 < high - low < 1.28
    assert 0.025 < low - floor < 0.040 and 0.015 < cover - high < 0.020
    sections = np.r_[np.linspace(low, high, 25), 0.004, 0.035]
    wall = min(section(barrel, z)[0] for z in sections)
    hub = max(section(arbor, z)[1] for z in sections)
    # A thin partition could hide between sample planes. Every projected
    # triangle must be separable from the spring envelope by a line. Try
    # vertex radii and edge normals, including edge-on triangles.
    triangles = barrel.triangles
    z = triangles[:, :, 2]
    xy = triangles[(z.max(1) >= low) & (z.min(1) <= high), :, :2]
    edges = np.roll(xy, 1, axis=1) - xy
    axes = np.concatenate([xy, edges[:, :, ::-1] * [-1, 1]], axis=1)
    axes /= np.maximum(np.linalg.norm(axes, axis=2, keepdims=True), 1e-12)
    proj = xy @ axes.transpose(0, 2, 1)
    bound = np.maximum(proj.min(1), -proj.max(1)).max(1)
    assert np.all(bound > 5.055), ("blocked barrel chamber", bound.min())
    assert 5.05 < wall < 5.07 and 0.67 < hub < 0.69
    levels = np.linspace(0, 1, 201).tolist()
    samples, faces, stations = ribbons(levels)
    exported = group("coil")
    # Geometry batching can change vertex order. Compare in triangle order.
    assert np.allclose(exported.triangles, samples[144][faces], atol=1e-6, rtol=0)
    rows = csv.writer(sys.stdout)
    rows.writerow(["fraction", "wall", "arbor", "floor", "lid", "turn_radial"])
    for q, xyz in zip(levels, samples):
        inside = xyz[:stations:4, :2].astype(float)
        outside = xyz[1:stations:4, :2].astype(float)
        minimum = min(between(outside, inside, 1), between(inside, outside, -1))
        # Closest point on every inner polygon edge, not just the vertices.
        p = inside[:-1]
        d = inside[1:] - p
        s = np.clip(-(p * d).sum(1) / (d * d).sum(1), 0, 1)
        inner = np.linalg.norm(p + s[:, None] * d, axis=1).min()
        outer = np.linalg.norm(outside, axis=1).max()
        gaps = [
            wall - outer,
            inner - hub,
            xyz[:, 2].min() - floor,
            cover - xyz[:, 2].max(),
            minimum,
        ]
        assert min(gaps) > 0, (q, gaps)
        rows.writerow([round(q, 3), *np.round(gaps, 7)])


if __name__ == "__main__":
    audit()
