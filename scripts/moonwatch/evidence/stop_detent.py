"""Can the upper setting pocket hold the pulled stop after crown unloading?

Run in the checkout root. Compare the prescribed finger, the pulled
shape held fixed, and the exported unbent shape. No free shape or spring
force is known from the photographs.
"""

import json
import subprocess
from itertools import product

import fcl
import numpy as np
import trimesh
from assembly import shape
from groove_sweep import shoulder
from keyless_contact import gap, pieces
from shapely.geometry import Point
from shapely.ops import polygonize
from stop_bearing import bore, horizontal
from stop_drive import components, turn
from stop_feed import arm, normal
from stop_lifted import Lifted
from stop_path import RETURN, follow
from stop_support import contacts, inputs, seat
from yoke_leaf import leaf_shapes


def angle(obj):
    a = obj.getRotation()
    return np.arctan2(a[1, 0], a[0, 0])


def detents(scene, axis, lever):
    """Positive angle returns toward winding. Measure both banks."""
    base = scene.graph["settingBridge"][0][:3, 3]
    (pin,) = [m for m in pieces(scene, "settingLever") if m.bounds[0, 1] > 4]
    (finger,) = [m for m in pieces(scene, "settingBridge") if 4 < m.extents[0] < 8]
    stud = fcl.CollisionObject(shape(pin.vertices - axis, pin.faces))
    stud.setTranslation(axis)
    radius = np.linalg.norm((pin.vertices - axis)[:, :2], axis=1).max()
    offsets = np.linspace(0, 0.04, 257)
    angles = lever + offsets
    poses = [{"rotation": {"settingLever": a}} for a in angles]
    shapes = leaf_shapes(finger, base, poses, driver="settingLever")
    code = """
    import {settingPivot,keyless,settingSpringAngle} from './src/features/moonwatch/mechanism.ts';
    const f = a => settingSpringAngle(-Math.sin(a)*settingPivot[1]/keyless.stemTravel);
    console.log(JSON.stringify(JSON.parse(process.argv[1]).map(f)));
    """
    bends = json.loads(
        subprocess.check_output(
            ["node", "--input-type=module", "-e", code, json.dumps(angles.tolist())]
        )
    )

    def body(xyz):
        return fcl.CollisionObject(shape(xyz + base, finger.faces))

    def move(delta):
        stud.setRotation(turn(lever + delta))

    values = []
    for a, delta, beta in zip(angles, offsets, bends, strict=True):
        move(delta)
        active = body(shapes[a] @ turn(beta).T)
        if delta == 0:
            loaded = active
        values.append(gap(stud, active))
    assert min(values) > 0
    print(
        "Prescribed finger initial, min and max gaps",
        values[0],
        min(values),
        max(values),
    )
    out = []
    for name, spring in [("unbent", body(finger.vertices - base)), ("frozen", loaded)]:
        b = {"pin": stud, "finger": spring}

        def bank(limit, b=b, spring=spring):
            delta = seat(b, "pin", "finger", 0, limit, move)
            # Exclude an earlier contact to 1e-6 rad by bounding the
            # arc of every stud vertex from each interval midpoint.
            end = delta - np.sign(delta) * 1e-6
            intervals = [(0, end)]
            while intervals:
                a, z = intervals.pop()
                mid = (a + z) / 2
                move(mid)
                if gap(stud, spring) > radius * abs(z - a) / 2:
                    continue
                assert abs(z - a) > 1e-10
                intervals.extend([(a, mid), (mid, z)])
            move(end)
            _, r, n = contacts(b, [("pin", "finger")], axis)
            return delta, np.cross(r[0], n[0])[2]

        positive = bank(0.07)
        negative = bank(-0.02)
        assert negative[0] < 0 < positive[0] and positive[1] < 0 < negative[1]
        move(0)
        print(
            name,
            "initial gap, bank angles and signed moment arms",
            gap(stud, spring),
            *positive,
            *negative,
        )
        out.append(positive[0])
    return out


