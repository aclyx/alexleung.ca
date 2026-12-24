"""Measure the detached fork silhouette in DTK 27.

Run with the image path and optional SVG output. With an earlier GLB
as third argument, freeze its camera for a paired comparison. Pass a
fourth argument to select the GLB under test. Fit the staff and
three stone tips. The tail, lateral arms and guard are outside the fit.
The pivot and tips lie at different heights. Test both depth signs and
a planar fit so the apparent shape is not mistaken for surveyed geometry.
"""

import csv
import sys
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from PIL import Image, ImageDraw
from scipy.ndimage import binary_erosion, binary_fill_holes, label


def geometry(path):
    scene = trimesh.load_scene(path, process=False)
    origin = scene.graph["fork"][0][:3, 3]
    axis = scene.graph["escape"][0][:2, 3] - origin[:2]
    axis /= np.linalg.norm(axis)
    basis = np.array([axis, [-axis[1], axis[0]]]).T
    pieces = []
    tips = {}
    for n in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[n] != "fork":
            continue
        tag = scene.graph.transforms.edge_data["fork", n]["metadata"].get("contact")
        t, g = scene.graph[n]
        m = scene.geometry[g].copy().apply_transform(t)
        verts = m.vertices - origin
        xy = verts[:, :2] @ basis
        if tag in ("entry", "exit", "middle"):
            # Most advanced vertex in the direction of the escape wheel.
            tips[tag] = xy[np.argmax(xy[:, 0])]
        if verts[:, 2].min() < 0:
            continue
        pieces.append((xy, verts[:, 2:3], m.faces))
    xy = np.array([[0.0, 0.0], tips["entry"], tips["middle"], tips["exit"]])
    return xy, pieces


xy, pieces = geometry(Path(sys.argv[4]) if len(sys.argv) > 4 else MODEL)
camera_xy = geometry(Path(sys.argv[3]))[0] if len(sys.argv) > 3 else xy
photo = np.asarray(Image.open(sys.argv[1]).convert("L"), float)
assert photo.shape == (747, 1080)
observed = np.array([[838, 477], [774, 404], [875, 393], [933, 450]])
pts = np.c_[xy, np.ones(4)]
cam = np.linalg.lstsq(np.c_[camera_xy, np.ones(4)], observed, rcond=None)[0]
rms = np.mean(np.sum((pts @ cam - observed) ** 2, axis=1)) ** 0.5
_, scale, v = np.linalg.svd(cam[:2])
shift = v[1] * np.sqrt(scale[0] ** 2 - scale[1] ** 2)
if shift[1] < 0:
    shift = -shift
# Restrict the measurement to the loose fork, away from the gears.
y, x = np.indices(photo.shape)
crop = (x >= 723) & (x < 1050) & (y >= 370) & (y < 605)
tail = (y >= 547) & (x < 810)


def measure(mask):
    ids, num = label(mask & crop)
    assert num > 0
    return binary_fill_holes(ids == 1 + np.argmax(np.bincount(ids.ravel())[1:]))


def metrics(mask):
    yi, xi = np.nonzero(mask & tail)
    return np.array([np.mean(xi[yi >= yi.max() - 3]), yi.max()]), np.count_nonzero(
        mask & tail
    )


def score(a, b):
    return round(np.sum(a & b) / np.sum(a | b), 4)


def plot(a, b):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="720 373 335 226" role="img" aria-label="DTK 27 and exported fork outlines">'
    ]
    for mask, col in [(a, "#0056a3"), (b, "#d15b09")]:
        yi, xi = np.nonzero(mask & ~binary_erosion(mask))
        path = "".join(f"M{u} {v}h.15" for u, v in zip(xi, yi, strict=True))
        svg.append(
            f'<path stroke="{col}" stroke-width="1.6" stroke-linecap="round" fill="none" d="{path}"/>'
        )
    Path(sys.argv[2]).write_text("".join(svg) + "</svg>")


w = csv.writer(sys.stdout)
w.writerow(
    [
        "threshold",
        "depth_sign",
        "fit_rms",
        "photo_x",
        "photo_y",
        "model_x",
        "model_y",
        "tail_end_error_px",
        "photo_tip_area",
        "model_tip_area",
        "tip_iou",
        "outline_iou",
    ]
)
for sign in (0, -1, 1):
    im = Image.new("1", (1080, 747))
    draw = ImageDraw.Draw(im)
    for xy, z, faces in pieces:
        uv = (
            xy @ cam[:2]
            + cam[2]
            + sign * (z - np.median([t[1].max() for t in pieces])) * shift
        )
        for tri in np.rint(uv[faces]).astype(int):
            draw.polygon([tuple(q) for q in tri], fill=1)
    projection = measure(np.asarray(im))
    predicted, count = metrics(projection)
    for level in (175, 195, 215):
        actual = measure(photo <= level)
        pos, n = metrics(actual)
        w.writerow(
            [
                level,
                sign,
                round(rms, 3),
                *np.round(pos, 2),
                *np.round(predicted, 2),
                round(np.linalg.norm(predicted - pos), 2),
                n,
                count,
                score(actual & tail, projection & tail),
                score(actual, projection),
            ]
        )
        if level == 195 and sign == 0 and len(sys.argv) > 2:
            plot(actual, projection)
