"""Measure the bare 3861 mainplate in DTK 34, 36, 45 and 46.

Run plate_registration.py /dir/with/dtk /empty/output/directory
in the project root after the GLB build. The seven staff positions and
six screw seats were established before this pass.
"""

import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from bridge_service import homography, project
from chronograph_rims import fit
from PIL import Image
from scipy.ndimage import label
from support_service import FIXINGS, PLATE
from well_registration import SEATS, read_seats, registration

MODEL = Path("public/assets/moonwatch/movement.glb")
# Frozen revision 41 references. Seven staff centres followed by the six screws.
CONTROLS = np.array(
    [
        [0, 0],
        [3.9, -2],
        [6.777, 0],
        [7.29, 3.888],
        [4.8527471, 6.540376],
        [4.7281236, 8.8576557],
        [2.2156954, 7.5314602],
        [10.01731487, 6.59917784],
        [2.1738222, 4.9845372],
        [3.9773993, 11.4895232],
        [3.48, -11.44],
        [-8.45, 4.695],
        [12.46, -0.47],
    ]
)
# Paired locations on opposite faces. Only openings visible in both
# images are included. Follow-up views are of the same movement.
DRILLS = [
    (-2.88, -10.86, 0.7, [398, 746], [440, 104]),
    (-8.45, -5.97, 0.294, [633, 706], [644, 144]),
    (-11.3, -3.09, 0.75, [787, 701], [784, 137]),
    (8.9, 2.5, 0.35, [367, 198], [354, 618]),
    (-6.38, 5.93, 0.49, [810, 380], [819, 442]),
    (-10.44, 7.4, 0.29, [944, 416], [951, 410]),
    (-7.77, 8.55, 0.34, [891, 338], [900, 480]),
]
# Tracks around the barrel pocket on the caseback side, away from
# the gold wheel teeth. 46 sets the fit. 36 checks the visible area.
RIM = {
    46: [
        [384, 68],
        [466, 31],
        [538, 24],
        [606, 42],
        [669, 87],
        [701, 153],
        [701, 200],
        [694, 248],
        [676, 284],
        [640, 327],
        [606, 349],
        [550, 368],
        [497, 374],
        [452, 365],
        [410, 340],
        [360, 287],
        [336, 236],
        [331, 182],
        [343, 128],
    ],
    36: [
        [460, 43],
        [512, 35],
        [562, 39],
        [617, 61],
        [665, 101],
        [689, 141],
        [704, 188],
        [704, 224],
        [691, 276],
        [668, 313],
        [634, 341],
        [590, 361],
        [545, 371],
        [499, 372],
        [449, 360],
        [390, 320],
        [354, 273],
        [343, 243],
        [340, 193],
        [350, 148],
        [376, 98],
    ],
}


def seats(target):
    old = CONTROLS[7]
    for i in [34, 36, 45, 46]:
        marks = np.array(PLATE[i][:7] + FIXINGS[i])
        ix = np.arange(len(marks)) != 7
        mat = np.linalg.lstsq(
            np.c_[marks[ix], np.ones(sum(ix))], CONTROLS[ix], rcond=None
        )[0]
        origin = np.r_[marks[7], 1] @ mat
        err = [
            np.linalg.norm((p - origin) @ np.linalg.inv(mat[:2])) for p in [old, target]
        ]
        yield i, "plate, 12 marks", *origin, *err
    for row in csv.DictReader(Path(__file__).with_name("well-registration.csv").open()):
        for name, origin, camera, _ in registration(row):
            if name == "small_support":
                err = [np.linalg.norm((p - origin) @ camera) for p in (old, target)]
                yield row["image"], "six shafts", *origin, *err
    u, v = 663, 655
    mark = np.array(
        [
            0.200073897 * u + 2.36750028 * v - 830.561681,
            -2.22279775 * u + 0.0478191692 * v + 1702.34324,
        ]
    )
    origin = (mark - 500) * [0.027, -0.027]
    yield (
        "steel reverse panda",
        "1000 unit frame",
        *origin,
        *[np.linalg.norm(p - origin) / 0.027 for p in (old, target)],
    )


def drills():
    for i, ix in [(45, 0), (46, 1)]:
        base = np.array(PLATE[i][:7] + FIXINGS[i])
        cam = homography(base, CONTROLS)
        for k, (x, y, r, *pair) in enumerate(DRILLS, 1):
            point = pair[ix]
            uv = project(cam, [point])[0]
            prediction = project(np.linalg.inv(cam), [[x, y]])[0]
            yield (
                i,
                k,
                x,
                y,
                r,
                *point,
                *uv,
                *prediction,
                np.linalg.norm(prediction - point),
            )


def pocket_radii():
    for i in [46, 36]:
        base = np.array(PLATE[i][:7] + FIXINGS[i])
        projected = project(homography(base, CONTROLS), np.asarray(RIM[i]))
        radii = np.linalg.norm(projected - [-2.94, -6.24], axis=1)
        yield i, len(radii), radii.mean(), radii.min(), radii.max()