def retreat(case, q, delta):
    """Keep the lever flank and toe on the thrust sides of the linkage."""
    b = case.bodies
    x = case.slider[0]
    lever, yoke = angle(b["stud"]), angle(b["toe"])

    def move_x(value):
        for k in ("setting", "winding", "slider", "floor"):
            b[k].setTranslation(np.r_[value, case.slider[1:]])

    def move_lever(value):
        for k in ("flank", "stud"):
            b[k].setRotation(turn(value))

    def move_yoke(value):
        for k in ("follower", "toe"):
            b[k].setRotation(turn(value))

    # Freeze the stop at the loaded pose. The first opposite horn
    # contact is a limit of the clearance, not a source of pressure.
    back = seat(b, "setting", "horn", x, x - 0.03, move_x)
    seat(b, "toe", "setting", yoke - 0.02, yoke + 0.001, move_yoke)
    bank = seat(b, "flank", "follower", lever + 0.03, lever, move_lever)
    assert 0 < bank - lever < delta
    move_lever(lever + delta)
    # The lower stud now intersects a stem held fully out. Allow the
    # stem to follow the stud inwards until their surfaces separate.
    stem = b["inner"].getTranslation()
    assert gap(b["inner"], b["stud"]) <= 0
    inward = seat(
        b,
        "inner",
        "stud",
        stem[0] + 0.11,
        stem[0],
        lambda x: b["inner"].setTranslation(np.r_[x, stem[1:]]),
    )
    seat(b, "follower", "flank", yoke + 0.001, yoke - 0.06, move_yoke)
    withdrawn = seat(b, "setting", "toe", x + 0.001, x - 0.20, move_x)
    assert withdrawn < back and gap(b["horn"], b["setting"]) <= 0
    follow(case, q, RETURN, withdrawn)
    for part in ("plate", "bridge", "slider", "balance"):
        assert gap(b["balanceStop"], b[part]) > 0
    return [
        x - back,
        bank - lever,
        inward - stem[0],
        x - withdrawn,
        gap(b["tip"], b["balance"]),
    ]


