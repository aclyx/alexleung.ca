"""Measure visible screw slots and withhold the intermediate fixing from camera fits.

Run screw_study.py DTK_DIRECTORY SERVICE_DIRECTORY REVIEW_DIRECTORY in the
checkout. The annotated review has both raw render sets and the fixed rim
projection. DTK 21,23 and 34,36,46 calibrate the position. The opposite
plate side, supplied uncased still and second service are checks.
"""

import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.optimize import least_squares, minimize_scalar
from support_service import FIXINGS, PLATE
from upper_support import MARKS, PIVOT, SOURCES, rim
from well_registration import SEATS, live_axes, movement_nodes, read_seats

MODEL = Path("public/assets/moonwatch/movement.glb")
PREVIOUS = np.array([10.19, 6.5991778426])
# Indices in the exposed train table. Dark annuli initialize the search.
IDS = [12, 13, 14, 7, 8, 9, 10]
SEEDS = {
    21: [
        (417, 757, 26),
        (580, 558, 22),
        (665, 756, 23),
        (594, 264, 16),
        (218, 192, 24),
        (831, 346, 26),
        (217, 626, 28),
    ],
    23: [
        (428, 748, 26),
        (580, 546, 22),
        (679, 741, 23),
        (579, 249, 16),
        (200, 204, 24),
        (820, 317, 26),
        (217, 630, 28),
    ],
    0: [(154, 600, 23)],
    346: [(201, 329, 33)],
    348: [(230, 340, 32)],
    354: [(211, 380, 33), (458, 206, 30), (513, 456, 30)],
}
theta = np.linspace(0, np.pi * 2, 240, endpoint=False)
directions = np.c_[np.cos(theta), np.sin(theta)]


def polar(gray, xy, rr, angles=directions):
    p = xy + angles[:, None] * rr[None, :, None]
    return map_coordinates(gray, p.transpose(2, 0, 1)[::-1], order=1)


def edge(gray, seed):
    x, y, r = seed
    t = np.arange(-7, 7.1, 0.25)
    a = polar(gray, [x, y], rr=r + t)
    z = gaussian_filter1d(a, 3, axis=1)
    n = np.argmin(z + 0.25 * t * t, axis=1)
    ok = (abs(t[n]) < 6.75) & (np.ptp(z, axis=1) > 24)
    D = np.c_[directions, np.ones(len(theta)), np.cos(2 * theta), np.sin(2 * theta)]
    c = least_squares(
        lambda v: (D @ v - t[n])[ok], np.zeros(5), loss="soft_l1", f_scale=0.65
    )
    return np.add(c.x, [x, y, r, 0, 0])


def sliceat(gray, C, deg):
    t = np.deg2rad(deg)
    v = np.array([np.cos(t), np.sin(t)])
    w = np.array([-v[1], v[0]])
    p = C[:2] + C[2] * (
        np.linspace(-0.62, 0.62, 47)[:, None, None] * v
        + np.arange(-0.42, 0.421, 0.005)[None, :, None] * w
    )
    return np.median(map_coordinates(gray, p.transpose(2, 0, 1)[::-1], order=1), axis=0)


def slot(gray, C):
    def merit(d):
        line = sliceat(gray, C, d)
        return -np.std(line)

    deg = min(np.arange(0, 180, 3), key=merit)
    t = minimize_scalar(merit, bounds=(deg - 4, deg + 4), method="bounded").x
    s = sliceat(gray, C, t)
    return t, s


def measure(a, seeds):
    for key, seed in zip(IDS, seeds):
        center = edge(a, seed)
        deg, line = slot(a, center)
        # Separated dark minima on opposite sides of the centre. Require
        # contrast on both sides. One broad shadow cannot measure the width.
        troughs = [lo + np.argmin(line[lo:hi]) for lo, hi in [(31, 78), (90, 138)]]
        left, right = troughs
        crest = np.max(line[left + 1 : right])
        contrast = crest - max(line[left], line[right])
        width = (
            (right - left) * 0.005 / 2
            if contrast > 12 and left > 31 and right < 137
            else ""
        )
        yield key, center, deg % 180, width, contrast


def mounted(i, image, axes):
    initial, pivot, jewel, _ = MARKS[i]
    observed = np.array([pivot, jewel])
    target = np.array([PIVOT, complex(*axes["intermediate"])])
    for cutoff in (22, 30, 38, 46):
        (x, y, *_), _ = rim(image, initial, cutoff)
        u = np.r_[x + 1j * y, observed].conj()
        v = np.r_[complex(*axes["fourth"]), target]
        for idx in ([0, 1, 2], [0, 1], [0, 2], [1, 2]):
            design = np.column_stack([u[idx], np.ones(len(idx))])
            k, b = np.linalg.lstsq(design, v[idx], rcond=None)[0]
            yield (
                "".join("DPI"[j] for j in idx),
                cutoff,
                np.array([[k.real, k.imag], [k.imag, -k.real]]),
                np.array([b.real, b.imag]),
            )


