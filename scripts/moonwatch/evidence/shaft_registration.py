"""DTK 4, 6, 26, 29, 30 and 33 at PDF resolution. Run from repository root.

Pass the directory from pdfimages -j PRINT.pdf DIR/img. Optionally append
an earlier GLB to replay the same measurements before the change. Loose
parts have separate cameras. Pixel widths use bilinear edges on raster
masks. All length conversions depend on the GLB rim radii.
"""

import sys
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from barrel_edge import unit
from chrono_bridge import axis, solids
from fork_projection import score
from PIL import Image
from power_path import radii, teeth
from return_evidence import fit
from scipy.ndimage import binary_fill_holes, label
from scipy.optimize import least_squares
from train_photo import PRINT, basis, raster, rim, sample

FRAMES = {
    4: (15, "299ee588570acc0498622f5e798be6ec2ea805eb420ba3c418a792bc013ba2c3"),
    6: (20, "7a0525a133f9d29b382b23a82bb2427443473f58a88801ca3a1a4d34c8a44b89"),
    26: (43, "ef6287bb2b99da3182d3d77933740165ba115483821bad919dfd552ba1b82f0d"),
    29: (46, "66d7380c00455dfb5d4e254278bee76f2d0a2c8a005928bc2e23dcd9a0fe7eca"),
    30: (47, "849e7214a42e78740affdfe200b1dad10ec07a15982033e9cd2d761b934c2857"),
    33: PRINT[33],
}


def photos(directory):
    for frame, (number, digest) in FRAMES.items():
        path = directory / f"img-{number:03d}.jpg"
        assert sha256(path.read_bytes()).hexdigest() == digest
        yield frame, np.asarray(Image.open(path).convert("L"))


def installed():
    # DTK 4 with cannon pinion, DTK 6 after removal. Transfer its apparent
    # end using the fixed stones, bores and screw centers, leaving out two
    # controls at a time. The center staff does not enter the registration.
    base = np.array(
        [
            [304, 298],
            [271, 234],
            [438, 155],
            [307, 171],
            [401, 112],
            [597, 212],
            [391, 446],
            [323, 421],
            [214, 512],
            [476, 266],
            [501, 502],
            [545, 541],
        ]
    )
    bare = np.array(
        [
            [305, 298],
            [271, 232],
            [437, 151],
            [309, 167],
            [402, 110],
            [594, 212],
            [392, 449],
            [322, 423],
            [214, 515],
            [475, 266],
            [497, 504],
            [543, 546],
        ]
    )
    for method in ("similarity", "affine"):
        delta = fit(base, bare, base, method) - bare
        gaps = []
        for keep in combinations(range(len(base)), len(base) - 2):
            ids = list(keep)
            tip = fit(base[ids], bare[ids], np.array([[401, 274]]), method)[0]
            gaps.append(281 - tip[1])
        print(
            "4 to 6",
            method,
            "RMS and tip shift in px",
            np.round([np.sqrt(np.mean((delta**2).sum(1))), min(gaps), max(gaps)], 2),
        )


def seat(image, x, y):
    # The bright aperture may be occluded by the sidewalls. Compare
    # equivalent projected radii, without assuming a face-on photograph.
    rows = []
    patch = image[y - 16 : y + 17, x - 16 : x + 17]
    for cut in (115, 125, 135):
        dark, _ = label(patch < cut)
        ring = dark == dark[16, 10]
        filled = binary_fill_holes(ring)
        holes, _ = label(filled & ~ring)
        assert holes[16, 16] and dark[16, 10]
        pupil = holes == holes[16, 16]
        rows.append(np.sqrt(pupil.sum() / filled.sum()))
    return np.array(rows)


def project_rim(wheel, gray, guess, cut):
    p = rim(gray, guess, cut)
    radius = radii(wheel, np.zeros(2)).max()
    scale = p[2] / radius
    tilt = p[3] / p[2]
    tilt -= 0.5 * wheel.extents[2] * np.sqrt(1 - tilt**2) / radius
    return p, scale, tilt, scale * np.sqrt(1 - tilt**2)


