"""Check both edges of the loose stop and the legacy installed landmarks.

Run from the repo root. See KEYLESS-REVIEW.md for optional JPEG inputs.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from keyless_contact import pieces
from keyless_registration import blade_cuts, blade_edge, edge_samples, fit
from PIL import Image
from plate_registration import CONTROLS
from scipy.ndimage import label as label_components
from scipy.ndimage import map_coordinates
from stop_joint import current_controls
from support_service import FIXINGS, PLATE

# DTK 34 (800 px), then DTK 35 (1080 px). Columns 320,340,...,560
# informed the fit. Interleaved sections check interpolation.
INSTALLED = np.array(
    [
        [247.1324, 246.7885, 246.4038],
        [242.1176, 241.7647, 241.3725],
        [237.0282, 236.6538, 236.2692],
        [228.2182, 227.8431, 227.4510],
    ]
)
COLUMNS = np.arange(310, 571, 10)
LOOSE = np.array(
    [
        [435, 469],
        [425, 459],
        [417, 450],
        [408, 441],
        [399, 432],
        [390, 423],
        [381, 414],
        [372, 409],
        [363, 417],
        [353, 419],
        [344, 411],
        [336, 402],
        [328, 359],
        [320, 351],
        [312, 343],
        [304, 335],
        [296, 327],
        [288, 319],
        [280, 311],
        [272, 303],
        [264, 295],
        [256, 287],
        [248, 279],
        [238, 271],
        [229, 262],
        [219, 253],
        [209, 243],
    ]
)


# Hold out twelve sections of the installed end, referenced to the bright
# bend. The two intensity minima include the dark borders and shadows.
RIDGES = [14, 15, 15, 15, 16, 18, 18, 18, 18, 18, 16, 14]
# Loose high tongue, median widths on rows 500 through 537.
TONGUE = {100: 38, 120: 39, 135: 40, 150: 40, 165: 41, 180: 42}


def ridges(image, angle):
    a = np.radians(angle)
    along = np.array([np.cos(a), np.sin(a)])
    normal = along[::-1] * [-1, 1]
    widths = []
    for row in range(8, 20):
        line = [634, 391] + row * normal + np.arange(-14, 13)[:, None] * along
        level = map_coordinates(image, line.T[::-1], order=1)
        widths.append(14 + level[14:].argmin() - level[:15].argmin())
    return widths


# Last dark pixel below the far side of the pivot in DTK 35. Its
# identity is uncertain. Use it only for a conditional size comparison.
POST_CUTS = (100, 115, 125, 135, 145, 155, 165, 175, 185)
POST_ROWS = np.array([230, 230, 230, 231, 231, 231, 231, 232, 232])


def face_scales(image):
    # A circular flat projects as an ellipse in scaled orthography.
    # Use every grey cut that isolates the bright patch around the
    # central pixel from the rest of the lever in this local window.
    crop = image[140:190, 590:655]
    for level in range(int(crop[24, 31])):
        regions, _ = label_components(crop > level)
        y, x = np.where(regions == regions[24, 31])
        if x.min() == 0 or y.min() == 0 or x.max() == 64 or y.max() == 49:
            continue
        # The second moment of a filled ellipse about a principal
        # axis is one quarter of the squared perpendicular radius.
        major = 4 * np.sqrt(np.linalg.eigvalsh(np.cov([x, y], bias=True))[-1])
        yield level, x.mean() + 590, y.mean() + 140, major


def read(installed, loose):
    if installed:
        assert (
            sha256(installed.read_bytes()).hexdigest()
            == "a7ae98f1b7789d284365cb95868de8e2f23d2727a2487ca4c7dd6a12adacf69e"
        )
        image = (
            Image.open(installed)
            .convert("L")
            .resize((800, 640), Image.Resampling.BICUBIC)
        )
        np.testing.assert_allclose(
            edge_samples(np.asarray(image, float), 34), INSTALLED, atol=0.0001, rtol=0
        )
        full = np.asarray(Image.open(installed).convert("L"), float)
        np.testing.assert_array_equal(ridges(full, 24), RIDGES)
        for degrees in (21, 24, 27):
            print("DTK 34 ridge spacing", degrees, np.median(ridges(full, degrees)))
    if loose:
        assert (
            sha256(loose.read_bytes()).hexdigest()
            == "811cbfe8fc4c547f1142ddc1b95ea7beb6c256916e74b5e7a10cae9aaaa8c7ad"
        )
        image = np.asarray(Image.open(loose).convert("L"))
        rows = [
            205 + np.nonzero(image[205:240, 623:660] < level)[0].max()
            for level in POST_CUTS
        ]
        np.testing.assert_array_equal(rows, POST_ROWS)
        for x, row in zip(COLUMNS, LOOSE, strict=True):
            ys = np.flatnonzero(image[185:, x] < 155) + 185
            np.testing.assert_array_equal(ys[[0, -1]], row)
        for level, expected in TONGUE.items():
            widths = []
            for line in image[500:538, 230:320]:
                pixels = np.flatnonzero(line < level)
                widths.append(pixels[-1] - pixels[0] + 1)
            assert np.median(widths) == expected
        face = np.asarray(list(face_scales(image)))
        np.testing.assert_array_equal(face[:, 0], np.arange(126, 158))
        return face


def check(path, face=None):
    scene = trimesh.load_scene(path, process=False)
    (blank,) = [m for m in pieces(scene, "balanceStop") if m.extents[0] > 5]
    plate = np.array(PLATE[34][:7] + FIXINGS[34])
    errors = []
    camera = fit(current_controls(scene, path), plate, -1)
    for label, view in (("frozen", fit(CONTROLS, plate, -1)), ("current", camera)):
        upper = blade_edge(blank, view, 34)
        errors.append(np.abs(upper - INSTALLED).mean(axis=0))
        print(label, "DTK 34 mean absolute edge error", errors[-1].round(3))
    # Use the current plate fit from here on. Tie only the post
    # and the bend, leaving both long edges and the tab free to disagree.
    transfer = fit(
        np.array([[837, 295], [635, 391]]), np.array([[625, 170], [280, 500]]), 1
    )

    def loose_camera(points):
        return transfer(camera(points))

    # Grant the post any viewing direction. Under scaled orthography
    # no projected point can lie farther from the top centre than its
    # 3-D distance times the local scale. Include the broader boss too.
    post = [m for m in pieces(scene, "balanceStop") if m.extents[0] < 0.7]
    assert len(post) == 2
    vertices = np.vstack([m.vertices for m in post])
    origin = scene.graph["balanceStop"][0][:3, 3].copy()
    origin[2] = vertices[:, 2].max()
    reach = np.linalg.norm(vertices - origin, axis=1).max()
    scale = np.linalg.norm(np.diff(loose_camera(np.array([[0, 0], [1, 0]])), axis=0))
    # Reuse the registration landmark at (625, 170). For a deliberately
    # generous second bound grant a further five pixels of centre error.
    drop = POST_ROWS.min() - 170
    print(
        "DTK 35 post reach, scale, projected upper bound, observed drop,",
        "scale required with 5px allowance",
        reach, scale, reach * scale, drop, (drop - 5) / reach,
    )
    if face is not None:
        # Use only the flat at the top of the post, excluding its bevel.
        top = vertices[np.abs(vertices[:, 2] - origin[2]) < 1e-6]
        diameter = 2 * np.linalg.norm(top[:, :2] - origin[:2], axis=1).max()
        print("DTK 35 top cuts, centre x,y, major diameter (px)", len(face),
              face.min(axis=0), face.max(axis=0))
        print("Model flat diameter, max projection at local scale, min observed drop",
              diameter, reach * face[:, 3].max() / diameter, POST_ROWS.min() - face[:, 2].max())
    # Take the high edge alone. Including the quarter bend or the arm
    # would measure their lateral offset as extra width.
    (tip,) = [m for m in pieces(scene, "balanceStop") if m.bounds[1, 2] > 1]
    top = tip.vertices[tip.vertices[:, 2] > 1.65, :2]
    width = np.ptp(loose_camera(top)[:, 0])
    a = np.radians(24)
    installed = np.ptp(camera(top) @ [np.cos(a), np.sin(a)])
    print(
        "DTK 35 upper width, model and grey range",
        width,
        min(TONGUE.values()),
        max(TONGUE.values()),
    )
    print(
        "DTK 34 upper width and median internal ridge spacing",
        installed,
        np.median(RIDGES),
    )
    assert min(TONGUE.values()) <= width <= max(TONGUE.values())
    assert installed > np.median(RIDGES)

    sections = []
    for cuts in blade_cuts(blank, loose_camera, COLUMNS):
        # Take both extremes, including the tab even if it is separated
        # in this column. Exclude the short horn above the crop.
        blade = cuts[cuts.max(axis=1) >= 185]
        sections.append([max(185, blade.min()), blade.max()])
    residual = np.abs(sections - LOOSE)
    for label, rows in (("fit", residual[1::2]), ("interleaved", residual[::2])):
        print(
            label,
            "DTK 35 mean absolute edge errors and max",
            rows.mean(axis=0).round(3),
            round(rows.max(), 3),
        )
    # Regression bands at the two different image scales. Guard against
    # an isolated tab miss even when the whole-blade mean improves.
    assert np.max(errors) < 6, "installed upper edge"
    for rows in (residual[1::2], residual[::2]):
        assert np.all(rows.mean(axis=0) < 6) and rows.max() < 12, "loose blade or tab"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, nargs="?", default=MODEL)
    parser.add_argument("--dtk34", type=Path)
    parser.add_argument("--dtk35", type=Path)
    args = parser.parse_args()
    face = read(args.dtk34, args.dtk35)
    check(args.model, face)
