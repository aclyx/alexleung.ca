"""Inspect radial envelopes and apertures on the actual exported triangles.

The fixed disc and the rotating annulus share a group. Cross-group collision
tests cannot see a conflict between them. A projected radial bound remains
valid for every relative phase, including intermediate shaft angles.
"""
import csv
import sys

import numpy as np
import trimesh
from assembly import MODEL

scene = trimesh.load_scene(MODEL, process=False)


def faces(group, fixed=False):
    result = []
    center = scene.graph[group][0][:3, 3]
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != group:
            continue
        info = scene.graph.transforms.edge_data[group, node]["metadata"]
        if bool(info.get("fixed")) != fixed:
            continue
        matrix, key = scene.graph[node]
        mesh = scene.geometry[key].copy().apply_transform(matrix)
        result.append(mesh.triangles - center)
    return np.vstack(result)


def inner(tri, xy=(0, 0)):
    # Distance to the nearest projected triangle. Include vertical faces
    # (degenerate in projection) and handle triangles covering the axis.
    a = tri[:, :, :2] - xy
    edge = np.roll(a, -1, axis=1) - a
    area = a[:, :, 0] * edge[:, :, 1] - a[:, :, 1] * edge[:, :, 0]
    if (area > 1e-12).all(axis=1).any() or (area < -1e-12).all(axis=1).any():
        return 0.0
    t = -(a * edge).sum(axis=2) / np.maximum((edge * edge).sum(axis=2), 1e-30)
    return np.linalg.norm(a + np.clip(t, 0, 1)[:, :, None] * edge, axis=2).min()


def outer(tri):
    return np.linalg.norm(tri[:, :, :2], axis=2).max()


out = csv.writer(sys.stdout)
out.writerow(["part", "feature", "x", "y", "radial_clearance", "minimum_required"])


def check(group, feature, point, gap, lower):
    out.writerow([group, feature, *point, round(gap, 8), lower])
    if gap < lower:
        raise ValueError(f"{group} {feature}: {gap}")


rim = faces("windingWheel")
support = faces("windingWheel", fixed=True)
check("windingWheel", "annulus over disc", (0, 0), inner(rim) - outer(support), 0.01)
# Different sections of the stepped staff run inside the rear offset
# passage and the dial-side sleeve. Compare each over its own Z range.
def crossing(triangles, seat):
    z = triangles[:, :, 2]
    return triangles[
        (z.max(axis=1) >= seat[:, :, 2].min())
        & (z.min(axis=1) <= seat[:, :, 2].max())
    ]


counter = faces("counter")
shaft = crossing(counter, support)
offset = scene.graph["counter"][0][:2, 3] - scene.graph["windingWheel"][0][:2, 3]
assert np.allclose(offset, [0.973, 0])
check("counter", "staff in offset pipe", offset, inner(support, offset) - outer(shaft), 0.065)
# The staff occupies one large port. Check its seat and the three
# remaining ports as well as the center hole through the fixed disc.
for xy, minimum in [((0, 0), 0.28), ((-0.973, 0), 0.56),
                    ((0, -1.16), 0.29), ((0, 1.16), 0.29)]:
    check("windingWheel", "port", xy, inner(support, xy), minimum)
for angle in [2.7, 4.75]:
    xy = tuple(np.round(1.44 * np.array([np.cos(angle), np.sin(angle)]), 5))
    check("counter", "sector", xy, inner(counter, xy), 0.31)
xy = (-0.907, -0.824)
check("counter", "post opening", xy, inner(counter, xy), 0.20)
# The index remains vertical at zero. Each opening turns with its cam.
# Keep independent nominal angles and check the same through radius.
for name, degrees, u, v in (("heart", 41.57, 1.18, 0.01), ("minuteHeart", 53.07, 0.95, 0.61)):
    c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    xy = (u * c - v * s, u * s + v * c)
    check(name, "eccentric opening", xy, inner(faces(name), xy), 0.28)

# Check the concentric drive and dial-side sleeve in the actual export.
# A jewel entirely inside the setting wheel could evade triangle contacts.
plate = faces("plate") - scene.graph["counter"][0][:3, 3]
setting = faces("settingGear")
assert np.allclose(scene.graph["counter"][0][:2, 3], scene.graph["settingGear"][0][:2, 3])
sleeve = plate[(plate[:, :, 2].min(axis=1) < -1.68)
               & (np.linalg.norm(plate[:, :, :2], axis=2).max(axis=1) < 0.55)]
check("counter", "inside setting sleeve", (0, 0),
      inner(sleeve) - outer(crossing(counter, sleeve)), 0.015)
minute = faces("minute")
# The curved blade projects above the hand socket. Split at a plane
# between the eye and the runner step, including straddling triangles
# on both sides. The global projections would conflate those heights.
post = crossing(faces("runner"), minute)
for sign in (-1, 1):
    def band(tri):
        return tri[(sign * (tri[:, :, 2] + 4.14)).max(axis=1) >= 0]

    check("runner", "minute eye" if sign < 0 else "minute blade", (0, 0),
          inner(band(minute)) - outer(band(post)), 0.025)
check("settingGear", "over sleeve", (0, 0), inner(setting) - outer(sleeve), 0.01)
# Include both end faces of the setting wheel and the recessed plate.
for name in ("dialPlate", "plate"):
    shell = faces(name) - scene.graph["counter"][0][:3, 3]
    shell = shell[(shell[:, :, 2].min(axis=1) < setting[:, :, 2].max())
                  & (np.linalg.norm(shell[:, :, :2], axis=2).max(axis=1) > 0.55)]
    check(name, "setting recess", (0, 0), inner(shell) - outer(setting), 0.02)
