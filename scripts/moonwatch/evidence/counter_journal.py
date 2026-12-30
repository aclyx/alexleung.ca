"""What does the minute leaf seat actually constrain?

Local frictionless sensitivity trial on the exported faces. Compare
a fixed journal to a seated one. Free angles are contact thresholds,
not measured settings. No axial clamping force is assigned.
"""

import numpy as np
import trimesh
from bridge_views import project
from chrono_bridge import MODEL, body, distance, solids
from counter_load import Jumper, arm, rotation, wrench
from pickup_lap import load_at
from recorder_faces import section
from scipy.optimize import brentq, root
from scipy.spatial import ConvexHull
from shapely import LineString, Point


def turn(a):
    return rotation(a, False)[:2, :2]


def check(scene):
    j = Jumper(scene)
    A = j.axes.copy()
    seat = j.seat
    pivot = j.pivot.copy()
    (strip,) = solids(scene, "minuteLeaf", "steel")
    (pin,) = solids(scene, "jumperSeat", "brass")
    (post,) = solids(scene, "jumperSeat", "steel")
    (web,) = solids(scene, "minuteJumper", "brushed")
    (bush,) = solids(scene, "minuteJumper", "gold")
    clamp = list(solids(scene, "jumperSeat", "gold"))
    base = max(clamp, key=lambda m: m.bounds[0, 2])
    lips = [body(m) for m in clamp if m is not base]
    assert len(lips) == 2
    assert pin.bounds[0, 2] - strip.bounds[1, 2] > 0.065
    assert base.bounds[0, 2] - strip.bounds[1, 2] > 0.0059
    # Use the direction of the seat built in caseback.mjs. Check
    # against the actual inside walls, including their chamfers.
    bed = turn(-2.22)
    for jaw in clamp:
        if jaw is not base:
            y = (jaw.vertices[:, :2] - j.root) @ bed[:, 1]
            assert abs(abs(y).min() - 0.05) < 1e-6

    def gaps(a, h=0):
        j.blade.setRotation(rotation(a, False))
        j.blade.setTranslation(np.r_[j.root + h * bed[:, 1], 0])
        return np.array([distance(j.blade, lip) for lip in lips])

    def threshold(q):
        corners = j.heel @ turn(q).T + j.pivot - j.root

        def residual(a):
            return (corners @ turn(a)[:, 1]).min() - j.half

        return brentq(residual, seat, seat + 0.01), residual(seat)

    def camera(a):
        xyz = strip.bounds.copy()
        xyz[:, 1] = j.root[1]
        xyz[:, 2] = strip.bounds[0, 2]
        xyz[:, :2] = (xyz[:, :2] - j.root) @ turn(a).T + j.root
        line = project(17, xyz)
        marks = [(408, 109), (426, 139), (443, 169), (460, 199), (470, 219)]
        error = np.mean([LineString(line).distance(Point(p)) for p in marks])
        return line, error

    def report(angle, offset):
        assert min(gaps(angle)) > 0
        p, e = camera(seat)
        q, f = camera(angle)
        print(
            "Straight-strip rise, rotation, jaw gaps", offset, angle - seat, gaps(angle)
        )
        print(
            "DTK 17 largest projected shift, old/new mean",
            np.linalg.norm(q - p, axis=1).max(),
            e,
            f,
        )

    valley = j.reversal(-0.002, 0.002, -1)[1] + 1e-6
    q = j.measure(valley)[0]
    angle, extra = threshold(q)
    report(angle, extra)
    assert 0.00112 < angle - seat < 0.00113 and min(gaps(angle)) > 0.006
    moved = extra / (bed[:, 1] @ A[:, 1])
    print("Pure shift, jaw gaps", moved, gaps(seat, moved))
    assert min(gaps(seat, moved)) > 0.0004

    # A downward heel load beyond the clamp needs an upward
    # reaction nearer the heel and a downward one behind it.
    # Try that diagonal with no axial shift or hidden fixing.
    sol = root(lambda x: gaps(*x) - 1e-7, [-2.239, 0.0075], tol=1e-11)
    assert sol.success and max(abs(sol.fun)) < 1e-10
    a, h = sol.x
    gaps(a, h)
    hits = []
    for jaw in lips:
        p, n, _ = load_at(j.blade, jaw)
        hits.append([(p - j.root) @ bed[:, 0], n @ bed[:, 1]])
    ahead, behind = sorted(hits, reverse=True)
    assert ahead[1] > 0.99 and behind[1] < -0.99 and ahead[0] - behind[0] > 1
    heel = j.heel @ turn(q).T + j.pivot - j.root - h * bed[:, 1]
    miss = (heel @ turn(a)[:, 1]).min() - j.half
    print("Diagonal trial, lip stations and reactions, heel gap", sol.x, hits, miss)
    assert miss > 0.14

    # The 16-sided hole of the web is tighter than the gold
    # bushing in this load direction. Select the two hole normals
    # bracketing negative leaf pressure before the rocker turns.
    z = 2.70
    post_face = section(post, pivot, z)[0]
    (bore,) = section(web, pivot, z)[1]
    points = np.array(post_face.exterior.coords)
    points = points[ConvexHull(points).vertices]
    walls = ConvexHull(np.array(bore.exterior.coords)).equations
    assert len(walls) == 16
    directions = walls[:, :2] @ A
    angles = np.arctan2(directions[:, 0], -directions[:, 1])
    idx = np.argsort(angles)
    split = np.searchsorted(angles[idx], 0)
    pair = idx[[split - 1, split]]
    fixed = body(post)

    def moving(m):
        return body(m.copy().apply_translation(-np.r_[pivot, 0]))

    lever = moving(web)
    sleeve = moving(bush)

    def pose(q):
        normals = walls[:, :2] @ turn(q).T
        required = points @ normals.T + walls[:, 2]
        active = required.argmax(0)
        shift = np.linalg.solve(normals[pair], required.max(0)[pair])
        assert max(required.max(0) - normals @ shift) < 1e-10
        j.pivot = pivot + shift
        j.pad.setTranslation(np.r_[j.pivot, 0])
        j.pad.setRotation(rotation(q, False))
        return normals[pair], points[active[pair]]

    def loaded(f):
        j.wheel.setRotation(rotation(f * np.pi / 15, False))

        def gap(q):
            pose(q)
            return distance(j.pad, j.wheel) - 9.5e-8

        q = brentq(gap, -0.06, 0.03, xtol=1e-14)
        N, contacts = pose(q)
        x, n, y = load_at(j.pad, j.wheel)
        return q, arm(y - j.counter, -n), wrench(x - pivot, n), N, contacts

    def reversal(lo, hi, sign):
        assert sign * loaded(lo)[1] < 0 < sign * loaded(hi)[1]
        for _ in range(16):
            mid = (lo + hi) / 2
            if sign * loaded(mid)[1] > 0:
                hi = mid
            else:
                lo = mid
        return lo, hi

    low = reversal(0, 0.05, -1)
    high = reversal(0.5, 0.54, 1)
    print("Floating journal, valley and crest intervals", low, high)
    assert 0.0232 < low[0] < low[1] < 0.0233 and 0.5224 < high[0] < high[1] < 0.5226
    # Recompute the threshold, still allowing zero force at the
    # valley. Use the full bent surface for the hypothetical reactions.
    q = loaded(low[1] + 1e-6)[0]
    angle, extra = threshold(q)
    report(angle, extra)
    assert 0.0245 < extra < 0.0247
    gaps(angle)
    j.seat = angle
    j.axes = turn(angle)
    results = []
    for f in np.r_[np.linspace(0, 1, 65), low, high]:
        q, _, tooth, N, contacts = loaded(f)
        for obj in (lever, sleeve):
            obj.setTranslation(np.r_[j.pivot, 0])
            obj.setRotation(rotation(q, False))
        bush_gap = distance(sleeve, fixed)
        assert distance(lever, fixed) < 1e-9 and bush_gap > 0.0003
        j.cam.setTranslation(np.r_[j.pivot, 0])
        row = j.measure(f)
        assert abs(row[0] - q) < 1e-10 and row[6] < 1e-7
        slope = 1.5 * row[6] / row[5]
        normal = j.axes @ [-slope, 1] / np.hypot(1, slope)
        force = np.r_[normal, row[4] + arm(j.pivot - pivot, normal)]
        matrix = np.column_stack(
            [tooth, *[wrench(p, n) for p, n in zip(contacts, N, strict=True)]]
        )
        loads = np.linalg.solve(matrix, -force)
        assert np.linalg.norm(matrix @ loads + force) < 1e-10 and loads.min() > 0
        heel = j.heel @ turn(q).T + j.pivot - j.root
        results.append(
            [
                f,
                (heel @ A[:, 1]).min() - j.half,
                *(A.T @ (j.pivot - pivot)),
                row[6],
                *loads,
                bush_gap,
            ]
        )
    lo, hi = np.min(results, axis=0), np.max(results, axis=0)
    print(
        "Pitch, original gap, journal shift x/y, imposed rise, shoe and two wall loads, sleeve clearance",
        lo,
        hi,
    )
    assert lo[1] > 0.014 and hi[1] < 0.025 and lo[4] < -0.010


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