def bound(scene, case, x):
    """Exclude simultaneous winding-face and rim contact after this retreat."""
    # Limit the claim to the observed stop assembly and the 2.1 degree
    # tilt range of stop_bearing.py. A and B are the horizontal axis
    # offsets allowed at two bore cuts, D apart. L is the material
    # displacement along the post at the upper cut.
    pivot = case.pivot
    z0, z1 = -1.015, -1.600
    D = z0 - z1
    lean = np.radians(2.1)
    c, s = np.cos(lean), np.sin(lean)
    shrink = 1 - c
    play = 0.0084
    low, high = -0.012, 0.220
    plate = list(pieces(scene, "plate"))
    (post,) = [m for m in pieces(scene, "balanceStop") if m.bounds[0, 2] < -1]
    foot, lower, upper, _ = np.unique(post.vertices[:, 2])
    outer = np.linalg.norm(post.vertices[:, :2] - pivot[:2], axis=1).max()
    # Entire cuts stay on the straight portion of the post under tilt.
    assert z0 - high - D / c - outer * np.tan(lean) > lower
    assert z0 - low + outer * np.tan(lean) < upper
    for z in (z0, z1):
        cut = trimesh.intersections.mesh_plane(post, [0, 0, 1], [0, 0, z])
        (section,) = polygonize((cut[:, :, :2] - pivot[:2]).round(6).tolist())
        inner = section.exterior.distance(Point(0, 0))
        # The oblique section contains the inscribed disk.
        assert bore(plate, pivot[:2], z)[1] - inner + 2e-6 < play
    meshes = components(scene)
    tip = meshes["balanceStop"]["tip"].vertices - pivot
    horn = meshes["balanceStop"]["horn"]
    blade = horn.vertices - pivot
    rt = np.linalg.norm(tip[:, :2], axis=1)
    rh = np.linalg.norm(blade[:, :2], axis=1)
    # At the high boundary the lowest tip point has already cleared
    # the Z -1 deck. At the low boundary the foot meets the blind bed.
    deck = -1.0
    assert z0 + c * (tip[:, 2].min() - z0 + high) - s * rt.max() > deck
    (bed,) = [
        m for m in plate if abs(m.bounds[1, 2] + 1.864) < 1e-5 and m.extents[0] > 20
    ]
    floor = bed.bounds[1, 2]
    assert horizontal(bed, floor).contains(Point(pivot[:2]).buffer(0.15))
    assert play + s * abs(foot - z0 + low) < 0.14
    assert z0 + c * (foot - z0 + low) < floor

    # Each shoulder support is an enclosing plane, valid at any roll.
    plane, intercept, slope, extent, _, _ = shoulder(
        meshes["slidingPinion"]["winding"],
        -1,
        scene.graph["slidingPinion"][0][:3, 3],
        0.35,
    )
    axis = case.axis
    radius = np.linalg.norm(
        meshes["balance"]["balance"].vertices[:, :2] - axis[:2], axis=1
    ).max()
    top = tip[tip[:, 2] > 1.65] @ turn(case.angle).T
    _, axes = np.linalg.eigh(np.cov(np.unique(top[:, :2], axis=0).T))
    n = axes[:, 0]
    n *= np.sign(n @ (axis - pivot)[:2])
    hh = blade[:, 2] - z0
    ht = tip[:, 2] - z0
    supports = []
    for t, w in product((0, 0.10, 0.125, 1), (0, 0.57, 0.59)):
        u = np.array([1, t * slope])
        b = (1 - t) * plane + t * intercept
        # Combine signed horn separation and w times rim separation.
        # A point of height h above z0 acquires A+(h+L)(A-B)cos(a)/D
        # in addition to the second-order radial shortening. Bound A,B
        # separately. Convexity in L, tip height and cos(a), one at a
        # time, makes their endpoints sufficient.
        k = u - w * n
        limits = []
        for lift, z, cosine in product((low, high), (ht.min(), ht.max()), (c, 1)):
            v = ((hh + lift)[:, None] * u - w * (z + lift) * n) * cosine / D
            limits.append(
                play * (np.linalg.norm(k + v, axis=1) + np.linalg.norm(v, axis=1))
            )
        supports.append((u, b, w, np.max(limits, axis=0)))
    edges = np.linspace(-0.03, 0.24, 801)
    half = (edges[1] - edges[0]) / 2
    dt, dh = half * rt, half * rh
    dy = dh + shrink * rh + play + s * np.maximum(abs(hh + low), abs(hh + high))
    results = []
    for yaw in edges[:-1] + half:
        rot = turn(yaw).T
        # Arc speed bounds between samples. The extremal product
        # (r.e)(u.e) over unit e is (r.u +/- |r||u|)/2.
        proj = (tip @ rot)[:, :2] @ n
        g = (
            (axis - pivot)[:2] @ n - proj - radius - dt + shrink * (proj - dt - rt) / 2
        ).min()
        if g > play + s * (ht.max() + high):
            continue
        r = (blade @ rot)[:, :2]
        q = r + pivot[:2] - [x, case.slider[1]]
        faces = horn.faces[(q[:, 1] - dy)[horn.faces].min(axis=1) <= extent]
        tests = []
        for u, b, w, loss in supports:
            norm = np.linalg.norm(u)
            h = q @ u + b - dh * norm - shrink * (r @ u + (rh + dh) * norm) / 2
            tests.append((h + w * g - loss)[faces].min(axis=1))
        results.append(np.max(tests, axis=0).min())
    print("Slider X, minimum positive weighted separation", x, min(results))
    assert min(results) > 0


