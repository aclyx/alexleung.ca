"""Locate the brake and runner spring in two 3861 services.

Coordinates in pixels, top left origin. The mounting references are the
runner, counter, fourth, cam and transfer axes. The post and spring screw
are excluded from the fit. Loose and oblique frames are reported too.
Only the uncovered spring screw is scored. A two-point similarity is
sensitive to tilt. Compare the independent registration on the bridge.
"""

import csv
import sys

import numpy as np
import trimesh
from assembly import MODEL
from bridge_service import camera, measured, project

# Index 4 is the brake screw or post, 5 the spring fixing, 6 the brake stud.
# The upper mechanism hides the spring in several views.
p = {
    "uncased": [
        (434, 411),
        (625, 411),
        (243, 414),
        (447, 171),
        (436, 272),
        (553, 364),
        (518, 293),
        (334, 299),
        (530, 460),
    ],
    11: [
        (544, 385),
        (711, 260),
        (369, 522),
        (382, 172),
        (443, 268),
        (602, 274),
        (531, 236),
        (366, 356),
        (666, 367),
    ],
    12: [
        (542, 379),
        (724, 273),
        (354, 491),
        (410, 152),
        (457, 251),
        (615, 277),
        (549, 232),
        (370, 329),
        (665, 374),
    ],
    14: [
        (543, 368),
        (724, 254),
        (354, 490),
        (403, 162),
        (453, 254),
        (614, 265),
        None,
        (370, 325),
        (669, 359),
    ],
    23: [
        (528, 383),
        None,
        (361, 515),
        (351, 177),
        (417, 265),
        (580, 253),
        None,
        None,
        (647, 357),
    ],
    28: [
        (543, 387),
        None,
        (372, 522),
        (380, 178),
        (439, 265),
        (600, 257),
        None,
        None,
        (663, 365),
    ],
    29: [
        (544, 296),
        None,
        (397, 396),
        (419, 128),
        (463, 195),
        (592, 201),
        None,
        None,
        (642, 283),
    ],
    119: [
        (201, 434),
        None,
        None,
        (214, 129),
        (200, 250),
        (348, 359),
        (294, 291),
        (69, 285),
        (323, 486),
    ],
    340: [
        (219, 450),
        None,
        None,
        (62, 154),
        (124, 275),
        (315, 310),
        None,
        None,
        (363, 451),
    ],
    380: [
        (550, 374),
        None,
        (293, 395),
        None,
        (514, 173),
        (690, 272),
        None,
        (388, 228),
        (695, 423),
    ],
}
p.update(
    {
        122: [
            (402, 362),
            None,
            (161, 355),
            (406, 53),
            (396, 178),
            (543, 286),
            (490, 219),
            (272, 207),
            (521, 421),
        ],
        130: [
            (539, 396),
            None,
            (295, 467),
            (422, 86),
            (462, 211),
            (649, 269),
            (575, 219),
            (350, 287),
            (682, 413),
        ],
        134: [
            (428, 450),
            None,
            (196, 354),
            (543, 164),
            (488, 264),
            (593, 416),
            (562, 334),
            (354, 255),
            None,
        ],
        140: [
            (636, 325),
            None,
            (360, 302),
            None,
            (636, 111),
            (804, 239),
            (738, 183),
            (493, 148),
            (783, 400),
        ],
    }
)
# Keep zero placeholders at the unused indices. No brake or stud control.
anchors = np.array(
    [
        [0, 0],
        [-6.777, 0],
        [6.777, 0],
        [-0.297, -8.667],
        [0, 0],
        [0, 0],
        [0, 0],
        [0, 0],
        [-3.468, 1.882],
    ]
)


def xy(i):
    return np.array([[np.nan, np.nan] if k is None else k for k in p[i]], float)


def get(i, idx):
    a = xy(i)
    idx = [j for j in idx if not np.isnan(a[j, 0])]
    b = a[idx]
    y = np.c_[anchors[idx], [1] * len(idx)]
    if len(idx) > 2 and any(j >= 3 for j in idx):
        f = np.linalg.lstsq(y, b, rcond=None)[0]
        return (a - f[2]) @ np.linalg.inv(f[:2])
    if len(idx) < 2:
        return a * np.nan
    c, d = b[-1] - b[0]
    d1, d2 = anchors[idx[-1]] - anchors[idx[0]]
    factor = (d1 + d2 * 1j) / (c - d * 1j)
    return (a - b[0]) @ np.array(
        [[factor.real, factor.imag], [factor.imag, -factor.real]]
    ) + anchors[idx[0]]


scene = trimesh.load_scene(MODEL, process=False)
brake = scene.graph["brake"][0][:2, 3]
np.testing.assert_allclose(brake, scene.graph["brakePivot"][0][:2, 3])
joint = next(
    m
    for m in scene.graph.transforms.edge_data[
        scene.graph.transforms.parents["levers"], "levers"
    ]["metadata"]["fittings"]
    if m["title"] == "Runner friction spring screw"
)
root = np.array([joint["x"], joint["y"]])
writer = csv.writer(sys.stdout)
writer.writerow(
    [
        "source",
        "camera",
        "feature",
        "controls",
        "photo_x",
        "photo_y",
        "fitted_x",
        "fitted_y",
        "glb_x",
        "glb_y",
        "prior_error",
        "current_error",
        "pitch",
    ]
)


def record(i, method, name, n, pick, fit, pitch=""):
    prior, now = (
        ([0.162, -4.86], brake) if name == "brake" else ([-4.36652, -2.29193], root)
    )
    d0, d1 = np.linalg.norm(fit - prior), np.linalg.norm(fit - now)
    writer.writerow(
        [
            i,
            method,
            name,
            n,
            *pick,
            *fit.round(4),
            *now.round(4),
            round(d0, 4),
            round(d1, 4),
            pitch,
        ]
    )
    if method == "mounted" and i in [11, 12, 14, 23, 28]:
        assert d1 < d0 and d1 < 0.17
    if method == "bridge" and name == "spring":
        assert d1 < d0 and d1 < 0.12


for i in p:
    controls = [0, 1, 2, 3, 8] if i in [11, 12, 14, 23, 28, 29, 119, 340] else [0, 2]
    a = get(i, controls)
    count = sum(p[i][j] is not None for j in controls)
    method = "mounted" if count >= 3 else "two axes"
    pitch = np.linalg.norm(a[6] - a[4])
    record(
        i,
        method,
        "brake",
        count,
        p[i][4],
        a[4],
        round(pitch, 4) if np.isfinite(pitch) else "",
    )
    if i in [23, 28, 29, 340, 380]:
        record(i, method, "spring", count, p[i][5], a[5])
marks, roles = measured()
for i, points in marks.items():
    cam, _ = camera(marks, roles, i)
    for key, name in [("brake", "brake"), ("pivot", "spring")]:
        if roles[i][key] == "control":
            cam, _ = camera(
                marks, {i: {k: v for k, v in roles[i].items() if k != key}}, i
            )
        fit = project(np.linalg.inv(cam), [points[key]])[0]
        record(
            i,
            "bridge" if roles[i][key] != "partial or raised" else "raised",
            name,
            sum(r == "control" and k != key for k, r in roles[i].items()),
            points[key],
            fit,
        )
