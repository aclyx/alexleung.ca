"""Register loose 3861 parts to marked points on the offline 800 px PDF images.

Run at repository root. These are correspondence and model fit checks. The plane
of the balance pivot end is different from the plane of the cock feet.
"""

import csv
from pathlib import Path

import numpy as np
import trimesh

from assembly import MODEL
from balance_setting import CANDIDATES
from bank_registration import affine
from chrono_bridge import axis, body, distance, flat_face, solids
from shapely.geometry import Point, Polygon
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


def intersections(scene, group, point):
    """Z intercepts along a proposed release line, using all solids."""
    values = []
    for m in solids(scene, group):
        if (point < m.bounds[0, :2]).any() or (point > m.bounds[1, :2]).any():
            continue
        a, b, c = m.triangles[:, :, :2].transpose(1, 0, 2) - point

        def cross(u, v):
            return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

        weights = np.c_[cross(b, c), cross(c, a), cross(a, b)]
        area = weights.sum(axis=1)
        valid = np.abs(area) > 1e-12
        bary = weights[valid] / area[valid, None]
        z = (m.triangles[valid, :, 2] * bary).sum(axis=1)
        values.extend(z[(bary >= -1e-8).all(axis=1)])
    return np.unique(np.round(values, 5))


def check_cock(scene, fixing, pivots):
    # The two pins and screw bore share a local plane. Hold the far pin
    # out of each fit. Use the original DTK pixels here, unlike the 800
    # px PDF picks in inspect(). Flip handedness after removal.
    near, far = sorted(pivots, key=lambda m: -m.bounds[1, 0])
    post = far.bounds.mean(0)[:2]
    pin = near.bounds.mean(0)[:2]
    old = [-7.37, 10.24]
    with Path(__file__).with_name("well-registration.csv").open() as stream:
        frames = {int(r["image"]): r for r in csv.DictReader(stream)}
    checks = []
    for view in (22, 23, 46):
        a, b, c = (
            [(643, 74), (566, 52), (801, 95)] if view == 22 else CANDIDATES[view][2:]
        )
        errors = pair_fit([fixing, pin], [a, b], [old, post], [c, c], view != 22)
        print(view, "screw and near pin, far miss before/after px", errors.round(2))
        assert errors[1] < errors[0], (view, errors)
        if view == 22:
            continue
        # Sensitivity to scale and orientation. Register the six axes
        # independently, then compare the socket vector from the screw.
        row = frames[view]
        names = ("center", "fourth", "intermediate", "balance", "escape", "fork")
        fit = affine(
            [axis(scene, name) for name in names],
            np.array([row[name].split() for name in names], dtype=float),
        )
        predicted = (np.array([old, post]) - fixing) @ fit[:2]
        diff = np.linalg.norm(predicted - np.subtract(c, a), axis=1)
        print(view, "six-axis screw-relative errors px", diff.round(2))
        checks.append(diff)

    # DTK 23 alone favours the earlier six-axis estimate. Keep both
    # residuals and require the joint fit to improve across the two views.
    before, after = np.linalg.norm(checks, axis=0)
    assert after < before, (before, after)

    # A through ray alone cannot detect an eccentric or oversized hole.
    # Check the actual receiver at the landing and the entire inserted pin.
    (land,) = [
        m for m in solids(scene, "plate", "silver") if abs(m.bounds[1, 2] - 0.96) < 1e-6
    ]
    (heel,) = [
        m
        for m in solids(scene, "balanceCock", "brushed")
        if abs(m.bounds[0, 2] - 0.96) < 1e-6
    ]
    openings = flat_face(land, True).interiors
    bore = min((Polygon(h) for h in openings), key=lambda h: h.distance(Point(post)))
    assert bore.centroid.distance(Point(post)) < 0.001
    backing = flat_face(heel, False)
    assert backing.contains(bore)
    gap = distance(body(far), body(land))
    assert 0.04 < gap < 0.06, gap
    print(
        "Far pin, landing gap and heel margin",
        round(gap, 6),
        round(backing.boundary.distance(Point(post)), 6),
    )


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

    pins = [
        m
        for m in solids(scene, "balanceCock", "steel")
        if abs(m.bounds[0, 2] - 0.334) < 1e-5
    ]
    assert len(pins) == 2
    check_cock(scene, fix["Balance cock screw"], pins)
    feet = [m.bounds.mean(0)[:2] for m in pins]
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
    bridge = list(solids(scene, "bridge"))
    (plug,) = [
        m for m in bridge
        if abs(m.bounds[1, 2] - 2.149) < 1e-5
        and np.linalg.norm(m.bounds.mean(0)[:2] - [-12.07, 1.7]) < 0.01
    ]
    # The candidate is a single turned solid with a narrower lower
    # portion, not a second actuator below the old disc.
    assert abs(plug.bounds[0, 2] - 1.056) < 1e-5
    center = plug.bounds.mean(0)[:2]
    radius = np.linalg.norm(plug.vertices[:, :2] - center, axis=1)
    assert abs(radius.max() - 0.642) < 1e-5
    assert abs(radius[plug.vertices[:, 2] < 1.75].max() - 0.581) < 1e-5
    # Explicitly check inside the bridge group. Whole-group assembly
    # tests cannot detect the old insert cutting into its own seat.
    receiver = body(trimesh.util.concatenate([m for m in bridge if m is not plug]))
    insert = body(plug)
    gap = distance(receiver, insert)
    print("Candidate insert to bridge shoulder", gap)
    assert 0.005 < gap < 0.007
    for offset in (
        [0, 0, -0.012], [0.022, 0, 0], [-0.022, 0, 0], [0, 0.022, 0], [0, -0.022, 0]
    ):
        insert.setTranslation(np.asarray(offset, dtype=float))
        assert distance(receiver, insert) <= 0, offset
    # A projected match does not imply a through path. Report actual
    # obstructions instead of treating the insert as a working control.
    for group in ("plate", "dialPlate", "settingLever"):
        print("Candidate centre line through", group, intersections(scene, group, center))
    print("Offset from lever axis", np.linalg.norm(center - axis(scene, "settingLever")))
    x, y = center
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