def stuck(case, centers):
    """Conditional release forces if the seated follower sticks instead."""
    b = case.bodies
    lever, yoke = centers["settingLever"], centers["yoke"]
    stem = b["outer"].getTranslation()

    def slide(x):
        for k in ("inner", "outer"):
            b[k].setTranslation(np.r_[x, stem[1:]])

    # Let the stem slide inwards at unchanged roll while both rockers
    # stay put. Only the outer wall can then apply insertion pressure.
    try:
        bank = seat(b, "outer", "stud", stem[0], stem[0] + 0.03, slide)
        slide(bank - 2e-7)
        _, p, n = contacts(b, [("stud", "outer")], lever)
        S = np.cross(p[0], n[0])[2]
        assert gap(b["inner"], b["stud"]) > 0 and n[0, 0] > 0.99 and S > 0
    finally:
        slide(stem[0])
    f, nf = normal(b, "follower", "flank", 1e-7)
    t = np.cross([0, 0, 1], nf)
    t /= np.linalg.norm(t)
    toe, nt = normal(b, "setting", "toe", 2e-7)
    A, B = arm(f, nf, yoke), arm(f, t, yoke)
    C, D = arm(f, -nf, lever), arm(f, t, lever)
    E = arm(toe, nt, yoke)
    # In yoke and lever angular rates, the normal and tangent rows
    # are (A,C) and (B,-D). Sticking therefore locks both rockers.
    determinant = A * D + B * C
    assert determinant > 0 and min(A, B, C, D, E, nt[0]) > 0
    threshold = C / D
    assert abs(arm(f, -nf - threshold * t, lever)) < 1e-10
    _, r, h = contacts(b, [("horn", "winding")], case.center)
    v = np.cross([1, 0, 0], r[0] + case.center - case.slider)
    slip = v - h[0] * (h[0] @ v)
    slip /= np.linalg.norm(slip)
    rows = []
    for drag in (-0.40, 0.35):
        # Unit horn normal, normal reactions only at toe and lower
        # stud. The input torque maintaining pinion roll is external.
        T = (h[0] + drag * slip)[0] / nt[0]
        limits = []
        for k in (0.30, 0.45):
            # Yoke gets F(nf+k*t). Required inward force increases
            # with k since A*D+B*C>0. At the static limit k=mu.
            F = T * E / (A + k * B)
            P = F * (k * D - C) / S
            assert min(T, F, P) > 0
            assert abs(arm(f, F * (nf + k * t), yoke) - T * E) < 1e-10
            assert abs(arm(f, -F * (nf + k * t), lever) + P * S) < 1e-10
            limits.append(P * n[0, 0])
        rows.append([bank - stem[0], determinant, threshold, *limits])
    return rows


def check():
    scene, models, centers, poses = inputs()
    rows = []
    limits = []
    for i, p in enumerate(poses):
        case = Lifted(models, centers, p)
        lever = angle(case.bodies["stud"])
        if i == 0:
            initial = lever
            offsets = detents(scene, centers["settingLever"], lever)
        assert abs(lever - initial) < 1e-10
        for j, delta in enumerate(offsets):
            if j:
                case = Lifted(models, centers, p)
            q, _, _ = case.seat()
            if not j:
                limits.extend(stuck(case, centers))
            rows.append(retreat(case, q, delta))
    print(
        "Sticking follower: stem travel, absolute determinant, static threshold,",
        "inward force at coefficients 0.30 and 0.45",
    )
    print(np.min(limits, axis=0))
    print(np.max(limits, axis=0))
    rows = np.array(rows).reshape(16, 2, 5)
    print(
        "Opposite horn travel, lever return at that limit, stem and pinion return at lip, rim opening"
    )
    print("Min by shape", rows.min(axis=0))
    print("Max by shape", rows.max(axis=0))
    # Round the earliest observed retreat down. A larger return only
    # increases separation from the winding shoulder.
    assert rows[:, :, 3].min() > 0.047
    # At the revised slider seat check each lip separately. Their
    # openings differ by more than the roll dependence of either one.
    assert 0.05341 < rows[:, 0, 4].min() < rows[:, 0, 4].max() < 0.05346
    assert 0.05414 < rows[:, 1, 4].min() < rows[:, 1, 4].max() < 0.05420
    bound(scene, case, case.slider[0] - 0.047)


if __name__ == "__main__":
    check()
