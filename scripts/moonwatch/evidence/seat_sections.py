"""Inspect the five exposed 3861 service seats in the exported rest geometry.

Run from the project root. Widths and gaps are model units. The comparisons
are construction checks. The photographs do not measure thread tolerances.
"""

import csv
import sys
from collections import defaultdict

import numpy as np
import trimesh

model = trimesh.load_scene("public/assets/moonwatch/movement.glb", process=False)

# Use each head's recorded local centre. A disconnected or offset pilot,
# a filled annulus or a seat travelling with its screw must fail independently.
specs = [
    ("camPivot", 0, 0.43, 2.296, 0.71),
    ("brakePivot", 0, 0.358, 2.834, 0.61),
    ("startPivot", 0, 0.329, 1.811, 0.573),
    ("startPivot", 1, 0.294, 1.805, 0.573),
    ("buttonScrews", 0, 0.256, 2.088, 0.637),
]
pieces = defaultdict(list)
for node in model.graph.nodes_geometry:
    parent = model.graph.transforms.parents[node]
    if parent not in {"bridge", *(k for k, *_ in specs)}:
        continue
    m, key = model.graph[node]
    meta = model.graph.transforms.edge_data[parent, node]["metadata"]
    seat = meta.get("seat", parent)
    pieces[seat].append(model.geometry[key].triangles @ m[:3, :3].T + m[:3, 3])
pieces = {k: np.concatenate(v) for k, v in pieces.items()}


def local(k, c):
    t = pieces[k] - np.r_[c, 0]
    return t[np.all((t.min(1)[:, :2] < 1) & (t.max(1)[:, :2] > -1), axis=1)]


# Clip a shell with a horizontal plane and intersect 360 radial rays with
# the actual contour segments. Avoid sampling at vertices and cap planes.
angles = (np.arange(360) + 0.17) * np.pi / 180
d = np.column_stack([np.cos(angles), np.sin(angles)])


def cross(u, v):
    return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]


def section(t, z):
    h = t[:, :, 2] > z
    t = t[h.any(1) & ~h.all(1)]
    b = np.roll(t, -1, axis=1)
    hit = (t[:, :, 2] > z) != (b[:, :, 2] > z)
    a = t[hit]
    b = b[hit]
    p = a + (b - a) * ((z - a[:, 2]) / (b[:, 2] - a[:, 2]))[:, None]
    x, y = p[:, :2].reshape(-1, 2, 2).transpose(1, 0, 2)
    e = y - x
    den = cross(d[:, None], e)
    den[abs(den) < 1e-12] = np.nan
    r = cross(x, e) / den
    u = cross(x, d[:, None]) / den
    valid = (u >= 0) & (u <= 1) & (r > 0)
    assert valid.any(1).all(), z
    return np.where(valid, r, np.inf).min(1), np.where(valid, r, 0).max(1)


def clear_axis(t):
    # The closest point on a projected triangle is on an edge unless
    # the axis pierces its interior. Test both cases explicitly.
    xy = t[:, :, :2]
    e = np.roll(xy, -1, axis=1) - xy
    signs = cross(xy, e)
    assert not (((signs > 1e-9).all(1)) | ((signs < -1e-9).all(1))).any()
    alpha = np.clip(-(xy * e).sum(2) / np.maximum(1e-18, (e * e).sum(2)), 0, 1)
    return np.linalg.norm(xy + alpha[:, :, None] * e, axis=2).min()


writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(
    ["axis", "x", "y", "through_radius", "section", "z", "inner_min", "inner_max", "shaft_max", "min_radial_gap", "rays"]
)
for k, i, r, floor, outer in specs:
    data = model.graph.transforms.edge_data[model.graph.transforms.parents[k], k][
        "metadata"
    ]
    fit = data["fittings"][i]
    c = model.graph[k][0][:2, 3] + [fit["x"], fit["y"]]
    fixed = local("bridge", c)
    moving = local(k, c)
    bore = clear_axis(fixed)
    assert r - 0.0005 < bore < r + 0.0005, (k, bore)
    for label, z in [
        ("deck", 1.151),
        ("neck", floor - 0.025 if k == "startPivot" else floor - 0.055),
    ] + ([("mouth", 2.172)] if k == "buttonScrews" else []):
        inner, external = section(fixed, z)
        _, shaft = section(moving, z)
        nominal = 0.322 if label == "mouth" else r
        if label != "deck":
            assert abs(inner.mean() - nominal) < 0.001, (k, z, inner.mean())
        if label == "neck":
            assert external.min() >= outer - 0.002, (k, z, external.min())
        gap = inner - shaft
        assert gap.min() > 0.016 and gap.max() < 0.033, (k, z, gap.min(), gap.max())
        writer.writerow(
            [
                f"{k}.{i + 1}",
                *np.round([*c, bore], 6),
                label,
                round(z, 6),
                *np.round([inner.min(), inner.max(), shaft.max(), gap.min()], 6),
                len(d),
            ]
        )
