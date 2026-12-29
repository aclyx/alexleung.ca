"""Measure the exposed escapement area in the independent 3861 service.
Coordinates in the 898 x 505 player view. See REVISION-36.md.
"""

import csv
import sys
from pathlib import Path

import numpy as np
import trimesh
from bridge_photos import source
from PIL import Image, ImageDraw
from scipy.ndimage import (
    binary_erosion,
    binary_fill_holes,
    gaussian_filter,
    map_coordinates,
)
from scipy.spatial import cKDTree
from well_registration import SEATS, live_axes, read_seats

MODEL = Path("public/assets/moonwatch/movement.glb")
# Primary picks in the bare movement. AXES order followed by the two
# receiving bores and the small support candidate. Mixed heights.
BARE = {
    143: [
        [489, 200],
        [365, 216],
        [358, 268],
        [442, 338],
        [396, 318],
        [393, 355],
        [446, 291],
        [401, 399],
        [296, 303],
    ],
    144: [
        [503, 205],
        [379, 221],
        [371, 271],
        [454, 345],
        [406, 323],
        [405, 360],
        [458, 296],
        [413, 404],
        [309, 309],
    ],
    145: [
        [508, 201],
        [384, 217],
        [376, 268],
        [460, 341],
        [413, 319],
        [411, 357],
        [464, 294],
        [419, 401],
        [315, 305],
    ],
}
# 344 / 346 / 354. Six holes in the plate and the balance bearing.
# Last two pairs are the bores and the corresponding installed screws.
PLATE = {
    344: [
        [656, 308],
        [706, 232],
        [772, 279],
        [778, 171],
        [810, 216],
        [370, 350],
        [505, 197],
        [463, 100],
        [502, 350],
    ],
    346: [
        [651, 394],
        [700, 319],
        [766, 363],
        [770, 259],
        [806, 307],
        [370, 430],
        [504, 282],
        [463, 189],
        [501, 430],
    ],
    354: [
        [663, 410],
        [706, 332],
        [775, 375],
        [773, 268],
        [808, 313],
        [383, 465],
        [505, 305],
        [458, 207],
        [514, 456],
    ],
}
# First two screws and two jewels set the local fit. Remaining
# features are checked independently. The upper end is partly covered.
TARGET = [
    [458, 207],
    [514, 456],
    [395, 301],
    [437, 373],
    [389, 366],
    [419, 332],
    [444, 423],
    [505, 305],
    [263, 228],
    [211, 380],
    [204, 86],
]
OBSERVED_EDGE = [
    [353, 188],
    [342, 204],
    [331, 225],
    [323, 247],
    [319, 267],
    [318, 290],
    [320, 316],
    [326, 340],
    [333, 358],
    [341, 376],
    [352, 391],
    [365, 406],
    [381, 419],
    [398, 430],
    [418, 440],
    [439, 447],
    [454, 451],
    [469, 460],
    [481, 473],
    [493, 483],
    [506, 489],
    [521, 490],
    [537, 484],
    [550, 471],
    [555, 456],
    [552, 440],
    [544, 421],
    [533, 403],
    [524, 384],
    [513, 366],
    [497, 354],
    [478, 347],
    [461, 341],
    [446, 333],
    [431, 322],
    [422, 307],
    [422, 293],
    [427, 278],
    [435, 262],
    [446, 249],
    [460, 242],
    [476, 237],
    [487, 230],
    [495, 219],
    [501, 203],
    [507, 181],
    [512, 159],
]


def fit(src, dst):
    design = np.c_[src, np.ones(len(src))]
    mat, _, rank, _ = np.linalg.lstsq(design, dst, rcond=None)
    assert rank == 3
    return mat, np.linalg.norm(design @ mat - dst) / np.sqrt(len(src))


def outline(cam):
    # Rasterize the assembly at four samples per pixel. Exclude holes
    # from the outside-edge metric. Preserve the uncovered segment only.
    s = trimesh.load_scene(MODEL, process=False)
    im = Image.new("1", (898 * 4, 505 * 4))
    draw = ImageDraw.Draw(im)
    for node in s.graph.nodes_geometry:
        if s.graph.transforms.parents[node] != "escapeBridge":
            continue
        mat, key = s.graph[node]
        mesh = s.geometry[key].copy().apply_transform(mat)
        xy = (
            (np.c_[mesh.vertices[:, :2], np.ones(len(mesh.vertices))] @ cam * 4)
            .round()
            .astype(int)
        )
        for tri in xy[mesh.faces]:
            draw.polygon([tuple(p) for p in tri], fill=1)
    mask = binary_fill_holes(np.asarray(im))
    y, x = np.nonzero(mask & ~binary_erosion(mask))
    return np.c_[x, y] / 4


