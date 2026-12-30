"""Compare loose dtK 3861 parts with the exported GLB. See HOUR-SWITCH.md.

Run hour_switch_fit.py DTK_DIRECTORY [PREVIOUS_GLB].
Use the assembly.py environment with Shapely 2, Pillow and SciPy.
The 800 px JPEGs are the embedded originals from the dtK PDF print.
Pixels start at the upper left. Coordinates refer to pixel edges.
"""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import shapely
import trimesh
from PIL import Image
from scipy.ndimage import binary_erosion, distance_transform_edt, label, map_coordinates

from chrono_bridge import MODEL, axis, solids
from dial_journals import pieces
from support_service import PLATE

# Pivot, captive screw and held-out estimate of the furthest tip.
INSTALLED = np.array([[166.8, 261.2], [165.0, 379.9], [186.0, 165.3]])
LOOSE = np.array([[288.0, 117.0], [387.0, 202.0], [224.0, 31.0]])


def source(directory, name, digest):
    path = directory / name
    assert sha256(path.read_bytes()).hexdigest() == digest, path
    return np.array(Image.open(path).convert("L"), dtype=float)


def frame(start, end):
    u = end - start
    return np.array([u, [-u[1], u[0]]])


def tip_errors(tip):
    # Only the two screw centers enter the fit in each photograph.
    for view, squeeze in ((INSTALLED, 0.9), (LOOSE, 0.85)):
        p, q, held_out = view / [1, squeeze]
        err = (p + tip @ frame(p, q) - held_out) * [1, squeeze]
        yield np.linalg.norm(err)


def plate_marks(scene):
    # These affine fits use only train and regulator seats. The exposed
    # rocker bore and spring seat do not enter any fit. DTK 46 shows the
    # opposite face, where the spring fixing is difficult to identify.
    marks = {
        37: ([[403, 305], [302, 300], [264, 232], [298, 163], [369, 140],
              [393, 99], [433, 141]], [[168, 242], [126, 209]]),
        45: (np.array(PLATE[45][:7]) / 1.35, [[181, 203], [146, 163]]),
        46: (np.array(PLATE[46][:7]) / 1.35, [[171, 378]]),
    }
    refs = ("center", "third", "fourth", "intermediate", "escape", "fork", "balance")
    anchors = np.array([np.r_[axis(scene, name), 1] for name in refs])
    return anchors, marks


def seat_errors(scene):
    anchors, marks = plate_marks(scene)
    held = np.array([np.r_[axis(scene, name), 1] for name in ("hourSwitch", "lockSpring")])
    for j, (observed, seats) in marks.items():
        errors = []
        for omitted in range(-1, len(anchors)):
            keep = np.arange(len(anchors)) != omitted
            camera = np.linalg.lstsq(anchors[keep], np.array(observed)[keep], rcond=None)[0]
            pred = held[:len(seats)] @ camera
            errors.append(np.linalg.norm(pred - seats, axis=1))
        print("dtK", j, "seat error, all / min / max with one omitted",
              np.round([errors[0], np.min(errors[1:], 0), np.max(errors[1:], 0)], 2))


def pin_ratio(image):
    # Cross-sections through the shaft in the oblique view. Divide by
    # the apparent distance between the yoke eye and the base of the pin.
    tip = np.array([509.0, 34.0])
    base = np.array([577.0, 86.0])
    along = frame(tip, base) / np.linalg.norm(base - tip)
    lines = np.stack(np.meshgrid(np.arange(15, 44, 2), np.arange(-28, 29, 0.1)), -1)
    points = tip + lines @ along - 0.5
    samples = map_coordinates(image, np.moveaxis(points, 2, 0)[::-1], order=1)
    span = np.linalg.norm(base - [419, 218])
    for threshold in (160, 180, 200, 220):
        print("dtK 8", threshold, np.median((samples < threshold).sum(0)) * 0.1 / span)


def overlap(mesh, photo):
    edge = mesh != binary_erosion(mesh)
    ref = photo != binary_erosion(photo)
    d = np.r_[distance_transform_edt(~ref)[edge], distance_transform_edt(~edge)[ref]]
    return 100 * (mesh & photo).sum() / (mesh | photo).sum(), *np.percentile(d, [50, 90])


def measure(path, image):
    scene = trimesh.load_scene(path, process=False)
    (pin,) = [m for m in solids(scene, "switchTail", "steel") if m.extents[2] > 5]
    center = pin.bounds.mean(0)[:2]
    radius = np.linalg.norm(pin.vertices[:, :2] - center, axis=1).max()
    print(path, "pin ratio", 2 * radius / np.linalg.norm(axis(scene, "switchTail") - center))

    seat_errors(scene)
    pivot = axis(scene, "hourSwitch")
    (head,) = [m for m in solids(scene, "hourSwitch", "silver") if m.extents[2] > 0.3]
    (web,) = [m for m in solids(scene, "hourSwitch", "brushed") if m.extents[0] > 3]
    basis = frame(pivot, head.bounds.mean(0)[:2])
    local = (web.vertices[:, :2] - pivot) @ np.linalg.inv(basis)
    left = local[local[:, 0] < 0]
    tip = left[np.argmax(np.linalg.norm(left, axis=1))]
    print("signed offset and reach", tip[1], np.linalg.norm(tip))
    print("dtK 2 and 3 tip errors in px", np.round(list(tip_errors(tip)), 2))

    # Project all moving metal, including the output screw. Leave out the
    # pivot screw which stays in the plate when the rocker is removed.
    moving = trimesh.util.concatenate(list(pieces(scene, "hourSwitch", False)))
    triangles = shapely.polygons(moving.triangles[:, :, :2])
    faces = triangles[shapely.area(triangles) > 1e-9]
    shape = shapely.union_all(faces, grid_size=1e-5).buffer(1e-5)
    assert shape.area > 0
    y, x = np.mgrid[:260, 115:460]
    pixels = np.stack([x + 0.5, y + 0.5], axis=-1)
    values = []
    for squeeze in (0.8, 0.85, 0.9, 0.95):
        p, q = LOOSE[:2] / [1, squeeze]
        coords = (pixels / [1, squeeze] - p) @ np.linalg.inv(frame(p, q))
        model = shapely.contains_xy(shape, *np.moveaxis(pivot + coords @ basis, -1, 0))
        for threshold in (160, 185, 206, 220):
            regions, _ = label(image < threshold, np.ones((3, 3)))
            assert regions[107, 270] != 0
            observed = regions[y, x] == regions[107, 270]
            values.append(overlap(model, observed))
    print("dtK 3, min/median/max of overlap %, median edge px and p90 edge px")
    print(np.round(np.quantile(values, [0, 0.5, 1], axis=0), 2))


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    rocker = source(
        directory, "img-014.jpg",
        "dc74bae2847c927b9f1f5e8ab3ce4a356096aa42016453b69258015adad482fb",
    )
    pin_ratio(source(
        directory, "img-022.jpg",
        "5d6e3151032c5e392bfcd00d8778c9dbd91077e8325661f9bc8784d8979a278e",
    ))
    for filename in [*sys.argv[2:], MODEL]:
        measure(filename, rocker)
