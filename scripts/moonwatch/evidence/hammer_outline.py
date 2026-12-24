"""Measure DTK's detached 3861 hammer and compare the two straight ends.

Pass the original 1080 x 607 photo, ID 10 in verified-sources.json.
No pixels from the source are exported. Run after building movement.glb.
"""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image
from scipy.ndimage import label

source = Path(sys.argv[1])
if (
    hashlib.sha256(source.read_bytes()).hexdigest()
    != "f2bfa7b7b73af6730f20d4efa62c6826ea8b28d94e14939d3be1cb1aa478fceb"
):
    raise ValueError("Expected DTK 513240 at original resolution")

# Loose part and installed rear crop, pixel coordinates from top left.
# The six alignment points exclude both contact faces. The transfer is
# sensitive to parallax. Report the absolute offsets as well as slopes.
loose = np.array(
    [[588, 163], [634, 117], [615, 396], [549, 222], [883, 231], [896, 317]]
)
held = np.array([[274, 615], [230, 647], [294, 464], [301, 585], [89, 531], [102, 476]])
basis = np.column_stack((loose, np.ones(len(loose))))
camera = np.linalg.lstsq(basis, held, rcond=None)[0]
print(
    "Control RMS in crop pixels",
    np.mean(np.sum((basis @ camera - held) ** 2, axis=1)) ** 0.5,
    file=sys.stderr,
)
img = np.array(Image.open(source).convert("L"))
scene = trimesh.load_scene("public/assets/moonwatch/movement.glb", process=False)
vertices = []
for node in scene.graph.nodes_geometry:
    if scene.graph.transforms.parents[node] == "hammerFeet":
        transform, key = scene.graph[node]
        vertices.extend(scene.geometry[key].copy().apply_transform(transform).vertices)
xyz = np.array(vertices)
xy = xyz[np.isclose(xyz[:, 2], 3.36, atol=0.002), :2]
xy = xy * [343 / (502 * 0.027), -343 / (502 * 0.027)] + [365.5, 371]


def angle(points):
    return np.degrees(np.arctan(np.polyfit(*points.T, 1)[0]))


out = csv.writer(sys.stdout)
out.writerow(
    [
        "tip",
        "cutoff",
        "raw_deg",
        "projected_deg",
        "model_deg",
        "midpoint_offset_px",
        "width_px",
    ]
)
for name, start, end, y, left in [
    ("seconds", 644, 697, 500, False),
    ("minutes", 862, 932, 391, True),
]:
    # Recover the actual outer edge of each full-thickness arm end. Do
    # not choose vertices by distance to preselected model endpoints.
    corners = np.unique(xy[(xy[:, 0] < 200) == left], axis=0)
    assert corners.shape == (4, 2)
    axis = np.array([194 if left else 365.5, 371])
    # The shortest pair of sides runs into the body. Of the two long
    # sides, the one nearer the staff is the working face.
    center = corners.mean(axis=0)
    _, _, axes = np.linalg.svd(corners - center, full_matrices=False)
    inward = axes[1] * np.sign((axis - center) @ axes[1])
    actual = corners[(corners - center) @ inward > 0]
    assert len(actual) == 2
    for threshold in (185, 207, 225):
        groups, _ = label(img < threshold)
        mask = groups == groups[317, 800]
        xs = np.arange(start, end)
        ys = np.array([np.flatnonzero(mask[y:, x])[-1] + y for x in xs])
        pixels = np.column_stack((xs, ys))
        mapped = np.column_stack((pixels, np.ones(len(xs)))) @ camera
        diff = np.linalg.norm(actual.mean(axis=0) - mapped.mean(axis=0))
        out.writerow(
            [
                name,
                threshold,
                *np.round(
                    [
                        angle(pixels),
                        angle(mapped),
                        angle(actual),
                        diff,
                        np.linalg.norm(actual[1] - actual[0]),
                    ],
                    3,
                ),
            ]
        )
