"""Axial contact order of 023, 026, 031 and 035 in the raw movement.

Run at repository root. Use --prior with the GLB from 570a002 for negative
controls. Fixed bearing axes, vertical thrust and parallel translated faces.
No material or friction properties enter this geometric test.
"""

import argparse
from pathlib import Path

import numpy as np
import shapely as sh
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from chrono_states import Surface
from gears import rotation
from recorder_faces import mounted, staff_at
from transfer_retention import closed


def group(scene, name, contact=None):
    return trimesh.util.concatenate(list(solids(scene, name, contact=contact)))


def vertical(a, b, limit):
    """First interference bracket on a known pair of facing lands."""
    moving, fixed = body(a), body(b)

    def clear(z):
        moving.setTranslation(np.array([0.0, 0.0, z]))
        return distance(moving, fixed) > 1e-8

    assert clear(0) and not clear(limit)
    lo = 0.0
    for _ in range(22):
        mid = (lo + limit) / 2
        if clear(mid):
            lo = mid
        else:
            limit = mid
    sign = np.sign(lo)
    assert clear(lo - sign * 1e-5) and not clear(lo + sign * 1e-5)
    return lo


def hand_bound(upper, lower):
    # Bound the separation through every relative hand angle by
    # enclosing each triangle in its full radial and axial intervals.
    def bands(m):
        xy = m.triangles[:, :, :2]
        return (
            sh.distance(sh.polygons(xy), sh.points(0, 0)),
            np.linalg.norm(xy, axis=2).max(1),
            m.triangles[:, :, 2].min(1),
            m.triangles[:, :, 2].max(1),
        )

    lo, hi, z, _ = bands(lower)
    result = np.inf
    for left, right, _, tip in zip(*bands(upper), strict=True):
        overlap = (lo <= right + 1e-7) & (hi >= left - 1e-7)
        result = min(result, np.min(z[overlap], initial=np.inf) - tip)
    return result


def axial(a, b, up, down):
    # Worst overlap over all corners of two independent axial intervals.
    return min(
        min(a[1] + i, b[1] + j) - max(a[0] + i, b[0] + j) for i in up for j in down
    )


