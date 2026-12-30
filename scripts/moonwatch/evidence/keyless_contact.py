"""Check exported selector thrust faces and seconds-stop witnesses.

Run from the repo root with assembly.py's dependencies. Pass an optional
uncompressed GLB path for comparison. Use --old-toe to restore the
narrow 081 toe from bedce62 in memory as a negative control.
"""

import argparse
import json
import subprocess
from collections import defaultdict
from itertools import pairwise
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape
from scipy.spatial import ConvexHull
from yoke_leaf import leaf_shapes


def pieces(scene, group):
    """Resolve actual solids within material batches in assembly coordinates."""
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != group:
            continue
        matrix, key = scene.graph[node]
        mesh = scene.geometry[key].copy().apply_transform(matrix)
        start = 0
        meta = scene.graph.transforms.edge_data[group, node]["metadata"]
        for count in meta["solidFaces"]:
            yield mesh.submesh(
                [np.arange(start, start + count)], append=True, repair=False
            )
            start += count
        assert start == len(mesh.faces)


def groove_surfaces(slider):
    """Find the one axial break in the broad rims, including their backings."""
    slider = tuple(slider)
    rims = sorted(
        (m for m in slider if min(m.extents[1:]) > 1.8),
        key=lambda m: m.bounds[0, 0],
    )
    ((wind, setting),) = [
        (a, b) for a, b in pairwise(rims) if a.bounds[1, 0] < b.bounds[0, 0]
    ]
    (floor,) = [
        m for m in slider
        if 0.8 < m.extents[1] < 1
        and m.bounds[0, 0] < wind.bounds[1, 0]
        and m.bounds[1, 0] > setting.bounds[0, 0]
    ]
    return wind, setting, floor


def check_fold(blank, tip):
    """One stock thickness through the bend, with a continuous outer skin."""
    common = set(map(tuple, blank.vertices)) & set(map(tuple, tip.vertices))
    assert len(common) == 8, f"Broken stop fold: {len(common)} shared corners"
    assert np.allclose(np.ptp(list(common), axis=0)[2], 0.110, atol=1e-6, rtol=0)
    skin = []
    for m in (blank, tip):
        m.merge_vertices()
        assert m.is_volume
        on_joint = np.array([tuple(v) in common for v in m.vertices])
        cap = on_joint[m.faces].all(axis=1)
        area = m.area_faces[cap].sum()
        # Nominal rectangle less the four 45° bevels.
        assert abs(area - (0.110 * 0.454 - 2 * 0.007**2)) < 1e-6
        skin.append(m.submesh([~cap], append=True, repair=False))
    sheet = trimesh.util.concatenate(skin)
    sheet.merge_vertices()
    assert sheet.is_volume and sheet.euler_number == 2 and sheet.body_count == 1
    print("stop fold shared section", area)
    return np.mean(list(common), axis=0)


def round_support(name, mesh, radius):
    # Independent of the generator, recover the least support over all
    # in-plane normals from the actual un-bevelled silhouette. Allow
    # 0.000001 model mm for export of the centre and local coordinates.
    xy = mesh.vertices[:, :2] - mesh.bounds.mean(axis=0)[:2]
    hull = ConvexHull(xy)
    reach = -hull.equations[:, 2]
    error = radius - reach.min()
    print(name, "sides, maximum support loss", len(reach), error)
    assert abs(np.linalg.norm(xy, axis=1).max() - radius) < 1e-6
    assert 0 <= error <= 0.0001 / 4 + 1e-6, (name, error)