def write_edges(im, points, edge, dest):
    """Search 8 px on either side of manual picks along local normals.
    Keep low-contrast failures in the report. Only accepted rays contribute
    to the edge statistics. The camera never uses these boundary points.
    """
    pts = np.asarray(points)
    tangent = np.gradient(pts, axis=0)
    normal = tangent[:, ::-1] * [1, -1] / np.linalg.norm(tangent, axis=1)[:, None]
    rr = np.arange(-9.5, 9.75, 0.25)
    rays = pts[:, None, :] + rr[None, :, None] * normal[:, None, :]
    brightness = map_coordinates(
        gaussian_filter(im, 1.0), [rays[:, :, 1], rays[:, :, 0]], order=1
    )
    delta = brightness[:, 12:] - brightness[:, :-12]
    best = (delta * np.exp(-0.5 * (rr[6:-6] / 8) ** 2)).argmax(axis=1)
    tree = cKDTree(edge)
    with dest.open("x") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "index",
                "initial_x",
                "initial_y",
                "contrast",
                "use",
                "edge_x",
                "edge_y",
                "model_x",
                "model_y",
                "distance_px",
            ]
        )
        for i, k in enumerate(best):
            pt = rays[i, k + 6]
            d, m = tree.query(pt)
            writer.writerow(
                [
                    i + 1,
                    *pts[i],
                    round(delta[i, k], 3),
                    int(delta[i, k] >= 90),
                    *pt.round(3),
                    *edge[m],
                    round(d, 3),
                ]
            )


def report():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "seconds",
            "fit",
            "feature",
            "observed_x",
            "observed_y",
            "projected_x",
            "projected_y",
            "residual_px",
            "control_rms_px",
        ]
    )

    def row(i, fitname, name, observed, projected, rms):
        writer.writerow(
            [
                i,
                fitname,
                name,
                *observed,
                *np.round(projected, 3),
                round(np.linalg.norm(observed - projected), 3),
                round(rms, 3),
            ]
        )

    seats = read_seats(MODEL)
    current = live_axes(MODEL)
    axes = np.array(list(current.values()))
    locations = np.array([seats[name] for name in SEATS.values()])
    for i, points in BARE.items():
        for offset in (0, 2):
            cam, rms = fit(axes[offset:], points[offset:6])
            for name, seen, pt in zip(SEATS, points[6:], locations, strict=True):
                row(
                    i,
                    "six axes" if offset == 0 else "four local axes",
                    name,
                    seen,
                    np.r_[pt, 1] @ cam,
                    rms,
                )
    for i in (344, 346):
        cam, rms = fit(PLATE[i][:7], PLATE[354][:7])
        for j, name in enumerate(("inner", "outer"), 7):
            row(
                i, "plate to 354", name, PLATE[354][j], np.r_[PLATE[i][j], 1] @ cam, rms
            )
    marks = np.array(
        [
            *locations[:2],
            current["escape"],
            current["fork"],
            [5.7833337, 7.7455224],
            [4.7043063, 7.3572252],
            [5.4339604, 9.6824419],
            current["balance"],
            current["intermediate"],
            locations[2],
            current["fourth"],
        ]
    )
    cam, rms = fit(marks[:4], TARGET[:4])
    for j, name in enumerate(
        (
            "inner",
            "outer",
            "escape",
            "fork",
            "round opening",
            "small opening",
            "slot",
            "balance",
            "intermediate",
            "small support",
            "drive",
        )
    ):
        row(
            354,
            "arch control" if j < 4 else "arch check",
            name,
            TARGET[j],
            np.r_[marks[j], 1] @ cam,
            rms,
        )
    # Project the diameter of the installed head or visible rim in each direction.
    # Read the two screw radii from the active build as well. The larger
    # support number below measures the rim, not the head.
    scene = trimesh.load_scene(MODEL, process=False)
    info = scene.graph.transforms.edge_data[
        scene.graph.transforms.parents["escapeBridge"], "escapeBridge"
    ]["metadata"]["fittings"]
    radii = {row["title"]: row["r"] for row in info}
    for j, r in [
        (0, radii[SEATS["inner"]]),
        (1, radii[SEATS["outer"]]),
        (2, 0.434),
        (3, 0.434),
        (4, 0.43),
        (5, 0.312),
        (9, 0.89946),
    ]:
        dims = 2 * r * np.linalg.norm(cam[:2], axis=0)
        observed = [
            [62, 56],
            [61, 60],
            [36, 33],
            [36, 34],
            [37, 34],
            [27, 26],
            [74, 70],
        ]
        name = [
            "inner",
            "outer",
            "escape",
            "fork",
            "round opening",
            "small opening",
            "support",
        ]
        at = min(6, j)
        row(354, "width and height", name[at], observed[at], dims, rms)
    edge = outline(cam)
    if len(sys.argv) == 3:
        image = source(Path(sys.argv[1]), 354)
        write_edges(
            np.asarray(Image.open(image).convert("L"), float),
            OBSERVED_EDGE,
            edge,
            Path(sys.argv[2]),
        )
    elif len(sys.argv) != 1:
        raise SystemExit("Use arch_service.py [FRAME_DIRECTORY NEW_EDGE_CSV]")

    _, indices = cKDTree(edge).query(OBSERVED_EDGE)
    for n, (pt, idx) in enumerate(zip(OBSERVED_EDGE, indices, strict=True), 1):
        row(354, "arch edge", n, pt, edge[idx], rms)


if __name__ == "__main__":
    report()