def check(path, prior=False):
    scene = trimesh.load_scene(path, process=False)
    staff = group(scene, "runner", "runnerStaff")
    heart = group(scene, "heart")
    web = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    (rim,) = solids(scene, "runner", "gold")
    (back,) = solids(scene, "runner", "silver")
    (collar,) = solids(scene, "finger", "silver")
    (leaf,) = solids(scene, "levers", "brushed", "runnerSpring")
    (bar,) = solids(scene, "finger", "chrome")
    hammer = max(solids(scene, "hammerFeet"), key=lambda m: m.bounds[1, 0])
    work = group(scene, "works")
    cap = group(scene, "minute")
    hand = group(scene, "sweep")
    arm = group(scene, "arm")
    wheel = group(scene, "coupling")
    rise = vertical(staff, work, 0.100)
    fall = vertical(staff, group(scene, "center"), -0.06)
    hand_stop = vertical(hand, cap, 0.135)
    full = hand_bound(hand, cap)
    upper = vertical(wheel, arm, 0.160)
    lower = vertical(wheel, arm, -0.10)
    rim_hit = vertical(rim, hammer, 0.10)
    web_lift = vertical(web, heart, 0.12)
    collar_lift = vertical(collar, back, 0.02)
    fork_lift = vertical(leaf, collar, 0.02)
    print(
        "Staff limits, hand collision and all-angle bound", fall, rise, hand_stop, full
    )
    print("Coupling to carrier", lower, upper)
    print(
        "Fork to collar, backing, heart and rim to hammer",
        fork_lift,
        collar_lift,
        web_lift,
        rim_hit,
    )
    # The advance below is the sum of successive closing distances.
    raised = rise + web_lift
    tip = raised + collar_lift
    drive = Surface(scene, "drive", "brass", 80).z
    clutch = Surface(scene, "coupling", "gold", 60).z
    runner = Surface(scene, "runner", "brass", 160).z
    input_band = axial(drive, clutch, [0], [lower, upper])
    # Test the range with the web seated against the heart. With an open
    # gap the position depends on the fork and other axial reactions.
    output_band = axial(clutch, runner, [lower, upper], [fall + web_lift, raised])
    print("Drive and runner signed overlap at opposing limits", input_band, output_band)
    if prior:
        assert hand_stop < rise and rim_hit < web_lift
        assert input_band < 0 and output_band < 0
        wheel_body = body(wheel)
        wheel_body.setTranslation(np.array([0.0, 0.0, 0.100]))
        assert distance(wheel_body, body(arm)) > 0 and drive[1] < clutch[0] + 0.100
        print(
            "Coupling clears fixed drive before reaching carrier",
            clutch[0] + 0.100 - drive[1],
        )
        return
    np.testing.assert_allclose(
        [rise, upper, lower, web_lift, collar_lift, fork_lift],
        [0.040, 0.040, -0.040, 0.003, 0.003, 0.003],
        atol=1e-6,
    )
    assert full > rise and hand_stop > rise and rim_hit - raised > 0.0169
    assert input_band > 0.0559 and output_band > 0.0089
    (axle,) = solids(scene, "coupling", "silver")
    (gear,) = solids(scene, "coupling", "gold")
    (hub,) = solids(scene, "heart", "steel")
    for part in [axle, hub]:
        closed(part)
    for z in (2.561, 2.665, 2.769):
        mounted(gear, axle, axis(scene, "coupling"), z, 5)
    mounted(hub, staff_at(scene, "runner", 2.83), np.zeros(2), 2.83, 0)
    (plate,) = solids(scene, "heart", "brushed")
    assert abs(hub.bounds[1, 2] - plate.bounds[0, 2]) < 1e-6
    assert abs(back.bounds[1, 2] - web.bounds[0, 2]) < 1e-6
    # Test the actual supporting solids independently. A correct gap
    # at the wrong part would otherwise give the same travel.
    (stone,) = [
        m
        for m in solids(scene, "works", "ruby")
        if np.linalg.norm(m.centroid[:2]) < 0.01
    ]
    jewel = min(solids(scene, "arm", "ruby"), key=lambda m: m.bounds[0, 2])
    (bush,) = [
        m
        for m in solids(scene, "arm", "steel")
        if m.bounds[0, 2] < 2.43 < m.bounds[1, 2]
        and np.linalg.norm(m.centroid[:2] - axis(scene, "coupling")) < 0.001
    ]
    (shoulder,) = solids(scene, "runner", "steel", "runnerStaff")
    for pin, seat, h in [
        (shoulder, stone, rise),
        (axle, jewel, upper),
        (axle, bush, lower),
        (web, hub, web_lift),
    ]:
        delta = vertical(pin, seat, 1.1 * h)
        assert abs(delta - h) < 1e-6
    print("Both coupling lands, runner shoulder and pierced heart boss take thrust")
    print("Web, pickup and required fork rise", raised, tip, tip + fork_lift)
    # A passage exists in the single bend mode already used to shape
    # the fixed leaf. This supplies neither a preload nor a spring rate.
    root = np.array([-4.16, -2.17])
    t = np.clip(
        (leaf.vertices[:, :2] @ (-root / np.linalg.norm(root)) + 3.18) / 2.02, 0, 1
    )
    w = t * t * (3 - 2 * t)

    def bent(h):
        part = leaf.copy()
        part.vertices[:, 2] += w * h
        return body(part)

    ring = body(collar)
    rest = [
        body(m)
        for m in (
            staff,
            back,
            bar,
            group(scene, "center"),
            group(scene, "centerBridge"),
        )
    ]
    min_gap = np.inf
    for lift in np.linspace(fall + web_lift + collar_lift, tip, 17):
        ring.setTranslation(np.array([0.0, 0.0, lift]))
        for part, d in zip(
            rest,
            [lift - web_lift - collar_lift, lift - collar_lift, lift, 0.0, 0.0],
            strict=True,
        ):
            part.setTranslation(np.array([0.0, 0.0, d]))
        spring = bent(lift + fork_lift - 1e-5)
        overshoot = bent(lift + fork_lift + 1e-5)
        for theta in np.arange(12) * np.pi / 6:
            for p in (ring, rest[0], rest[1], rest[2]):
                p.setRotation(rotation(theta, False))
            assert (
                0 < distance(spring, ring) < 0.000011 and distance(overshoot, ring) <= 0
            )
            min_gap = min(min_gap, *(distance(spring, p) for p in rest))
    print("204 seated leaf trials, clearance to neighboring solids", min_gap)
    assert min_gap > 0


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("model", type=Path, nargs="?", default=MODEL)
    p.add_argument("--prior", action="store_true")
    a = p.parse_args()
    check(a.model, a.prior)
