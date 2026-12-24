"""Loose screw profiles vs fitted solids. Run with the verified DTK directory and optional GLB.
Use the visible head-to-tip direction, median transverse line and one scale.
Sample each member of each candidate family. Never assign by the best score.
"""

import csv
import json
import sys
from functools import cache, lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from PIL import Image
from scipy.ndimage import label

folder = Path(__file__).resolve().parent
sources = json.loads((folder / "verified-sources.json").read_text())
scene = trimesh.load_scene(sys.argv[2] if len(sys.argv) > 2 else MODEL, process=False)


@lru_cache(maxsize=1)
def masks(photo):
    path = Path(sys.argv[1]) / f"{photo}.jpg"
    assert sha256(path.read_bytes()).hexdigest() == sources[photo]["sha256"]
    gray = np.asarray(Image.open(path).convert("RGB")).mean(2)
    return {
        cutoff: label(gray < cutoff, np.ones((3, 3)))[0] for cutoff in [185, 208, 220]
    }


def observed(row, cut):
    labels = masks(row["id"].split(".")[0])[cut]
    x, y, u, v = (int(row[k]) for k in ("head_x", "head_y", "tip_x", "tip_y"))
    j = labels[y, x]
    assert j and labels[round(y + 0.8 * (v - y)), round(x + 0.8 * (u - x))] == j, row
    pts = np.argwhere(labels == j)[:, ::-1]
    # Project the four pixel corners and sample the transverse envelope
    # in one pixel strips. Keep aspect ratio and align the leading edge.
    d = np.array([u - x, v - y], float)
    d /= np.linalg.norm(d)
    a, b = (pts @ np.array([[d[0], -d[1]], [d[1], d[0]]])).T
    width = np.ptp(b) + 1
    ax = np.rint(a - a.min()).astype(int)
    lo = np.full(ax.max() + 1, np.inf)
    hi = -lo.copy()
    np.minimum.at(lo, ax, b)
    np.maximum.at(hi, ax, b)
    return len(pts), width, (np.ptp(a) + 1) / width, np.maximum(0, hi - lo + 1) / width


def fitted(name):
    g, i = name.split(".")
    parent = scene.graph.transforms.parents[g]
    s = scene.graph.transforms.edge_data[parent, g]["metadata"]["fittings"][int(i) - 1]
    xy = (scene.graph[g][0] @ np.array([s["x"], s["y"], 0, 1]))[:2]
    # Measure the axial stack in the exported fitting. Include shoulders
    # and keepers. Exclude the larger plate, post sockets and attached wheel.
    body = []
    for n in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[n] != g:
            continue
        transform, key = scene.graph[n]
        mesh = scene.geometry[key].copy().apply_transform(transform)
        start = 0
        for count in scene.graph.transforms.edge_data[g, n]["metadata"]["solidFaces"]:
            tri = mesh.triangles[start : start + count].copy()
            start += count
            tri[:, :, :2] -= xy
            radius = np.linalg.norm(tri[:, :, :2], axis=2)
            if radius.max() > s["r"] * 1.14:
                continue
            if (
                g in ("dialSupport", "settingBridge", "hourBridge")
                and radius.min() > 0.3
                and np.ptp(radius) > 0.02
            ):
                continue
            if g == "escapeBridge" and radius.min() > 0.48 and np.ptp(radius) > 0.04:
                continue
            body.append(tri)
    tri = np.concatenate(body)
    sign = (
        1
        if g
        in (
            "dialSupport",
            "settingBridge",
            "hourBridge",
            "hourLock",
            "hourSwitch",
            "lockSpring",
        )
        else -1
    )
    tri[:, :, 2] *= sign
    tri[:, :, 2] -= tri[:, :, 2].min()
    return tri


@cache
def profile(name, angle):
    tri = fitted(name)
    t = np.deg2rad(angle)
    a = tri[:, :, 2] * np.cos(t) + tri[:, :, 0] * np.sin(t)
    b = tri[:, :, 1]
    diam = np.ptp(b)
    a = (a - a.min()) / diam
    b = b / diam
    # At each axial station intersect every crossing triangle edge. This
    # retains the visible changes of section along the outside of a thread.
    ax = np.arange(0.005, a.max(), 0.01)
    widths = np.zeros_like(ax)
    p = np.roll(a, 1, axis=1)
    q = np.roll(b, 1, axis=1)
    for i, x in enumerate(ax):
        keep = (a < x) != (p < x)
        cross = b[keep] + (q[keep] - b[keep]) * (x - a[keep]) / (p[keep] - a[keep])
        if len(cross):
            widths[i] = np.ptp(cross)
    return diam, tri[:, :, 2].max(), a.max(), widths


def compare(photo, model, observed_span):
    w = np.interp(
        (np.arange(len(model)) + 0.5) / 100,
        (np.arange(len(photo)) + 0.5) * observed_span / len(photo),
        photo,
        right=0,
        left=photo[0],
    )
    overlap = np.minimum(model, w).sum() / 100
    # Integrate the complete photo including any tip outside the model.
    return overlap / (model.sum() / 100 + photo.mean() * observed_span - overlap)


profiles = {}
out = csv.writer(sys.stdout)
out.writerow(
    [
        "id",
        "cutoff",
        "pixels",
        "width_px",
        "observed_span",
        "candidate",
        "width_model",
        "length_model",
        "projected_span",
        "tilt_deg",
        "profile_iou",
        "side_iou",
    ]
)
with (folder / "loose_screws.csv").open() as f:
    for record in csv.DictReader(f):
        for level in (185, 208, 220):
            area, width, observed_span, curve = observed(record, level)
            if level == 208:
                profile_sample = {
                    "length": round(observed_span, 4),
                    "photo": curve.round(4).tolist(),
                    "fits": {},
                }
                profiles[record["id"]] = profile_sample
            prefix = [
                record["id"],
                level,
                area,
                round(width, 3),
                round(observed_span, 4),
            ]
            if not record["stations"]:
                out.writerow([*prefix, *[""] * 7])
            for station in record["stations"].split():
                scores = []
                for tilt in range(0, 61, 5):
                    diameter, length, span, shape = profile(station, tilt)
                    scores.append((compare(curve, shape, observed_span), tilt, span))
                best, view, projected = max(scores)
                if level == 208:
                    profile_sample["fits"][station] = {
                        "tilt": view,
                        "score": round(best, 4),
                        "model": profile(station, view)[3].round(4).tolist(),
                    }
                out.writerow(
                    [
                        *prefix,
                        station,
                        *np.round(
                            [diameter, length, projected, view, best, scores[0][0]], 4
                        ),
                    ]
                )

if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(json.dumps(profiles))