def bare(i, axes, seats):
    nodes = movement_nodes(MODEL)
    third = next(n for n in nodes if n.get("name") == "third")
    xy = third["matrix"][12:14] if "matrix" in third else third["translation"][:2]
    bridge = next(n for n in nodes if n.get("name") == "bridge")
    fixes = {f["title"]: [f["x"], f["y"]] for f in bridge["extras"]["fittings"]}
    design = np.array(PLATE[i][:7] + FIXINGS[i])
    model = np.array(
        [
            axes["center"],
            xy,
            axes["fourth"],
            axes["intermediate"],
            axes["escape"],
            axes["fork"],
            axes["balance"],
            seats[SEATS["small_support"]],
            seats[SEATS["inner"]],
            seats[SEATS["outer"]],
            fixes["Train bridge rim screw"],
            fixes["Inner bridge screw"],
            fixes["Outer ledge fixing"],
        ]
    )
    for subset in ([0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12], [0, 2, 3, 4, 5, 6, 8, 9]):
        fit = np.linalg.lstsq(
            np.c_[design[subset], np.ones(len(subset))], model[subset], rcond=None
        )[0]
        yield f"plate-{len(subset)}", "", fit[:2], fit[2]


def write(path, header, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header.split())
        for row in rows:
            writer.writerow(
                [round(x, 5) if isinstance(x, (float, np.floating)) else x for x in row]
            )


def main(dtk, video, kit):
    index = json.loads(Path(__file__).with_name("verified-sources.json").read_text())
    axes = live_axes(MODEL)
    seats = read_seats(MODEL)
    now = seats[SEATS["small_support"]]
    results = kit / "results"
    H = np.array(json.loads((results / "rim-camera.json").read_text()))
    slots = []
    loc = []
    for i in [21, 23, 34, 36, 46, 45, 0, 346, 348, 354]:
        path = (
            kit / "reference.png"
            if i == 0
            else dtk / f"{i}.jpg"
            if i < 100
            else video / f"frame-{i}.png"
        )
        digest = SOURCES[i] if i in SOURCES else index[str(i)]["sha256"]
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
        image = Image.open(path)
        if i in SEEDS:
            for key, c, angle, width, confidence in measure(
                np.array(image.convert("L"), float), SEEDS[i]
            ):
                if key == 12:
                    centre = c[:2]
                slots.append([i, key, *c[:3], angle, angle, width, confidence])
            projections = mounted(i, np.asarray(image.convert("RGB"), float), axes)
        else:
            centre = np.array(FIXINGS[i][0])
            projections = bare(i, axes, seats)
        for method, cutoff, M, b in projections:
            q = centre @ M + b
            errors = np.linalg.norm(
                (np.array([PREVIOUS, now]) - q) @ np.linalg.inv(M), axis=1
            )
            loc.append([i, method, cutoff, *centre, *q, *errors])
    for version in [52, 53]:
        with (results / f"train{version}-marks.csv").open() as handle:
            marks = list(csv.DictReader(handle))
        centers = [
            (float(marks[key - 1]["render_x"]), float(marks[key - 1]["render_y"]), r)
            for key, r in zip(IDS, [25, 22, 22, 16, 25, 26, 25])
        ]
        a = np.array(
            Image.open(kit / f"plate{version}/train23.png").convert("L"), float
        )
        for key, c, angle, width, confidence in measure(a, centers):
            p = H @ np.r_[c[:2], 1.0]
            mat = H[:2, :2] - np.outer(p[:2] / p[2], H[2, :2])
            t = np.radians(angle)
            vec = mat @ np.array([np.cos(t), np.sin(t)])
            slots.append(
                [
                    f"v{version}",
                    key,
                    *c[:3],
                    angle,
                    np.degrees(np.arctan2(vec[1], vec[0])) % 180,
                    width,
                    confidence,
                ]
            )
    write(
        results / "screw-registration53.csv",
        "source fit threshold x_px y_px x y before_px after_px",
        loc,
    )
    write(
        results / "slots53.csv",
        "source id x_px y_px shadow_r_px raw_deg image_deg trough_fraction trough_contrast",
        slots,
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
