"""Project archived DTK location marks onto named GLB triangles.

Run from the repository root. A mark landing inside the projected footprint
has distance zero. These are location hints, not measured edges. The test
includes hidden material and infers neither lever depth nor crown position.
"""

import argparse
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from bridge_service import homography, project
from keyless_contact import pieces
from plate_candidates import pts31, pts46
from plate_registration import CONTROLS
from support_service import FIXINGS, PLATE


def fit(model, photo, sign):
    """Fit a similarity with the appropriate handedness for each face."""
    z = model[:, 0] + sign * 1j * model[:, 1]
    target = photo[:, 0] + 1j * photo[:, 1]
    a, b = np.linalg.lstsq(np.column_stack([z, np.ones(len(z))]), target, rcond=None)[0]

    def apply(points):
        result = a * (points[:, 0] + sign * 1j * points[:, 1]) + b
        return np.column_stack([result.real, result.imag])

    return apply


def footprint(scene, name, camera, target):
    distances = []
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != name:
            continue
        matrix, key = scene.graph[node]
        mesh = scene.geometry[key]
        xy = camera(trimesh.transform_points(mesh.vertices, matrix))
        tri = np.column_stack([xy, np.zeros(len(xy))])[mesh.faces]
        # Exclude edge-on degenerate triangles before the closest-point query.
        a, b, c = tri.transpose(1, 0, 2)
        tri = tri[np.abs(np.cross(b - a, c - a)[:, 2]) > 1e-8]
        if len(tri):
            nearest = trimesh.triangles.closest_point(
                tri, np.broadcast_to(target, (len(tri), 3))
            )
            distances.append(np.linalg.norm(nearest - target, axis=1).min())
    assert distances and np.isfinite(distances).all(), name
    return min(distances)


# Pixel centres on the 800 × 640 images in the 3861 service PDF. Measure
# the bright-to-dark upper edge away from the barrel, tab and plate recess.
PHOTO_HASHES = {
    31: "f30b5972ed975b0cbf0b003cbde6705141ea3b857772b43069032799fafbc3f3",
    34: "7b130348dfac7377fe42edb575117702a99dd8b35b99b696d8efec0d1e0288ab",
}
EDGE = {
    31: [(523, 248), (535, 243), (550, 236), (581, 221)],
    34: [(530, 256), (543, 250), (556, 245), (587, 231)],
}


def blade_cuts(mesh, camera, columns, scale=1):
    """All projected triangle intervals along the requested columns."""
    tri = camera(mesh.vertices)[mesh.faces] * scale
    a, b = tri.reshape(-1, 2), np.roll(tri, 1, axis=1).reshape(-1, 2)
    for x in columns:
        hit = (a[:, 0] < x) != (b[:, 0] < x)
        assert hit.any(), x
        left, right = a[hit], b[hit]
        t = (x - left[:, 0]) / (right[:, 0] - left[:, 0])
        yield (left[:, 1] + t * (right[:, 1] - left[:, 1])).reshape(-1, 2)


def blade_edge(mesh, camera, number):
    columns = [x for x, _ in EDGE[number]]
    projected = []
    for cuts in blade_cuts(mesh, camera, columns, 800 / 1080):
        # A vertical line can cross both the short horn by the pinion
        # and the long arm below it. Collect each triangle's interval
        # and follow only the connected section furthest from the stem.
        upper = cuts.max()
        for lo, hi in sorted(np.sort(cuts, axis=1), key=lambda pair: -pair[1]):
            if hi < upper - 1e-5:
                break
            upper = min(upper, lo)
        projected.append(upper)
    return np.asarray(projected)[:, None]


def edge_samples(image, number):
    observed = []
    for x, y in EDGE[number]:
        row = []
        for cutoff in (130, 150, 170):
            col = image[y - 10 : y + 1, x]
            i = np.flatnonzero((col[:-1] >= cutoff) & (col[1:] < cutoff))[0]
            row.append(y - 10 + i + (col[i] - cutoff) / (col[i] - col[i + 1]))
        observed.append(row)
    return np.asarray(observed)