def chamber(i, radius=5.39):
    pts = np.array(RIM[i])
    x, y, r, h, b = fit(pts[:, 0] + 1j * pts[:, 1], [518, 200, 176, 8, 0])
    scale = np.array([[r + h, b], [b, r - h]]) / radius
    axis = (np.array(PLATE[i][2]) - PLATE[i][0]) @ np.linalg.inv(scale)
    c, s = axis / np.linalg.norm(axis)
    return np.array([x, y]), np.array([[c, s], [s, -c]]) @ scale


def layer_points():
    # Project exported triangles crossing the lower skin onto its plane.
    # Use a true slice, so neither a rear chamfer nor a cover can mimic
    # a through-cut. Verify.mjs checks the axial path and installed cover.
    import trimesh

    scene = trimesh.load_scene(MODEL, process=False)
    segments = []
    for n in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[n] != "plate":
            continue
        m, g = scene.graph[n]
        mesh = scene.geometry[g].copy().apply_transform(m)
        block = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, -1.96])
        segments.extend(block[:, :, :2])
    return np.array(segments)


def clear(points, segments):
    # Parity on the horizontal section. These particular points are
    # near the drum, entirely inside the outer plate.
    x, y = points.T
    odd = np.zeros(len(x), dtype=bool)
    for (u, v), (a, b) in segments:
        if v == b or max(b, v) < y.min() or min(b, v) > y.max() or max(a, u) < x.min():
            continue
        odd ^= ((y > v) != (y > b)) & (x < (y - v) * (a - u) / (b - v) + u)
    return ~odd


def windows(root, index, radius=5.39):
    section = layer_points()
    for i in [46, 36]:
        path = root / f"{i}.jpg"
        assert sha256(path.read_bytes()).hexdigest() == index[str(i)]["sha256"]
        img = np.asarray(Image.open(path).convert("L"))
        o, c = chamber(i, radius)
        for channel, x0, y0, u, v in [
            ("wide", 540, 348, 116, 50),
            ("narrow", 686, 254, 56, 95),
        ]:
            # Separate the two bright connected areas with individual seeds.
            y, x = np.mgrid[y0 - v : y0 + v, x0 - u : x0 + u]
            xy = (np.c_[x.ravel(), y.ravel()] - o) @ np.linalg.inv(c)
            phase = np.degrees(np.arctan2(xy[:, 1], xy[:, 0]))
            rho = np.linalg.norm(xy, axis=1)
            angle = (
                (phase > 28) & (phase < 98)
                if channel == "wide"
                else (phase > 99) & (phase < 154)
            )
            model = (
                clear(xy + [-2.94, -6.24], section)
                & angle
                & (rho > 3.77)
                & (rho < 5.51)
            ).reshape(y.shape)
            for cutoff in (215, 225, 232):
                labels, _ = label(img > cutoff)
                hit = labels[y0, x0]
                if hit == 0:
                    raise ValueError((i, channel, cutoff))
                photo = labels[y, x] == hit
                in_both = (photo & model).sum()
                yield (
                    i,
                    channel,
                    cutoff,
                    photo.sum(),
                    model.sum(),
                    in_both,
                    (photo | model).sum(),
                    in_both / (photo | model).sum(),
                    np.hypot(
                        x[photo].mean() - x[model].mean(),
                        y[photo].mean() - y[model].mean(),
                    ),
                )


def save(folder, name, keys, rows):
    with (folder / f"{name}.csv").open("w") as stream:
        w = csv.writer(stream)
        w.writerow(keys.split())
        for row in rows:
            w.writerow(
                [round(x, 5) if isinstance(x, (float, np.floating)) else x for x in row]
            )


def main(root, folder):
    folder.mkdir(exist_ok=True)
    index = json.loads(Path(__file__).with_name("verified-sources.json").read_text())
    for i in [23, 25, 28, 31, 34, 36, 45, 46]:
        assert (
            sha256((root / f"{i}.jpg").read_bytes()).hexdigest()
            == index[str(i)]["sha256"]
        )
    save(
        folder,
        "seat-trials",
        "source method measured_x measured_y v41_dist v42_dist",
        seats(read_seats(MODEL)[SEATS["small_support"]]),
    )
    save(
        folder,
        "paired-drills",
        "source id model_x model_y model_radius x y estimate_x estimate_y projection_x projection_y error_px",
        drills(),
    )
    save(folder, "recess-radii", "view points mean min max", pocket_radii())
    # The floor fit uses the radius at the window ends. Retain the
    # contrary fit using the independently estimated mouth as scale.
    save(
        folder,
        "barrel-mouth",
        "source shape cutoff photo_area model_area overlap union iou centre_error_px",
        windows(root, index, 5.84),
    )
    save(
        folder,
        "barrel-windows",
        "source shape cutoff photo_area model_area overlap union iou centre_error_px",
        windows(root, index),
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
