"""Independent DTK 0/1 picks and installed fit of the dial blade and spacer.

Run at repository root, optionally passing a raw GLB for a negative control.
The 800 px JPEGs are two views of the same service. The loose blade uses
its own scale. Area ratios and pixel residuals test projections only.
"""

import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from chrono_bridge import MODEL, axis, body, distance, solids

# Native DTK 0 and 1. Fit the three screw centers and the central port.
# Hold out the window, service ports, and the large screw beside the spacer.
FIXINGS = [
    [[336, 62], [217, 324], [518, 113], [393, 294]],
    [[106, 160], [237, 391], [244, 76], [313, 245]],
]
PORTS = [
    [[282, 172], [253, 239], [293, 301]],
    [[155, 254], [190, 313], [264, 319]],
]
WINDOW = [
    [
        [302, 126],
        [303, 116],
        [323, 88],
        [332, 84],
        [344, 84],
        [356, 79],
        [366, 80],
        [381, 88],
        [412, 105],
        [433, 117],
        [441, 125],
        [442, 134],
        [438, 149],
        [430, 162],
        [423, 168],
        [411, 170],
        [397, 169],
        [346, 159],
        [318, 143],
        [305, 134],
    ],
    [
        [119, 183],
        [122, 173],
        [128, 164],
        [133, 156],
        [137, 153],
        [201, 132],
        [215, 131],
        [225, 135],
        [233, 146],
        [233, 156],
        [228, 166],
        [217, 176],
        [182, 204],
        [143, 218],
        [133, 217],
        [127, 213],
        [123, 201],
    ],
]
# DTK 1. The pierced heel and toe define a similarity. Compare the
# intermediate arc and the short tab against both sides of the strip.
LOOSE = [
    [440, 144],
    [497, 83],
    [510, 74],
    [524, 72],
    [539, 77],
    [549, 89],
    [551, 103],
    [546, 139],
    [547, 166],
    [553, 195],
    [567, 229],
    [584, 254],
    [602, 275],
    [626, 292],
    [652, 307],
    [681, 319],
    [726, 328],
    [753, 356],
    [750, 365],
    [725, 366],
    [715, 361],
    [700, 339],
    [694, 334],
    [665, 326],
    [630, 310],
    [600, 289],
    [575, 263],
    [555, 232],
    [541, 198],
    [534, 169],
    [530, 145],
    [520, 136],
    [507, 135],
    [477, 145],
    [459, 157],
    [447, 157],
]


def outline(mesh):
    triangles = [Polygon(t) for t in mesh.triangles[:, :, :2]]
    return unary_union([t for t in triangles if t.area > 1e-9])


def through(poly):
    return [Polygon(r) for r in poly.interiors if Polygon(r).area > 0.005]


def center(poly):
    return np.array(poly.centroid.coords[0])


def nearest(holes, xy):
    return min(holes, key=lambda h: np.linalg.norm(xy - center(h)))


def spacer(scene):
    (deck,) = (m for m in solids(scene, "dialSupport", "silver") if m.extents[0] > 10)
    holes = through(outline(deck))
    assert len(holes) == 8
    axes = np.array([axis(scene, n) for n in ("intermediate", "fourth", "third")])
    ports = [nearest(holes, xy) for xy in axes]
    window = max(holes, key=lambda h: h.area)
    controls = np.array(
        [
            center(nearest(holes, np.array(pt)))
            for pt in [(6, 8), (6, -4), (-2, 9), (0, 0)]
        ]
    )
    design = np.c_[controls, np.ones(4)]
    for i, pixels in enumerate(FIXINGS):
        fit = np.linalg.lstsq(design, pixels, rcond=None)[0]
        prediction = np.c_[list(map(center, ports)), np.ones(3)] @ fit
        errors = np.linalg.norm(prediction - PORTS[i], axis=1)
        observed = Polygon(WINDOW[i])
        projected = Polygon(
            np.c_[window.exterior.coords, np.ones(len(window.exterior.coords))] @ fit
        )
        ratio = projected.area / observed.area
        overlap = projected.intersection(observed).area / projected.union(observed).area
        print(
            f"DTK {i} window area x{ratio:.4f}, IoU {overlap:.4f}, port errors px",
            errors.round(2),
        )
        assert ratio < (1.25, 1.40)[i] and overlap > 0.69
        assert np.all(errors < ([25, 16, 8], [18, 12, 9])[i])
        if i == 0:
            installed = fit
    for port, xy, radius in zip(ports, axes, [0.45, 0.633, 0.62], strict=True):
        # Require the whole setting to be visible, including between vertices.
        assert port.contains(Point(xy)) and port.exterior.distance(Point(xy)) > radius
        assert 0.73 < np.sqrt(port.area / np.pi) < 0.78
    return installed