def check_root(label, pin, blade):
    """Require the full pin footprint within a real section of its own blank."""
    lo = max(pin.bounds[0, 2], blade.bounds[0, 2])
    hi = min(pin.bounds[1, 2], blade.bounds[1, 2])
    assert hi - lo > 0.04, (label, hi - lo)
    center = pin.bounds.mean(axis=0)[:2]
    radius = np.linalg.norm(pin.vertices[:, :2] - center, axis=1).max()
    section = trimesh.intersections.mesh_plane(
        blade, [0, 0, 1], [0, 0, (lo + hi) / 2]
    )
    a, b = (section[:, :, :2] - center).transpose(1, 0, 2)
    d = b - a
    # Count ray crossings to exclude a pin outside the blank or in a hole.
    crosses = (a[:, 1] > 0) != (b[:, 1] > 0)
    u, v = a[crosses], d[crosses]
    assert np.count_nonzero(u[:, 0] - u[:, 1] * v[:, 0] / v[:, 1] > 0) % 2, label
    t = np.clip(-(a * d).sum(axis=1) / (d * d).sum(axis=1), 0, 1)
    margin = np.linalg.norm(a + t[:, None] * d, axis=1).min() - radius
    print(label, "root overlap / edge margin", hi - lo, margin)
    assert margin > 0.04, label


