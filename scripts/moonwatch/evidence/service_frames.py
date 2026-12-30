"""Recheck the exposed train, controls, dial and tooth periods independently.

Run without arguments to repeat landmark tests. Optionally supply the folder
from pdfimages -j "$AUDIT" /path/to/folder/ref to resample the 891 x 501
screenshots embedded in the 26-page audit. No sources are downloaded.
"""

from argparse import ArgumentParser
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from keyless_registration import fit
from minute_reach import views
from PIL import Image
from scipy.ndimage import map_coordinates


def periods(folder):
    # page 18, including the two competing centres on the compound wheel.
    rings = [
        (40, "034", 401, 281, 63, 56, 12, 37),
        (12, "059 rim", 164, 286, 100, 94, 23, 52),
        (12, "078", 320, 387, 40, 39, 8, 22),
        (12, "079", 287, 324, 40, 39, 8, 22),
        (12, "059 pinion", 164, 287, 27, 25, 8, 20),
        (12, "059 pinion", 164, 289, 27, 25, 8, 20),
        (36, "023", 415, 254, 89, 81, 35, 90),
        (40, "026", 284, 194, 115, 101, 110, 195),
    ]
    t = np.arange(1440) * (np.pi / 720)
    band = np.linspace(0.90, 1.04, 35)[:, None]
    for index, name, x, y, a, b, low, high in rings:
        photo = Image.open(folder / f"ref-{index:03}.jpg")
        assert photo.size == (891, 501)
        grey = np.array(photo.convert("L"), float)
        votes = Counter()
        for i, j, k in product((-1, 0, 1), repeat=3):
            rows = y + j + (1 + k * 0.02) * b * band * np.sin(t)
            cols = x + i + a * band * np.cos(t)
            data = map_coordinates(grey, [rows, cols], order=1)
            power = np.mean(abs(np.fft.rfft(data)) ** 2, axis=0)
            votes[int(np.argmax(power[low : high + 1])) + low] += 1
        print(name, (x, y), votes.most_common(4))
        if name == "034":
            assert votes[20] == 27, "unexpected transfer rotation or crop"


def register(scene, names, picks, sign):
    """Use first two axes for similarity and add the third for affine."""
    points = np.array([axis(scene, name) for name in names])
    target = np.array(picks, float)
    similar = fit(points[:2], target[:2], sign)(points)
    design = np.c_[points, np.ones(len(points))]
    affine = design @ np.linalg.solve(design[:3], target[:3])
    for i, label in enumerate(names[3:], 3):
        errors = np.linalg.norm([similar[i] - target[i], affine[i] - target[i]], axis=1)
        print(names[:3], "held out", label, "similarity / affine px", errors.round(2))


def hand_reach(scene):
    # Native .004 views from DIAL-FIT.md. Use the three register centres,
    # then measure the exposed points relative to the central hand boss.
    # Hold out the hand tips from the register fit. The minute tip
    # extrapolates the bright taper through printed-track overlap.
    registers = np.array([axis(scene, name) for name in ("second", "minutes", "hours")])
    for view, hour in zip(views, [(299, 411), (891, 776)], strict=True):
        centers = np.array(view.registers)
        linear = np.linalg.solve(np.c_[registers, np.ones(3)], centers)[:2]
        similar = fit(registers, centers, 1)
        scale = np.linalg.norm(np.diff(similar(np.eye(2)), axis=0)) / np.sqrt(2)
        theta = np.deg2rad(view.angle)
        minute = view.archived[0] * np.array([np.cos(theta), np.sin(theta)])
        for name, ray in (("hour", np.subtract(hour, view.hub)), ("minute", minute)):
            radius = max(
                np.linalg.norm(m.vertices[:, :2], axis=1).max()
                for m in solids(scene, name)
            )
            for method, projection in (
                ("similarity", np.eye(2) * scale),
                ("affine", linear),
            ):
                error = np.linalg.norm(np.linalg.solve(projection.T, ray)) - radius
                print(view.file, name, method, "apparent minus mesh mm", error.round(3))

    # Oblique .004 views from reverse_panda.py, with and without the
    # observed hand-to-dial centre offset. Same images for both trials.
    for time, left, right, six, cap, point in (
        (85, (292, 217), (541, 290), (371, 374), (409, 241), (688, 162)),
        (86, (325, 200), (518, 292), (369, 339), (417, 235), (650, 211)),
        (91, (282, 221), (454, 243), (354, 323), (359, 229), (524, 129)),
        (101, (415, 302), (498, 178), (524, 279), (455, 232), (467, 85)),
    ):
        mid = np.mean([left, right], axis=0)
        proj = np.column_stack([right - mid, six - mid]) / 93.7
        reach = [
            np.linalg.norm(np.linalg.solve(proj, np.subtract(point, origin)))
            for origin in (cap, mid)
        ]
        print("Xbiao", time, "minute via cap / register midpoint", np.round(reach, 2))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path, nargs="?")
    args = parser.parse_args()
    model = trimesh.load_scene(MODEL, process=False)
    register(
        model,
        ["fourth", "escape", "balance", "intermediate"],
        [(428, 187), (552, 359), (652, 373), (452, 296)],
        -1,
    )
    register(
        model,
        ["settingGear", "motion", "yoke", "settingIdler"],
        [(320, 383), (164, 280), (420, 179), (287, 321)],
        1,
    )
    # Fresh rear picks, uncased then upright, from CHRONOGRAPH-AUDIT.md.
    # Test the transfer jewel and brake without using either as a control.
    for marks in (
        [(608, 541), (489, 541), (600, 684), (550, 510), (607, 628)],
        [(800, 978), (628, 978), (790, 1203), (715, 930), (800, 1111)],
    ):
        register(model, ["runner", "counter", "cam", "transfer", "brake"], marks, -1)
    hand_reach(model)
    if args.frames:
        periods(args.frames)