def drive_face(gray, wheel, split):
    # Use the outer rim for the camera, then locate the opening on the
    # raised hub. Exclude rays that run along the slit or into a shadow.
    if split:
        guess, seed, radius, thresholds = (
            [594, 222, 173, 159, -3],
            [594, 203],
            8,
            (75, 85, 95),
        )
    else:
        guess, seed, radius, thresholds = (
            [192, 227, 167, 157, 0],
            [189, 207],
            12,
            (115, 125, 135),
        )
    directions = unit(np.arange(360))
    distances = np.arange(0.42, 1.42, 0.01) * radius
    lines = sample(gray, seed + directions[:, None] * distances[None, :, None])
    for level in thresholds:
        inside = lines < level
        keep = inside[:, 0] & ~inside[:, -1]
        assert keep.sum() > 240
        edges = directions[keep] * distances[np.argmax(~inside[keep], axis=1), None]

        def residual(q, edges=edges):
            return np.linalg.norm(edges - q[:2], axis=1) - q[2]

        circle = least_squares(residual, [0, 0, radius], loss="soft_l1").x
        for cut in (150, 185, 220):
            p, _, _, axial = project_rim(wheel, gray, guess, cut)
            across, along = (seed + circle[:2] - p[:2]) @ basis(p[4]).T
            assert abs(across) < 2.5
            yield cut, level, p, seed + circle[:2], -along / axial, axial


def exposed(gray, scene, name, cut):
    # Preserve the rim-only cameras and rolls of train_photo.py. Width
    # masks and axial endpoints do not enter the fit. At the third wheel
    # the upper pivot is hidden behind the rim in the fitted projection.
    n, guess, roll = {
        "center": (80, [503, 114, 124, 26, 41], 52),
        "third": (75, [703, 135, 108, 49, 54], 41),
        "fourth": (60, [575, 349, 97, 40, 55], 38),
    }[name]
    wheel = teeth(scene, name, n)
    p, scale, tilt, axial = project_rim(wheel, gray, guess, cut)
    camera = np.vstack(
        [basis(roll).T @ np.diag([scale, tilt * scale]), [0, -axial]]
    ) @ basis(p[4])
    mesh = trimesh.util.concatenate(list(solids(scene, name)))
    local = mesh.vertices - np.r_[axis(scene, name), wheel.bounds[:, 2].mean()]
    mask = raster(gray, (local @ camera + p[:2])[mesh.faces])
    labels, _ = label(gray < cut)
    i, j = np.rint(p[:2]).astype(int)
    assert labels[j, i]
    target = labels == labels[j, i]
    y, x = np.indices(gray.shape)
    t, s = ((np.dstack([x, y]) - p[:2]) @ basis(p[4]).T).transpose(2, 0, 1)
    lane = abs(t) < (12 if name == "center" else 6)
    ends = np.array(
        [np.percentile(-s[q & lane], [0.03, 99.97]) for q in (target, mask)]
    )
    return p, scale, tilt, ends, mask, target, t, -s


def compare(scene, frames):
    def foot(name):
        return min(m.bounds[0, 2] for m in solids(scene, name))

    print("Center recess from cannon", round(foot("center") - foot("cannon"), 3))
    drive = teeth(scene, "drive", 80)
    extents = [m.bounds[:, 2] for m in solids(scene, "drive")]
    web = drive.bounds[:, 2].mean()
    for split in (False, True):
        height = web - np.min(extents) if split else np.max(extents) - web
        samples = list(drive_face(frames[26], drive, split))
        reach = np.array([v[4] for v in samples])
        errors = [abs(z - height) * rate for *_, z, rate in samples]
        print(
            "26",
            "split" if split else "cap",
            "estimated reach, GLB, projected errors",
            np.round([reach.min(), reach.max(), height, min(errors), max(errors)], 3),
        )
    for name in ("center", "third", "fourth"):
        for cut in (150, 185, 220):
            p, scale, tilt, ends, mask, target, t, s = exposed(
                frames[33], scene, name, cut
            )
            print(
                "33",
                name,
                cut,
                "px/mm, cos tilt, photo and GLB endpoints",
                round(scale, 2),
                round(tilt, 3),
                ends.round(2).ravel(),
            )
            if name == "fourth":
                points = np.arange(-35, 35, 0.1)
                at = p[:2] + np.c_[points, np.full_like(points, -54)] @ basis(p[4])
                widths = [
                    round(float(np.ptp(points[sample(q, at) > 0.5]) + 0.1), 1)
                    for q in (target, mask)
                ]
                print("width +54 px, photo and GLB", widths)
                lane = (abs(t) < 22) & (s > 42) & (s < 126)
                print("fourth shaft IoU", score(target & lane, mask & lane))


if __name__ == "__main__":
    frames = dict(photos(Path(sys.argv[1])))
    installed()
    for frame, x, y in [(29, 318, 232), (30, 471, 175)]:
        print(frame, "apparent opening / stone", seat(frames[frame], x, y).round(3))
    for path in [*sys.argv[2:], MODEL]:
        print(path)
        compare(trimesh.load_scene(path, process=False), frames)