def gap(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


def check_return_strain(rest, strip_z, shapes):
    """Track the same material stations, including the straight legs."""
    # Pair the two edges on the unbevelled face. The round toe is a
    # separate solid on a different Z plane. Sort once in the rest pose.
    face = np.flatnonzero(abs(rest[:, 2] - strip_z) < 1e-6)
    _, unique = np.unique(rest[face, :2], axis=0, return_index=True)
    face = face[unique]
    x, y = rest[face, :2].T
    order = np.where(y >= 0, np.arctan2(y, x), np.where(x > 0, y, np.pi - y))
    pairs = face[order.argsort()].reshape(-1, 2)
    assert len(pairs) == 42

    def lengths(xyz):
        center = xyz[pairs, :2].mean(axis=1)
        # Start at the first bend of the fixed leg.
        return np.linalg.norm(np.diff(center[2:], axis=0), axis=1)

    free = lengths(rest)
    angles = sorted(shapes, key=abs)
    strain = np.stack([lengths(shapes[a]) / free - 1 for a in angles])
    change = strain @ free
    # For a uniform section, integral(strain² ds) is proportional to
    # axial energy. Cauchy gives change² / free_length as its minimum.
    energy = strain**2 @ free
    ratio = energy[-1] * free.sum() / change[-1] ** 2
    print("Return strip extension, peak strain, axial energy / minimum",
          change[-1], abs(strain).max(), ratio)
    assert abs(strain).max() < 0.006 and ratio < 1.01
    assert np.all(np.diff(energy) >= -1e-10)


def check_return(scene, controls, rigid):
    """Separate the leg reaction from the much closer post-to-plate gap."""
    name = "yokeSpring"
    pin, wire = [], []
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != name:
            continue
        matrix, key = scene.graph[node]
        meta = scene.graph.transforms.edge_data[name, node]["metadata"]
        target = pin if meta.get("fixed") else wire
        target.append(scene.geometry[key].copy().apply_transform(matrix))
    assert len(pin) == 2 and len(wire) == 1
    (wire,) = wire
    pivot = scene.graph[name][0][:3, 3]
    rest = wire.vertices - pivot
    shapes = leaf_shapes(wire, pivot, controls.values(), driver="yokeSpring")
    # The bent strip and its rounded end are two spans in one mesh.
    (strip,) = [m for m in pieces(scene, name) if m.extents[1] > 3]
    strip.merge_vertices()
    assert strip.is_volume and len(strip.split()) == 1
    (wall,) = [
        m for m in pieces(scene, "dialPlate")
        if -7.6 < m.bounds[0, 0] < -7.5 and 2.5 < m.bounds[0, 1] < 2.65
    ]
    (plate,) = [
        m for m in pieces(scene, "dialPlate")
        if m.extents[0] > 25 and m.extents[2] < 0.05
    ]

    def obj(m):
        return fcl.CollisionObject(shape(m.vertices, m.faces))

    bank = obj(wall)
    post = obj(trimesh.util.concatenate(pin))
    assert gap(bank, obj(plate)) <= 0
    # Test the entire short leg, including the bend and heel. The
    # straight contact face on the wall ends above the long leg.
    heel = (rest[:, 0] > 0.42) & (rest[:, 1] < -0.1)
    assert -2.27 < rest[heel, 1].min() < -2.23
    toe = (rest[:, 0] < -0.6) & (rest[:, 1] < -3)
    assert heel.any() and toe.any()
    wall_gap, post_gap, travel = [], [], []
    for angle, vertices in shapes.items():
        c, s = np.cos(angle), np.sin(angle)
        turn = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        local = (rest if rigid else vertices) @ turn.T
        body = fcl.CollisionObject(shape(local + pivot, wire.faces))
        wall_gap.append(gap(body, bank))
        post_gap.append(gap(body, post))
        travel.append(np.mean(local[toe, 0]))
        # The working end follows the rocker's return angle, while the
        # other end stays banked. This rejects rigid animation even if
        # the whole-pair minimum still comes from the fixed post.
        assert np.max(np.abs(local[toe] - rest[toe] @ turn.T)) < 1e-6
        assert np.max(np.abs(local[heel] - rest[heel])) < 1e-6, (
            "The short leg left the plate wall", angle, wall_gap[-1]
        )
        body.setTranslation(np.array([0.012, 0, 0]))
        assert gap(body, bank) <= 0, angle
        body.setTranslation(np.array([-0.012, 0, 0]))
        assert gap(body, bank) > 0.018, angle
    check_return_strain(rest, strip.bounds[0, 2] - pivot[2], shapes)
    print("Distinct return angles and toe travel", len(shapes), np.ptp(travel))
    assert len(shapes) >= 33 and 0.28 < np.ptp(travel) < 0.30
    for label, values in (("plate wall", wall_gap), ("post", post_gap)):
        print("Return wire /", label, len(values), min(values), max(values))
        assert 0.005 < min(values) <= max(values) < 0.013, label


def check_reversals(move, obj, toe, blank, origin):
    """Perturb both riders on their own pivots, never through the posts."""
    script = Path(__file__).with_name("selector_reversals.mjs")
    poses = json.loads(subprocess.check_output(["node", script, "--centred"]))
    actual = json.loads(subprocess.check_output(["node", script, "--drive"]))
    assert len(actual) == 812
    assert len(poses) == 532
    toe_radius = np.linalg.norm(toe.bounds.mean(axis=0)[:2] - origin["yoke"][:2])
    flare = blank.vertices[blank.vertices[:, 1] < blank.bounds[0, 1] + 0.01, :2]
    horn_radius = np.linalg.norm(flare.mean(axis=0) - origin["balanceStop"][:2])

    def rock(name, angle):
        c, s = np.cos(angle), np.sin(angle)
        obj[name].setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))

    def distance(name, surface):
        return gap(obj[name], obj[surface])

    left, right = "winding shoulder", "setting shoulder"
    extrema = defaultdict(list)
    thrusts = 0
    def reaction(member, driver, pivot):
        # Reaction on the member along the nearest-point normal. Resolve
        # its axial component and signed moment about the member's pivot.
        query = fcl.DistanceRequest(enable_nearest_points=True)
        result = fcl.DistanceResult()
        d = fcl.distance(obj[member], obj[driver], query, result)
        assert d > 0, (member, driver)
        p, q = result.nearest_points
        n = (p - q) / np.linalg.norm(p - q)
        return n[0], np.cross(p - origin[pivot], n)[2]

    def transmission(sign):
        # The lever pushes the follower on a pull. On return the
        # visible hairpin pushes it against the same side of the lever.
        _, stud = reaction("stud", "inner" if sign > 0 else "outer", "settingLever")
        _, yoke = reaction("follower", "flank", "yoke")
        _, lever = reaction("flank", "follower", "settingLever")
        _, spring = reaction("follower", "return", "yoke")
        push, toe = reaction("toe", right if sign > 0 else left, "yoke")
        thrust, horn = reaction("blank", left if sign > 0 else right, "balanceStop")
        # The axial forces on the two riders oppose each other.
        assert -sign * push > 0 and sign * thrust > 0
        return [-sign * stud, yoke, lever, -spring, -sign * toe, sign * horn]

    # At each reversal, derive the driving shoulder from motion since
    # the preceding sample, independently of the viewer's play limits.
    last = None
    onset = {}
    loads = defaultdict(list)
    arms = []
    for i, pose in enumerate(actual):
        move(pose)
        for name, other in (
            ("tip", "balance"), ("tip", "plate"), ("journal", "plate"),
            ("slider", "settingGear"), ("slider", "windingPinion"),
            ("toe", left), ("toe", right), ("toe", "floor"),
            ("blank", left), ("blank", right), ("blank", "floor"),
            ("stud", "inner"), ("stud", "outer"), ("follower", "flank"),
        ):
            assert distance(name, other) > 0, (i, name, other)
        segment = pose["segment"]
        coord = np.array([
            -pose["rotation"]["settingLever"],
            pose["rotation"]["yoke"],
            pose["translation"]["slidingPinion"][0],
            pose["rotation"]["balanceStop"],
        ])
        if pose["ms"] == 0:
            if last is not None:
                np.testing.assert_array_equal(coord, last)
            start = coord
            onset[segment] = np.zeros(4)
        elif segment == 3:
            np.testing.assert_array_equal(coord, last)
            assert 0.000098 < distance("tip", "balance") <= 0.000152
            arms.append(transmission(1))
            _, rim = reaction("tip", "balance", "balanceStop")
            assert rim < 0
        else:
            sign = 1 if segment in (0, 2, 5) else -1
            delta = sign * (coord - last)
            assert delta.min() > -1e-12, (i, delta)
            if delta[-1] > 1e-10:
                arms.append(transmission(sign))
            for j, (driver, contact) in enumerate((
                ("stud", "inner" if sign > 0 else "outer"),
                ("follower", "flank"),
                ("toe", right if sign > 0 else left),
                ("blank", left if sign > 0 else right),
            )):
                if delta[j] > 1e-10:
                    loads[driver, contact].append(distance(driver, contact))
                if onset[segment][j] == 0 and abs(coord[j] - start[j]) > 1e-5:
                    onset[segment][j] = pose["ms"]
        last = coord
    for segment, times in onset.items():
        if segment == 3:
            continue
        print("Segment", segment, "lever, yoke, slider, horn onset", times)
        assert 0 < times[0] == times[1] < times[2] < times[3]
    # The normal at each point must have a nonzero arm in the
    # required direction. This does not solve simultaneous forces.
    print("Active arms, stud / yoke / lever / spring / toe / horn",
          len(arms), np.min(arms, axis=0), np.max(arms, axis=0))
    assert len(arms) == 726 and np.min(arms) > 0
    assert len(loads) == 7
    for pair, values in loads.items():
        print("Driven", pair, len(values), min(values), max(values))
        assert 0 < min(values) <= max(values) < 0.0003

    # Keep the original centred tests of available stock. Perturb the
    # riders on their own posts, regardless of which flank last drove.
    for i, pose in enumerate(poses):
        move(pose)
        for name, group, radius, limit in (
            ("toe", "yoke", toe_radius, 0.012),
            ("blank", "balanceStop", horn_radius, 0.020),
        ):
            angle = pose["rotation"][group]
            assert distance(name, "floor") > 0.005
            for side in (left, right):
                play = distance(name, side)
                assert 0.005 < play < limit, (i, name, side, play)
                extrema[name].append(play)
            # A chord of the stated length bounds the displacement
            # along the stem, even where the rider has radial motion.
            delta = 2 * np.arcsin(0.5 * limit / radius)
            for sign, side, other in ((-1, left, right), (1, right, left)):
                rock(name, angle + sign * delta)
                assert distance(name, side) <= 0, (i, name, side)
                assert distance(name, other) > 0 and distance(name, "floor") > 0
                thrusts += 1

    print("Reversal samples and angular thrust probes", len(poses), thrusts)
    for name, values in extrema.items():
        print(name, "shoulder gaps at reversals", min(values), max(values))

    # Full pull in playback. Measure the drawing clearance by
    # backing the horn to the actual mesh of the driving shoulder.
    seated = max(actual, key=lambda p: p["translation"]["slidingPinion"][0])
    move(seated)
    target = seated["rotation"]["balanceStop"]
    low, high = 0, 2 * np.arcsin(0.010 / horn_radius)
    rock("blank", target - high)
    assert distance("blank", left) <= 0
    for _ in range(24):
        middle = (low + high) / 2
        rock("blank", target - middle)
        if distance("blank", left) > 0:
            low = middle
        else:
            high = middle
    rock("blank", target - low)
    assert 0 < distance("blank", left) < 1e-7
    rock("tip", target - low)
    free = distance("tip", "balance")
    print("Horn take-up (deg) and seated shoulder rim gap", np.degrees(low), free)
    assert 0 < np.degrees(low) < 0.005 and 0 < free < 0.0004


