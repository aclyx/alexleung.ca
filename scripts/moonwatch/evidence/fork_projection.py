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

STONES = ("entry", "middle", "exit")
FEATURES = (*STONES, "forkTail", "guard", "hornLeft", "hornRight")
OBSERVED = np.array([[838, 477], [774, 404], [875, 393], [933, 450]])
FULL = (747, 1080)
OFFLINE = (553, 800)


def regions(shape):
    # Map the archived controls and crops to native pixel centres. Do
    # not resample the 800 px PDF image to invent a higher resolution.
    if shape not in (FULL, OFFLINE):
        raise ValueError(f"Unexpected DTK 27 image size {shape}")
    scale = np.array(shape[::-1]) / FULL[::-1]
    y, x = np.ogrid[: shape[0], : shape[1]]
    x = (x + 0.5) / scale[0] - 0.5
    y = (y + 0.5) / scale[1] - 0.5
    crop = (x >= 723) & (x < 1050) & (y >= 370) & (y < 605)
    tail = (y >= 547) & (x < 810)
    return (OBSERVED + 0.5) * scale - 0.5, crop, tail


def fork_meshes(scene):
    # The working fork lies below local zero. Keep the complete loose
    # part, including its staff batched with the offset guard support.
    origin = scene.graph["fork"][0][:3, 3]
    pieces = []
    for n in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[n] != "fork":
            continue
        tag = scene.graph.transforms.edge_data["fork", n]["metadata"].get("contact")
        t, g = scene.graph[n]
        m = scene.geometry[g].copy().apply_transform(t)
        pieces.append((tag, m.vertices - origin, m.faces))
    for tag in FEATURES:
        if sum(name == tag for name, *_ in pieces) != 1:
            raise ValueError(f"Expected one {tag} on fork")
    return pieces


def geometry(scene):
    origin = scene.graph["fork"][0][:3, 3]
    axis = scene.graph["escape"][0][:2, 3] - origin[:2]
    axis /= np.linalg.norm(axis)
    basis = np.array([axis, [-axis[1], axis[0]]]).T
    pieces = []
    tips = {}
    for tag, verts, faces in fork_meshes(scene):
        xy = verts[:, :2] @ basis
        if tag in STONES:
            # Most advanced vertex in the direction of the escape wheel.
            tips[tag] = xy[np.argmax(xy[:, 0])]
        pieces.append((tag, xy, verts[:, 2:3], faces))
    return np.array([[0.0, 0.0], *(tips[tag] for tag in STONES)]), pieces


def camera(xy, observed=OBSERVED):
    pts = np.c_[xy, np.ones(4)]
    cam = np.linalg.lstsq(pts, observed, rcond=None)[0]
    _, scale, v = np.linalg.svd(cam[:2])
    shift = v[1] * np.sqrt(scale[0] ** 2 - scale[1] ** 2)
    return cam, -shift if shift[1] < 0 else shift


def measure(mask):
    ids, num = label(mask & regions(mask.shape)[1])
    if not num:
        raise ValueError("Empty fork crop")
    return ids == 1 + np.argmax(np.bincount(ids.ravel())[1:])


def project(pieces, cam, shift, sign, shape=FULL):
    # Anchor depth at the working tips so regrouping untagged solids
    # into different material batches cannot change the camera.
    heights = [z.max() for tag, _, z, _ in pieces if tag in STONES]
    if len(heights) != 3:
        raise ValueError("Missing fork stone geometry")
    datum = np.median(heights)
    masks = {}
    union = np.zeros(shape, bool)
    for tag, xy, z, faces in pieces:
        im = Image.new("1", shape[::-1])
        draw = ImageDraw.Draw(im)
        uv = xy @ cam[:2] + cam[2] + sign * (z - datum) * shift
        for tri in np.rint(uv[faces]).astype(int):
            draw.polygon([tuple(q) for q in tri], fill=1)
        mask = np.asarray(im)
        union |= mask
        if tag in FEATURES:
            masks[tag] = mask
    # Measure coverage before hole filling. A detached or clipped feature
    # must not pass merely because it contributed pixels somewhere else.
    connected = measure(union)
    coverage = {}
    for tag in FEATURES:
        count = np.count_nonzero(connected & masks[tag]) if tag in masks else 0
        if count < 2:
            raise ValueError(f"Missing {tag} in fork projection at depth sign {sign}")
        coverage[tag] = int(count)
    return binary_fill_holes(connected), coverage


def metrics(mask):
    yi, xi = np.nonzero(mask & regions(mask.shape)[2])
    if not len(yi):
        raise ValueError("Empty fork tail region")
    return np.array([np.mean(xi[yi >= yi.max() - 3]), yi.max()]), len(yi)


def score(a, b):
    return round(np.sum(a & b) / np.sum(a | b), 4)


def plot(a, b, path):
    box = "720 373 335 226" if a.shape == FULL else "533 276 248 168"
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" role="img" '
        'aria-label="DTK 27 and exported fork outlines">'
    ]
    for mask, col in [(a, "#0056a3"), (b, "#d15b09")]:
        yi, xi = np.nonzero(mask & ~binary_erosion(mask))
        outline = "".join(f"M{u} {v}h.15" for u, v in zip(xi, yi, strict=True))
        svg.append(
            f'<path stroke="{col}" stroke-width="1.6" stroke-linecap="round" fill="none" d="{outline}"/>'
        )
    path.write_text("".join(svg) + "</svg>")


def main():
    model = Path(sys.argv[4]) if len(sys.argv) > 4 else MODEL
    xy, pieces = geometry(trimesh.load_scene(model, process=False))
    controls = xy
    if len(sys.argv) > 3:
        controls, _ = geometry(trimesh.load_scene(Path(sys.argv[3]), process=False))
    photo = np.asarray(Image.open(sys.argv[1]).convert("L"), float)
    observed, _, tail = regions(photo.shape)
    cam, shift = camera(controls, observed)
    error = np.c_[xy, np.ones(4)] @ cam - observed
    rms = np.sqrt(np.mean(np.sum(error**2, axis=1)))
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
        projection, coverage = project(pieces, cam, shift, sign, photo.shape)
        print("projected pixels", sign, coverage, file=sys.stderr)
        predicted, count = metrics(projection)
        for level in (175, 195, 215):
            actual = binary_fill_holes(measure(photo <= level))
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
                plot(actual, projection, Path(sys.argv[2]))


if __name__ == "__main__":
    main()
