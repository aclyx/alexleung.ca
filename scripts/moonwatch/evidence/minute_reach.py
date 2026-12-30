"""Compare exported 091 against the two .004 photos linked in DIAL-FIT.md.

Run from the repository root. Optionally supply the directory containing
catalog.png (the native l2.png) and omega-monochrome-watches-04.jpg to
repeat the edge fits. The default uses archived image measurements in px.
"""

from argparse import ArgumentParser
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from PIL import Image
from scipy.ndimage import map_coordinates


@dataclass(frozen=True)
class View:
    file: str
    size: tuple
    hub: tuple
    angle: float  # clockwise from image +x, fit on the straight insert
    step: float  # native px per search grid unit
    registers: tuple
    ticks: tuple  # nearby unoccluded tick directions relative to blade
    taper: tuple  # readable axial interval in grid units
    cutoff: tuple  # three contrast thresholds
    archived: tuple  # metal point, tick ends, luminous transition in native px


views = (
    View(
        "catalog.png",
        (820, 1100),
        (409.5, 483.6),
        -41.37,
        1,
        ((316, 486), (503, 486), (410, 580)),
        (-2.15, 1.90),
        (185.5, 192.5),
        (70, 95, 120),
        (194.84, 202.55, 176.65),
    ),
    View(
        "omega-monochrome-watches-04.jpg",
        (2100, 2100),
        (1019.9, 998.4),
        -15.09,
        2.01,
        ((858, 929), (1197, 1092), (940, 1179)),
        (-1.27, 0.58),
        (191.5, 199.5),
        (20, 30, 40),
        (405.12, 424.01, 368.84),
    ),
)


def measure(view, folder):
    with Image.open(folder / view.file) as image:
        assert image.size == view.size, "Use the uncropped native image"
        grey = np.asarray(image.convert("L"), float)

    def sample(d, u=0, offset=0):
        a = np.deg2rad(view.angle + offset)
        x = view.hub[0] + view.step * (np.cos(a) * d - np.sin(a) * u)
        y = view.hub[1] + view.step * (np.sin(a) * d + np.cos(a) * u)
        return map_coordinates(grey, [y, x], order=1)

    d = np.arange(view.taper[0], view.taper[1] + 0.1, 0.2)
    u = np.arange(-8, 8, 0.02)
    profiles = sample(d[:, None], u)
    points = []
    for cutoff in view.cutoff:
        bright = profiles > cutoff
        assert bright.any(axis=1).all()
        left = u[bright.argmax(axis=1)]
        right = u[-1 - bright[:, ::-1].argmax(axis=1)]
        if view.file == "catalog.png":
            # Both edges visible up to the white mark hiding the point.
            residual = left - right
        else:
            # The positive edge merges with a tick. Establish the centre
            # before overlap, extrapolate only the unobstructed edge.
            clear = d < 193.4
            residual = left - ((left + right)[clear] / 2).mean()
        slope, intercept = np.polyfit(d, residual, 1)
        points.append(-intercept / slope)

    radial = np.arange(196, 214, 0.1)
    ends = []
    for angle in view.ticks:
        offsets = angle + np.arange(-5, 6) * 0.025
        peak = sample(radial[:, None], offset=offsets).max(axis=1)
        ends.extend(radial[peak > cutoff].max() for cutoff in (110, 145))
    # Mid-contrast on the insert centreline between lume and exposed metal.
    radial = np.arange(170, 190, 0.05)
    profile = sample(radial)
    level = (profile[:80].mean() + profile[-60:].mean()) / 2
    transition = radial[profile < level][0]
    picks = np.array([points[1], np.median(ends), transition]) * view.step
    print("Point sensitivity px", np.round(np.array(points) * view.step, 2))
    print("Resampled point, ticks, insert px", picks.round(2))
    np.testing.assert_allclose(picks, view.archived, atol=0.5, rtol=0)
    return picks


def check(scene, folder):
    center = axis(scene, "minute")
    unit = np.linalg.norm(axis(scene, "second") - axis(scene, "minutes")) / (2 * 93.7)
    reach = (
        np.array(
            [
                max(
                    np.linalg.norm(m.vertices[:, :2] - center, axis=1).max()
                    for m in solids(scene, "minute", material)
                )
                for material in ("rhodium", "lume")
            ]
        )
        / unit
    )
    print("GLB point and insert, catalogue units", reach.round(3))
    errors = []
    for view in views:
        print(view.file)
        point, outer, insert = measure(view, folder) if folder else view.archived
        # Printed radius in finishes.ts chapter(). The register estimate
        # uses only the three dial centres, independent of the tick ends.
        track = np.array([point, insert]) * 203.7 / outer
        left, right, six = np.array(view.registers)
        mid = (left + right) / 2
        matrix = np.column_stack([right - mid, six - mid]) / 93.7
        a = np.deg2rad(view.angle)
        vector = np.array([np.cos(a), np.sin(a)]) * point
        affine = np.linalg.norm(np.linalg.solve(matrix, vector))
        print(
            "Track point and insert, register point", track.round(2), round(affine, 2)
        )
        errors.extend([*(reach - track), reach[0] - affine])
    # The two scales differ by up to ~3.4 units. Allow that optical
    # spread plus half a unit for edge contrast and mesh bevel.
    print("GLB minus photo, catalogue units", np.round(errors, 2))
    assert max(abs(np.array(errors))) < 4, "091 reach outside both-view fit"


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("photos", type=Path, nargs="?")
    parser.add_argument("--model", type=Path, default=MODEL)
    args = parser.parse_args()
    check(trimesh.load_scene(args.model, process=False), args.photos)