def edge_errors(scene, number, camera, photo):
    from PIL import Image

    assert sha256(photo.read_bytes()).hexdigest() == PHOTO_HASHES[number], photo
    image = np.asarray(Image.open(photo).convert("L"), dtype=float)
    assert image.shape == (640, 800)
    blank = [m for m in pieces(scene, "balanceStop") if m.bounds[1, 2] < -0.75]
    assert blank
    mesh = trimesh.util.concatenate(blank)
    error = blade_edge(mesh, camera, number) - edge_samples(image, number)
    print(
        number,
        "upper edge mean absolute error at 130/150/170",
        np.round(np.abs(error).mean(axis=0), 2),
    )


def stop_landmarks(scene, number, cameras):
    # Pivot of the new rocker or the previous translational group origin.
    # Only 34 exposes the terminal. The train hides that end in 31.
    pivot = scene.graph["balanceStop"][0][:2, 3]
    (tip,) = [m for m in pieces(scene, "balanceStop") if m.bounds[1, 2] > 1.6]
    checks = [("post", pivot, {31: [615, 206], 34: [621, 218]}[number])]
    if number == 34:
        checks.append(("terminal", tip.bounds.mean(axis=0)[:2], [463, 299]))
    for name, point, target in checks:
        misses = [
            np.linalg.norm(camera(np.array([point]))[0] * (800 / 1080) - target)
            for camera in cameras
        ]
        print(
            number,
            name,
            "miss and omission range in PDF pixels",
            *np.round([misses[0], min(misses[1:]), max(misses[1:])], 2),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument(
        "--photos",
        type=Path,
        help="Folder containing img-048.jpg and img-051.jpg from pdfimages -j",
    )
    args = parser.parse_args()
    scene = trimesh.load_scene(args.model, process=False)
    with open("scripts/moonwatch/PHOTO-INDEX-31.csv", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    # Four DTK 42 centres from front_pair.py. Exclude the selector parts.
    axes = ("center", "motion", "settingGear", "settingIdler")
    model = np.array([scene.graph[name][0][:2, 3] for name in axes])
    photo42 = np.array([[538, 409], [641, 355], [724, 505], [725, 439]])
    # Seven staff positions plus six fixing centres using the frozen plate
    # registration. Transfer 46 to 31 without using the raised train axes.
    photo31 = project(homography(pts46[4:], pts31[4:]), PLATE[46][:7] + FIXINGS[46])
    photo34 = np.array(PLATE[34][:7] + FIXINGS[34])
    print("DTK group fit_rms_px miss_px omit_one_min_px omit_one_max_px")
    for number, xyz, uv, sign, names in (
        (
            31,
            CONTROLS,
            photo31,
            -1,
            ("balanceStop", "stem", "slidingPinion", "windingPinion"),
        ),
        (34, CONTROLS, photo34, -1, ("balanceStop", "settingLever")),
        (42, model, photo42, 1, ("yoke", "yokeSpring", "settingLever", "stem")),
    ):
        camera = fit(xyz, uv, sign)
        rms = np.sqrt(np.mean(np.sum((camera(xyz) - uv) ** 2, axis=1)))
        indices = np.arange(len(uv))
        others = [fit(xyz[indices != i], uv[indices != i], sign) for i in indices]
        if number in EDGE:
            stop_landmarks(scene, number, [camera, *others])
            if args.photos:
                edge_errors(
                    scene, number, camera, args.photos / f"img-{number + 17:03}.jpg"
                )
        for name in names:
            (row,) = [
                r
                for r in rows
                if int(r["photo"]) == number and r["related_group"] == name
            ]
            target = np.array([float(row["x"]), float(row["y"]), 0])
            miss = footprint(scene, name, camera, target)
            values = [footprint(scene, name, other, target) for other in others]
            print(number, name, *np.round([rms, miss, min(values), max(values)], 2))


if __name__ == "__main__":
    main()
