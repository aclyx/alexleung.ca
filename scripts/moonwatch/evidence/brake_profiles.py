"""Compare the exported upper and lower brake plates with their source.

Run with the DTK survey folder. This measures agreement with the photo
used to trace the profiles, not an independent view. Project only the
plate being measured. The stud is a registration point on the upper
plate and a hole on the lower one. Retain the holes in the area score.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from PIL import Image
from scipy.ndimage import (
    binary_erosion,
    binary_fill_holes,
    distance_transform_edt,
    label,
    map_coordinates,
)

source = Path(sys.argv[1]) / "13.jpg"
manifest = json.loads(Path(__file__).with_name("verified-sources.json").read_text())
assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest["13"]["sha256"]
image = np.asarray(Image.open(source).convert("RGB"), float).mean(2)
scene = trimesh.load_scene(MODEL, process=False)
plates = {}
pivot = complex(*scene.graph["brake"][0][:2, 3])
for n in scene.graph.nodes_geometry:
    if scene.graph.transforms.parents[n] != "brake":
        continue
    mat, key = scene.graph[n]
    tag = scene.graph.transforms.edge_data["brake", n]["metadata"]["contact"]
    m = scene.geometry[key].copy().apply_transform(mat)
    if tag == "brakeStud":
        stud = complex(*m.bounds.mean(0)[:2])
    else:
        plates[tag] = m
assert abs(abs(stud - pivot) - 2.98) < 0.0001


def cover(mesh, opening, pin):
    xy = mesh.triangles
    points = xy[:, :, 0] + 1j * xy[:, :, 1]
    triangles = opening + np.conj((points - pivot) / (stud - pivot)) * (pin - opening)
    # Count integer pixel centres covered by any projected triangle.
    mask = np.zeros(image.shape, dtype=bool)
    for t in triangles:
        a, b, c = t
        det = ((b - a).conjugate() * (c - a)).imag
        if abs(det) < 1e-8:
            continue
        x0, y0 = int(np.ceil(t.real.min())), int(np.ceil(t.imag.min()))
        x1, y1 = int(t.real.max()) + 1, int(t.imag.max()) + 1
        if x1 <= x0 or y1 <= y0:
            continue
        q = np.arange(x0, x1) + 1j * np.arange(y0, y1)[:, None] - a
        u = (q.conjugate() * (c - a)).imag / det
        v = ((b - a).conjugate() * q).imag / det
        mask[y0:y1, x0:x1] |= (u >= -1e-8) & (v >= -1e-8) & (u + v <= 1 + 1e-8)
    return mask


def border(mask):
    filled = binary_fill_holes(mask)
    return filled & ~binary_erosion(filled)


def diameter(mask, origin):
    holes, _ = label(binary_fill_holes(mask) & ~mask)
    k = holes[round(origin.imag), round(origin.real)]
    assert k
    return 2 * np.sqrt(np.count_nonzero(holes == k) / np.pi)


def stud_edges(center):
    # The apparent diameter depends on which brightness level defines
    # the edge. Also measure opposite steepest gradients independently.
    angle = np.arange(180) * np.pi / 90
    radius = np.arange(5, 13, 0.05)
    sample = center + np.exp(1j * angle[:, None]) * radius
    gray = np.array(Image.open(source).convert("L"), float)
    intensity = map_coordinates(gray, [sample.imag, sample.real], order=3)
    edge = radius[np.argmin(np.diff(intensity, axis=-1), axis=1)]
    return np.percentile(edge[:90] + edge[90:], [5, 50, 95])


out = csv.writer(sys.stdout)
out.writerow(
    [
        "part",
        "threshold",
        "overlap",
        "outer_overlap",
        "median_px",
        "p95_px",
        "photo_bore_px",
        "model_bore_px",
        "photo_stud_hole_px",
        "model_stud_hole_px",
        "gradient_stud_p05",
        "gradient_stud_p50",
        "gradient_stud_p95",
    ]
)
for tag, a, b in [
    ("brakeLever", 385 + 390j, 492 + 413j),
    ("brakeYoke", 311 + 507.2j, 422.5 + 534.5j),
]:
    model = cover(plates[tag], a, b)
    for threshold in (185, 205, 220):
        indices, _ = label(image < threshold)
        actual = indices == indices[int(a.imag), int(a.real + 30)]
        assert 11000 < actual.sum() < 20000
        c, d = border(actual), border(model)
        dist = np.r_[distance_transform_edt(~c)[d], distance_transform_edt(~d)[c]]
        aa, bb = binary_fill_holes(actual), binary_fill_holes(model)
        values = [
            (actual & model).sum() / (actual | model).sum(),
            (aa & bb).sum() / (aa | bb).sum(),
            np.median(dist),
            np.percentile(dist, 95),
            diameter(actual, a),
            diameter(model, a),
        ]
        if tag == "brakeYoke":
            values += [diameter(actual, b), diameter(model, b), *stud_edges(b)]
        out.writerow(
            [
                tag,
                threshold,
                *np.round(values, 4),
                *([""] * 5 if tag == "brakeLever" else []),
            ]
        )
