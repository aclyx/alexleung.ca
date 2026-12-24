"""Check the lower cam against the loose and installed 3861 plates.
Run from the checkout containing the generated movement.
"""

import sys
from pathlib import Path

import fcl
import numpy as np
import trimesh

sys.path.append(str(Path("scripts/moonwatch/evidence").resolve()))
from assembly import MODEL, shape

loose = np.array(
    [[600, 283], [589, 394], [589, 337], [661, 313], [636, 320], [626, 377], [644, 390]]
)
bench = np.array(
    [[532, 172], [508, 291], [515, 225], [597, 209], [567, 215], [549, 274], [566, 295]]
)


def points(a):
    return a[:, 0] + 1j * a[:, 1]


a, b = points(loose), points(bench)
predicted = b[0] + (a - a[0]) * (b[1] - b[0]) / (a[1] - a[0])
for name, x, y in zip(
    ["pivot", "outer corner", "inward step", "inner notch", "lower tooth"],
    predicted[2:],
    b[2:],
):
    print(
        name,
        "predicted",
        round(x.real, 2),
        round(x.imag, 2),
        "observed",
        y,
        "miss",
        round(abs(x - y), 2),
    )
scene = trimesh.load_scene(MODEL, process=False)
parts = []
for node in scene.graph.nodes_geometry:
    if scene.graph.transforms.parents[node] != "cam":
        continue
    mat, k = scene.graph[node]
    mesh = scene.geometry[k].copy()
    mesh.merge_vertices(digits_vertex=5, merge_norm=True, merge_tex=True)
    parts.extend(
        m for m in mesh.split(only_watertight=False, repair=False) if len(m.faces) > 30
    )


def piece(zmin, zmax):
    return next(m for m in parts if np.allclose(m.bounds[:, 2], [zmin, zmax]))


lower = piece(2.35, 2.81)


def gap(a, b):
    return fcl.distance(
        *[fcl.CollisionObject(shape(m.vertices, m.faces)) for m in [a, b]]
    )


print("Lower cam", len(lower.faces), lower.is_watertight, lower.euler_number)
assert lower.is_watertight and lower.euler_number == -4
for ztop in (2.82, 2.81):
    shaft = piece(2.36, ztop)
    assert shaft.is_watertight and shaft.euler_number == 2
    g = gap(shaft, lower)
    print("Shaft", shaft.bounds.mean(0), "wall", round(g, 7))
    assert 0.001 < g < 0.015
cap = piece(2.81, 2.82)
pad = piece(2.823, 2.876)
clearance = gap(cap, pad)
print("Cap to brake flank", round(clearance, 7))
assert clearance > 0.001
# Any extra decoration above the cap would enter the brake flank.
for item in parts:
    z = item.bounds[0, 2]
    if (
        z > 2.8199
        and z < 2.86
        and np.linalg.norm(item.bounds.mean(0)[:2] - [0.244, 1.464]) < 0.01
    ):
        assert gap(item, pad) > 0.001
assert gap(cap, lower) < 1e-6
assert gap(piece(2.36, 2.82), piece(2.82, 3.06)) < 1e-6
