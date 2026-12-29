"""Register loose 3861 parts to marked points on the offline 800 px PDF images.

Run at repository root. Correspondence checks only. In particular the plane
of the balance pivot end is different from the plane of the cock feet.
"""

import numpy as np
import trimesh

from assembly import MODEL
from bank_registration import affine
from chrono_bridge import axis, solids
from well_registration import movement_nodes


def pair_fit(controls, photo, tests, measured, reverse):
    # Fix scale and orientation at two known landmarks. Handedness changes
    # on turning the part over. Neither test mark enters this camera.
    def point(xy):
        return complex(xy[0], (-1 if reverse else 1) * xy[1])

    a, b = map(point, controls)
    u, v = [complex(*xy) for xy in photo]
    projected = [u + (point(xy) - a) * (v - u) / (b - a) for xy in tests]
    return np.abs(projected - np.array([complex(*xy) for xy in measured]))


def inspect(scene):
    fix = {
        f["title"]: [f["x"], f["y"]]
        for n in movement_nodes(MODEL)
        for f in n.get("extras", {}).get("fittings", [])
    }
    pillars = [fix[k + " escapement bridge screw"] for k in ("Lower", "Upper")]
    pivots = [axis(scene, k) for k in ("escape", "fork")]
    for view, posts, seats in (
        (23, [(430, 405), (503, 549)], [(408, 473), (444, 510)]),
        (24, [(549, 177), (184, 287)], [(394, 108), (296, 173)]),
    ):
        errors = pair_fit(pillars, posts, pivots, seats, True)
        print(view, "escape and fork bearing misses", errors.round(2))
        assert errors.max() < 16
        assert pair_fit(pillars, posts, pivots, seats[::-1], True).min() > 40

    feet = [
        m.bounds.mean(0)[:2]
        for m in solids(scene, "balanceCock", "steel")
        if abs(m.bounds[0, 2] - 0.334) < 1e-5
    ]
    assert len(feet) == 2
    errors = pair_fit(
        [axis(scene, "balance"), fix["Balance cock screw"]],
        [(308, 204), (476, 57)],
        sorted(feet, key=lambda p: -p[0]),
        [(423, 38), (591, 67)],
        False,
    )
    print(22, "near and far foot misses", errors.round(2))

    # Register both faces of the train bridge. Hold out the putative
    # release opening and the winding wheel, including on the reverse.
    control = [
        axis(scene, k) for k in ("center", "third", "fourth", "arbor", "transfer")
    ]
    screws = [
        fix[k]
        for k in (
            "Train bridge rim screw",
            "Inner bridge screw",
            "Outer ledge fixing",
            "Outer bridge screw",
        )
    ]
    (plug,) = [
        m
        for m in solids(scene, "bridge", "steel")
        if abs(m.bounds[0, 2] - 1.734) < 1e-5 and abs(m.bounds[1, 2] - 2.149) < 1e-5
    ]
    # Use extremal coordinates on the circular wall to fit its centre.
    v = plug.vertices[:, :2]
    x, y, _ = np.linalg.lstsq(
        np.c_[2 * v, np.ones(len(v))], (v * v).sum(axis=1), rcond=None
    )[0]
    for view, bearings, holes, candidate in (
        (
            28,
            [(402, 286), (301, 309), (276, 386), (364, 141), (491, 270)],
            [(170, 144), (624, 246), (163, 461), (703, 262)],
            (649, 146),
        ),
        (
            29,
            [(402, 220), (319, 232), (294, 294), (374, 109), (475, 210)],
            [(220, 99), (581, 199), (192, 350), (642, 215)],
            (596, 126),
        ),
        (
            30,
            [(369, 222), (414, 166), (472, 174), (282, 148), (331, 272)],
            [(343, 25), (265, 352), (554, 124), (248, 414)],
            (181, 336),
        ),
    ):
        for n in (5, 9):
            cam = affine((control + screws)[:n], (bearings + holes)[:n])
            mark = np.r_[x, y, 1] @ cam
            print(
                view,
                n,
                "controls, release candidate",
                mark.round(1),
                "miss",
                round(np.linalg.norm(mark - candidate), 2),
            )
            if view == 30:
                pt = np.r_[axis(scene, "windingWheel"), 1] @ cam
                print(
                    "winding wheel centre",
                    pt.round(1),
                    "miss",
                    round(np.linalg.norm(pt - [243, 274]), 2),
                )


if __name__ == "__main__":
    inspect(trimesh.load_scene(MODEL, process=False))