def check(scene):
    fit = spacer(scene)
    assert "dialBlade" in scene.graph.nodes, "Missing curved blade and fixing"
    (blade,) = solids(scene, "dialBlade", "brushed")
    face = outline(blade)
    (eye,) = through(face)
    pivot = center(eye)
    miss = np.linalg.norm(np.r_[pivot, 1] @ fit - [573, 190])
    assert miss < 6 and 0.37 < np.sqrt(eye.area / np.pi) < 0.39, miss
    edge = np.asarray(face.exterior.coords) - pivot
    far = edge[np.argmax(np.linalg.norm(edge, axis=1))]
    u = complex(*far)
    assert 8.1 < abs(u) < 8.7
    transformed = (edge[:, 0] + 1j * edge[:, 1]) * complex(231, 260) / u
    projection = Polygon(np.c_[transformed.real, transformed.imag] + [522, 100])
    target = Polygon(LOOSE)
    iou = projection.intersection(target).area / projection.union(target).area
    print(f"DTK 0 screw miss {miss:.2f} px, DTK 1 blade outline IoU {iou:.4f}")
    assert iou > 0.68
    # Two flats above a darker floor. The heel, shaft, plate socket and
    # screw are different solids. A disc over a blind web fails here.
    flats = list(solids(scene, "dialBlade", "polish"))
    assert len(flats) == 2
    (floor,) = solids(scene, "dialBlade", "dark")
    assert all(0.081 < floor.bounds[0, 2] - m.bounds[0, 2] < 0.083 for m in flats)
    steel = list(solids(scene, "dialBlade", "steel"))
    (shaft,) = (m for m in steel if m.bounds[0, 2] < -3.06 and m.bounds[1, 2] > -2.5)
    pilots = [m for m in steel if m.bounds[1, 2] > -2.05]
    assert len(pilots) == 1, "expected one stepped screw tip in the mainplate"
    (pilot,) = pilots
    (thread,) = (m for m in steel if -3 < m.bounds[0, 2] < -2.8)
    for piece, radius in [(shaft, 0.277), (pilot, 0.218), (thread, 0.347)]:
        outer = np.linalg.norm(piece.vertices[:, :2] - pivot, axis=1).max()
        assert abs(outer - radius) < 2e-6
        assert np.linalg.norm(piece.bounds.mean(0)[:2] - pivot) < 2e-6
    assert distance(body(pilot), body(shaft)) <= 0
    assert distance(body(thread), body(shaft)) <= 0
    assert shaft.bounds[1, 2] - pilot.bounds[0, 2] > 0.02
    assert pilot.bounds[1, 2] - shaft.bounds[1, 2] > 0.41
    (seat,) = (
        m
        for m in solids(scene, "dialPlate", "steel")
        if np.linalg.norm(m.bounds.mean(0)[:2] - pivot) < 0.001
    )
    (opening,) = through(outline(seat))
    assert eye.contains(opening) and opening.contains(outline(shaft))
    assert pilot.bounds[1, 2] - seat.bounds[0, 2] > 1.12
    # 007 carries the exposed receiver. Only the narrower end reaches a
    # blind pocket in 001. A full-size extension fails at its mouth.
    plates = [m for m in solids(scene, "plate") if m.extents[0] > 22]
    (skin,) = (m for m in plates if m.bounds[0, 2] < -2.0)
    (deck,) = (m for m in plates if -1.88 < m.bounds[0, 2] < -1.85)
    side = distance(body(pilot), body(skin))
    end = distance(body(pilot), body(deck))
    print("Pilot to socket wall and floor", side, end)
    assert 0.018 < side < 0.023 and 0.0129 < end < 0.0131
    for x, y in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        offset = pilot.copy().apply_translation([x * 0.03, y * 0.03, 0])
        assert distance(body(offset), body(skin)) <= 0, "open socket wall"
    offset = pilot.copy().apply_translation([0, 0, 0.016])
    assert distance(body(offset), body(deck)) <= 0, "through socket"
    part = body(trimesh.util.concatenate(list(solids(scene, "dialBlade"))))
    for name, lo, hi in [
        ("dialPlate", 0.0029, 0.0031),
        ("plate", 0.0129, 0.0131),
        ("dialSupport", 0.0119, 0.0121),
        ("subplate", 0.0339, 0.0341),
    ]:
        # Only local surfaces can attain these small distances.
        pieces = [m for m in solids(scene, name) if m.bounds[0, 2] < -1.85]
        gap = distance(part, body(trimesh.util.concatenate(pieces)))
        print("Blade assembly to", name, round(gap, 6))
        assert lo < gap < hi, (name, gap)


if __name__ == "__main__":
    check(
        trimesh.load_scene(
            Path(sys.argv[1]) if len(sys.argv) > 1 else MODEL, process=False
        )
    )
