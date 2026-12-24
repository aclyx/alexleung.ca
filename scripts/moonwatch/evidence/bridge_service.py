"""Check three train bridge screws against service images. Run from the repo root.

Use DTK 28 as the working plane. Fit only to named controls. Project screw
centers from the GLB, and other marks directly from the reference photograph.
Image-to-image errors for these other marks say nothing about the mesh.
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SCREWS = {
    "left screw": ("Train bridge rim screw", (3.51, -11.36)),
    "right screw": ("Inner bridge screw", (-8.45, 4.55)),
    "side screw": ("Outer ledge fixing", (12.47, -0.35)),
}
AXES = {
    "center": (0, 0),
    "third": (3.9, -2),
    "fourth": (6.777, 0),
    "arbor": (-2.94, -6.24),
    "transfer": (-3.468, 1.882),
}


def measured():
    marks = {}
    roles = {}
    with (HERE / "bridge-service.csv").open() as f:
        for r in csv.DictReader(f):
            i = int(r["source"])
            n = r["feature"]
            roles.setdefault(i, {})[n] = r["role"]
            if r["x"]:
                marks.setdefault(i, {})[n] = (float(r["x"]), float(r["y"]))
    for group in roles.values():
        assert group.keys() == roles[28].keys() and len(group) == 43
    return marks, roles


def centers():
    b = Path("public/assets/moonwatch/movement.glb").read_bytes()
    nodes = json.loads(b[20 : 20 + int.from_bytes(b[12:16], "little")])["nodes"]
    seats = next(n for n in nodes if n.get("name") == "bridge")["extras"]["fittings"]
    return {s["title"]: (s["x"], s["y"]) for s in seats}


def homography(src, dst):
    rows = []
    rhs = []
    for (x, y), (u, v) in zip(src, dst, strict=True):
        rows.extend(
            [[x, y, 1, 0, 0, 0, -x * u, -y * u], [0, 0, 0, x, y, 1, -x * v, -y * v]]
        )
        rhs.extend([u, v])
    fit, _, rank, _ = np.linalg.lstsq(rows, rhs, rcond=None)
    assert rank == 8
    return np.r_[fit, 1].reshape(3, 3).T


def project(cam, pts):
    a = np.c_[pts, np.ones(len(pts))] @ cam
    return a[:, :2] / a[:, 2:]


def camera(marks, roles, i):
    names = [n for n, role in roles[i].items() if role == "control"]
    assert not set(names).intersection(SCREWS) and "drill f" not in names
    base = np.linalg.lstsq(
        np.c_[list(AXES.values()), np.ones(5)],
        np.c_[[marks[28][n] for n in AXES], np.ones(5)],
        rcond=None,
    )[0]
    register = homography([marks[28][n] for n in names], [marks[i][n] for n in names])
    return base @ register, register


def report():
    marks, roles = measured()
    axes = centers()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        [
            "source",
            "feature",
            "role",
            "from",
            "observed_x",
            "observed_y",
            "expected_x",
            "expected_y",
            "error_px",
            "old_error_px",
            "drill_f_offset_model",
        ]
    )
    for i in roles:
        cam, h = camera(marks, roles, i)
        for name, role in roles[i].items():
            row = [i, name, role]
            if name not in marks[i]:
                out.writerow(row + [""] * 8)
                continue
            seen = marks[i][name]
            old = offset = ""
            if name in SCREWS:
                title, prior = SCREWS[name]
                kind = "model"
                point = project(cam, [axes[title]])[0]
                old = round(np.linalg.norm(project(cam, [prior])[0] - seen), 3)
            else:
                kind = "photo 28"
                point = project(h, [marks[28][name]])[0]
                if name == "drill f":
                    loc = project(np.linalg.inv(cam), [seen])[0]
                    offset = round(np.linalg.norm(loc - [-7.78, 1.196]), 4)
            out.writerow(
                [
                    *row,
                    kind,
                    *seen,
                    *np.round(point, 3),
                    round(np.linalg.norm(point - seen), 3),
                    old,
                    offset,
                ]
            )


if __name__ == "__main__":
    report()