def check(path, old_toe, rigid_return=False):
    controls = json.loads(subprocess.check_output(["node", POSES]))["controls"]
    stock = json.loads(subprocess.check_output(["node", POSES, "--centred"]))["controls"]
    scene = trimesh.load_scene(path, process=False)
    check_return(scene, controls, rigid_return)
    parts = {}
    origin = {}

    def add(name, group, mesh):
        center = origin[group] = scene.graph[group][0][:3, 3]
        parts[name] = group, fcl.CollisionObject(
            shape(mesh.vertices - center, mesh.faces)
        )

    def move(pose):
        for group, obj in parts.values():
            axial = group in pose["axial"]
            angle = pose["axial" if axial else "rotation"].get(group, 0)
            c, s = np.cos(angle), np.sin(angle)
            obj.setRotation(
                np.array(
                    [[1, 0, 0], [0, c, -s], [0, s, c]]
                    if axial
                    else [[c, -s, 0], [s, c, 0], [0, 0, 1]]
                )
            )
            xyz = origin[group].copy()
            if group in pose["translation"]:
                xyz[:2] = pose["translation"][group]
            obj.setTranslation(xyz)

    # The yoke's long downward projection at the stem line is distinct
    # from the return follower near the setting lever.
    yoke = list(pieces(scene, "yoke"))
    (toe,) = [
        m for m in yoke if m.extents[2] > 1 and abs(m.bounds.mean(axis=0)[1]) < 0.5
    ]
    (blade,) = [m for m in yoke if m.extents[1] > 5]
    (follower,) = [
        m for m in yoke if m.extents[1] < 0.5 and 2 < m.bounds.mean(axis=0)[1] < 3
    ]
    add("blade", "yoke", blade)
    add("follower", "yoke", follower)

    # Two annular flanges straddle the toe. Measure each separately.
    # The smaller radius between them only restrains radial motion.
    slider = list(pieces(scene, "slidingPinion"))
    wind, setting, floor = groove_surfaces(slider)
    add("winding shoulder", "slidingPinion", wind)
    add("setting shoulder", "slidingPinion", setting)
    add("floor", "slidingPinion", floor)
    left, right = wind.bounds[1, 0], setting.bounds[0, 0]
    if old_toe:
        # Replay its 0.072 offset from the groove centre as well as
        # its width, so a relocated groove does not mask lost thrust.
        center = toe.bounds.mean(axis=0)[:2]
        old_x = (left + right) / 2 - 0.072
        toe.vertices[:, :2] = (toe.vertices[:, :2] - center) * (
            0.100 / toe.extents[0]
        ) + [old_x, 0]
    check_root("toe", toe, blade)
    check_root("return follower", follower, blade)
    add("toe", "yoke", toe)
    print("groove width / toe width", right - left, toe.extents[0])

    lever = list(pieces(scene, "settingLever"))
    (flank,) = [m for m in lever if m.extents[1] > 4]
    add("flank", "settingLever", flank)
    (stud,) = [m for m in lever if m.extents[2] > 1.5]
    add("stud", "settingLever", stud)
    outer, inner = sorted(
        (m for m in pieces(scene, "stem") if m.extents[1] > 1.2),
        key=lambda m: m.bounds[0, 0],
    )
    add("outer", "stem", outer)
    add("inner", "stem", inner)
    (spring,) = [m for m in pieces(scene, "yokeSpring") if m.bounds[1, 1] < 3]
    round_support("follower", follower, 0.148)
    round_support("return toe", spring, 0.120)
    add("return", "yokeSpring", spring)
    stop = list(pieces(scene, "balanceStop"))
    (blank,) = [m for m in stop if m.extents[0] > 5]
    (journal,) = [m for m in stop if m.bounds[0, 2] < -1]
    (tip,) = [m for m in stop if m.bounds[1, 2] > 1]
    blank.merge_vertices()
    assert blank.is_volume and len(blank.split()) == 1
    fold = check_fold(blank, tip)
    assert np.allclose(tip.bounds[:, 2], [-0.920, 1.700], atol=1e-5)
    assert np.allclose(blank.bounds[:, 2], [-0.920, -0.810], atol=1e-5)
    check_root("stop journal", journal, blank)
    add("blank", "balanceStop", blank)
    add("journal", "balanceStop", journal)
    add("tip", "balanceStop", tip)
    add(
        "stop body",
        "balanceStop",
        trimesh.util.concatenate([m for m in stop if m is not tip]),
    )
    add("plate", "plate", trimesh.util.concatenate(list(pieces(scene, "plate"))))
    add("slider", "slidingPinion", trimesh.util.concatenate(slider))
    for name in ("stem", "settingGear", "windingPinion"):
        add(name, name, trimesh.util.concatenate(list(pieces(scene, name))))
    balance = trimesh.util.concatenate(list(pieces(scene, "balance")))
    add("balance", "balance", balance)
    axis = origin["balance"][:2]
    rim_radius = np.linalg.norm(balance.vertices[:, :2] - axis, axis=1).max()
    assert abs(rim_radius - 5.56) < 1e-5
    pivot = origin["balanceStop"]
    assert np.allclose(journal.bounds.mean(axis=0)[:2], pivot[:2], atol=1e-5)
    # The terminal is a flat fold. Measure its stock and width along the
    # two principal axes of its upper horizontal cross section.
    top = tip.vertices[tip.vertices[:, 2] > 1.65, :2]
    contour = np.unique(np.round(top, 6), axis=0)
    _, axes = np.linalg.eigh(np.cov(contour.T))
    assert np.allclose(np.ptp(contour @ axes, axis=0), [0.110, 0.600], atol=1e-5)
    # The tongue broadens on the trailing side only. Check its station
    # from the shared root so a symmetric widening cannot pass.
    normal = axes[:, 0] * np.sign((contour.mean(axis=0) - fold[:2]) @ axes[:, 0])
    across = np.array([-normal[1], normal[0]])
    reach = (contour - fold[:2]) @ across
    assert np.allclose([reach.min(), reach.max()], [-0.123, 0.477], atol=1e-5)
    print("stop tongue width and leading edge", np.ptp(reach), reach.max())
    # Follow the radial stock through all intermediate rings of the
    # bend. Only the transverse width may grow as the blank turns up.
    q = tip.vertices - fold
    forward = q[:, :2] @ normal
    radius = (forward.max() + forward[q[:, 2] > 2].min()) / 2
    print("Inferred stop radius", radius)
    # After re-seating the closer-to-circular return follower.
    assert abs(radius - 0.73514127485) < 1e-5
    np.testing.assert_allclose(
        fold[:2] - pivot[:2], [7.07062436, -1.5287084], rtol=0, atol=1e-6
    )
    radial = np.hypot(forward, radius - q[:, 2])
    side = q[:, :2] @ across
    angle = np.arctan2(forward, radius - q[:, 2]) / (np.pi / 2)
    stations = np.unique(np.round(angle[(angle > 0.01) & (angle < 0.99)], 5))
    assert len(stations) >= 23
    for t in stations:
        ring = np.abs(angle - t) < 1e-5
        assert abs(np.ptp(radial[ring]) - 0.110) < 1e-5
        assert abs(np.ptp(side[ring]) - (0.454 + 0.146 * t)) < 1e-5
    obj = {key: value for key, (_, value) in parts.items()}
    # The manufactured width is measured with the riders centred.
    # Check that stock independently of the asymmetric gaps under load.
    centered = defaultdict(list)
    for label, pose in stock.items():
        move(pose)
        for rider in ("toe", "blank"):
            for side in ("winding shoulder", "setting shoulder", "floor"):
                centered[rider, side].append((gap(obj[rider], obj[side]), label))

    ranges = defaultdict(list)
    phases = defaultdict(list)
    for label, pose in controls.items():
        move(pose)
        for a, b in (
            ("slider", "windingPinion"),
            ("slider", "settingGear"),
            ("toe", "winding shoulder"),
            ("toe", "setting shoulder"),
            ("toe", "floor"),
            ("toe", "settingGear"),
            ("toe", "stem"),
            ("follower", "flank"),
            ("follower", "return"),
            ("tip", "balance"),
            ("tip", "plate"),
            ("blank", "winding shoulder"),
            ("blank", "setting shoulder"),
            ("blank", "floor"),
            ("blank", "stem"),
            ("journal", "plate"),
            ("stop body", "balance"),
        ):
            ranges[a, b].append((gap(obj[a], obj[b]), label))

        # Forced angular interference identifies which set of teeth
        # can constrain the pinion. An intermediate pose can
        # constrain one direction before both flanks are in reach.
        if label.startswith(("pull", "in")):
            stem = pose["axial"]["slidingPinion"]
            for sign in (-1, 1):
                angle = stem + sign * 0.06 * (2 * np.pi / 12)
                c, s = np.cos(angle), np.sin(angle)
                obj["slider"].setRotation(np.array([[1, 0, 0], [0, c, -s], [0, s, c]]))
                wind = gap(obj["slider"], obj["windingPinion"]) <= 0
                setting = gap(obj["slider"], obj["settingGear"]) <= 0
                assert not (wind and setting), label
                phases[label].append(int(setting) - int(wind))

    for (a, b), values in ranges.items():
        print(a, "/", b, len(values), min(values), max(values))

    for gear in ("windingPinion", "settingGear"):
        assert min(ranges["slider", gear])[0] > 0
    for prefix in ("pull", "in"):
        order = range(33) if prefix == "pull" else reversed(range(33))
        sweep = np.array([phases[f"{prefix}{i}"] for i in order])
        assert (sweep[0] == -1).all() and (sweep[-1] == 1).all()
        assert (np.diff(sweep, axis=0) >= 0).all()
        neutral = np.flatnonzero((sweep == 0).all(axis=1))
        assert len(neutral) > 0
        print(prefix, "neutral in both directions (indexed from wind)", neutral)
    # Hand setting slips the cannon against the held train. The watch
    # resumes as the stop withdraws, including on an ordinary insertion.
    hold = [controls[f"set{i}"]["rotation"] for i in range(66)]
    for key in ("balance", "fourth", "center", "windingWheel"):
        assert all(p[key] == hold[0][key] for p in hold), key
    assert np.isclose(hold[-1]["cannon"] - hold[0]["cannon"], np.pi / 2)
    assert controls["in16"]["rotation"]["fourth"] > hold[0]["fourth"]

    # A small radial gap at the groove floor cannot establish availability
    # of either axial thrust face. Check both throughout the stroke.
    missing = []
    for name in ("winding shoulder", "setting shoulder", "floor"):
        values = centered["toe", name]
        assert min(values)[0] > 0.005, name
        if name == "floor":
            assert max(values)[0] < 0.016
        elif max(values)[0] >= 0.012:
            missing.append(name)
    for pair in (("toe", "stem"), ("toe", "settingGear"), ("stop body", "balance")):
        assert min(ranges[pair])[0] > 0.005, pair
    for pair in (("follower", "flank"), ("follower", "return"), ("journal", "plate")):
        assert 0 < min(ranges[pair])[0] <= max(ranges[pair])[0] < 0.014, pair
    for name in ("winding shoulder", "setting shoulder"):
        values = centered["blank", name]
        assert 0.005 < min(values)[0] <= max(values)[0] < 0.020, name
    for rider in ("toe", "blank"):
        for face in ("winding shoulder", "setting shoulder"):
            assert min(ranges[rider, face])[0] > 0
        for name in ("floor", "stem"):
            assert min(ranges[rider, name])[0] > 0.005
    # Two quarter-film support errors and the allowance for float export.
    assert max(ranges["follower", "return"])[0] < 0.000152
    assert max(ranges["follower", "flank"])[0] < 0.000126
    assert max(ranges["toe", "floor"])[0] < 0.016
    assert min(ranges["tip", "plate"])[0] > 0.005
    assert min(ranges["tip", "balance"])[0] > 0
    rim = {key: value for value, key in ranges["tip", "balance"]}
    assert all(
        0.000098 < rim[key] <= 0.000152
        for key in rim if key.startswith("set") or key in ("pull32", "in0")
    )
    assert all(rim[key] > 0.4 for key in rim if key.startswith("wind"))

    # The independent assembly projection covers the complete stroke.
    # The rendered gap may vary slightly with the faceted rim, but the
    # stationary post and direction of the rocker must never switch.
    assert all("balanceStop" not in pose["translation"] for pose in controls.values())
    for prefix, sign in (("pull", 1), ("in", -1)):
        labels = [f"{prefix}{i}" for i in range(33)]
        angles = [controls[k]["rotation"]["balanceStop"] for k in labels]
        centered_angles = [stock[k]["rotation"]["balanceStop"] for k in labels]
        assert (np.diff(centered_angles) * sign > 0).all()
        # Free play on the reversal, then uninterrupted motion.
        step = np.diff(angles) * sign
        assert np.all(step[:5] == 0) and np.all(step[5:] > 0)
        assert (np.diff([rim[k] for k in labels]) * sign < 0.004).all()
    move(controls["pull0"])
    for face in ("winding shoulder", "setting shoulder"):
        assert gap(obj[face], obj["floor"]) <= 0, face
    assert gap(obj["blank"], obj["tip"]) <= 0
    assert gap(obj["blank"], obj["journal"]) <= 0
    # Catch a missing receiver, floating shaft or absent floor. Each
    # displacement starts from the true centre and moves only the journal.
    for offset in (
        [0.022, 0, 0],
        [-0.022, 0, 0],
        [0, 0.022, 0],
        [0, -0.022, 0],
        [0, 0, -0.012],
    ):
        obj["journal"].setTranslation(pivot + offset)
        assert gap(obj["journal"], obj["plate"]) <= 0, offset

    # Counterfactual overtravel in either direction must hit the intended
    # shoulder before the opposite shoulder or the groove floor.
    misses = []
    for label in ("pull0", "pull16", "pull32", "in16", "in32"):
        move(stock[label])
        assert gap(obj["toe"], obj["blade"]) <= 0
        for sign, side, other in (
            (-1, "winding shoulder", "setting shoulder"),
            (1, "setting shoulder", "winding shoulder"),
        ):
            obj["blank"].setTranslation(pivot + [sign * 0.020, 0, 0])
            assert gap(obj["blank"], obj[side]) <= 0, (label, side)
            assert (
                gap(obj["blank"], obj[other]) > 0
                and gap(obj["blank"], obj["floor"]) > 0
            )
            obj["toe"].setTranslation(origin["yoke"] + [sign * 0.012, 0, 0])
            if gap(obj["toe"], obj[side]) > 0:
                misses.append((label, side))
            assert gap(obj["toe"], obj[other]) > 0 and gap(obj["toe"], obj["floor"]) > 0
    print("Missed thrust faces after 0.012 model mm overtravel", len(misses), "of 10")
    move(controls["pull32"])
    center = pivot + obj["tip"].getRotation() @ (tip.bounds.mean(axis=0) - pivot)
    direction = origin["balance"] - center
    direction[2] = 0
    direction /= np.linalg.norm(direction)
    for name in ("tip", "stop body"):
        obj[name].setTranslation(obj[name].getTranslation() + 0.012 * direction)
    assert gap(obj["tip"], obj["balance"]) <= 0
    assert gap(obj["stop body"], obj["balance"]) > 0
    print("Forced stop overtravel hits only the model tip")
    if missing or misses:
        raise ValueError(
            f"Yoke cannot reach both axial shoulders within 0.012 model mm: {missing}, {misses}"
        )

    check_reversals(move, obj, toe, blank, origin)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--old-toe", action="store_true")
    parser.add_argument("--rigid-return", action="store_true")
    args = parser.parse_args()
    check(args.model, args.old_toe, args.rigid_return)
