"""Independent contact drive of the 3861 stop. Run from repository root.

Require assembly.py dependencies, SciPy and Shapely. Use the selector's actual
pinion roll, crown travel, balance phase and gear angles. Recompute the other
coordinates by seating the exported parts. Pass --tilt to test the rigid post
in its seat. Use --reference-458 with the old GLB to reproduce both
counterexamples and the former separation certificates. No general solution for the forces is implied.
"""

import argparse
import json
import subprocess
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from groove_sweep import shoulder
from keyless_contact import gap, groove_surfaces, pieces
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation
from shapely.geometry import MultiPoint, Point
from shapely.ops import polygonize


def turn(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def components(scene):
    def group(name):
        return list(pieces(scene, name))

    stem = sorted(
        (m for m in group("stem") if m.extents[1] > 1.2), key=lambda m: m.bounds[0, 0]
    )
    outer, inner = stem
    lever = group("settingLever")
    (stud,) = [m for m in lever if m.extents[2] > 1.5]
    (flank,) = [m for m in lever if m.extents[1] > 4]
    yoke = group("yoke")
    (toe,) = [m for m in yoke if m.extents[2] > 1]
    (follower,) = [
        m for m in yoke if m.extents[1] < 0.5 and 2 < m.bounds.mean(axis=0)[1] < 3
    ]
    slider = group("slidingPinion")
    winding, setting, floor = groove_surfaces(slider)
    stop = group("balanceStop")
    (horn,) = [m for m in stop if m.extents[0] > 5]
    (tip,) = [m for m in stop if m.bounds[1, 2] > 1]
    return {
        "stem": {"outer": outer, "inner": inner},
        "settingLever": {"stud": stud, "flank": flank},
        "yoke": {"toe": toe, "follower": follower},
        "slidingPinion": {
            "winding": winding,
            "setting": setting,
            "floor": floor,
            "slider": trimesh.util.concatenate(slider),
        },
        "balanceStop": {"horn": horn, "tip": tip},
        **{
            g: {g: trimesh.util.concatenate(group(g))}
            for g in ("balance", "settingGear", "windingPinion")
        },
    }


def journal_limit(scene, pivot):
    """Overestimate lateral post float. Keep the journal parallel to Z."""

    def contour(group):
        rings = []
        for mesh in pieces(scene, group):
            if not mesh.bounds[0, 2] < -1.03 < mesh.bounds[1, 2]:
                continue
            cut = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, -1.03])
            lines = (cut - pivot)[:, :, :2].round(6).tolist()
            for polygon in polygonize(lines):
                if polygon.contains(Point(0, 0)):
                    rings.append(polygon.exterior)
        (ring,) = rings
        return ring

    journal = contour("balanceStop").distance(Point(0, 0))
    hole = np.linalg.norm(np.asarray(contour("plate").coords), axis=1).max()
    # Inflate the enclosing disk and shrink the inscribed disk to
    # allow for rounding both contours to 1e-6 mm.
    return hole - journal + 2e-6


def tilt_limit(scene, pivot, play):
    """Tilt about the bore section at Z −1.03 with no axial lift."""
    # A continuous path from the installed state must cross this thin
    # horizontal section of plate just below the boss to tilt any further.
    z = -1.00001
    ring = Point(0, 0).buffer(0.4).difference(Point(0, 0).buffer(0.25))
    support = False
    for mesh in pieces(scene, "plate"):
        if mesh.bounds[0, 2] < z < mesh.bounds[1, 2]:
            cut = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
            lines = (cut - pivot)[:, :, :2].round(6).tolist()
            support |= any(poly.contains(ring) for poly in polygonize(lines))
    assert support
    parts = list(pieces(scene, "balanceStop"))
    (boss,) = [m for m in parts if 0.6 < m.extents[0] < 0.7]
    bottom = boss.bounds[0, 2]
    foot = boss.vertices[boss.vertices[:, 2] == bottom, :2] - pivot[:2]
    inner = MultiPoint(foot).convex_hull.exterior.distance(Point(0, 0))
    # The low side drops by at least inner * sin(tilt). The centre
    # itself can only drop because it is above the pivot section.
    sine = (bottom - z + 1e-6) / inner
    assert sine < 0.022 and play < 0.011
    # At this limit the low corner is strictly inside the checked ring.
    assert inner > 0.32 and np.linalg.norm(foot, axis=1).max() < 0.34
    # An oblique cut through a straight journal expands its section
    # along the tilt direction. Ensure it cannot reach either bevel.
    (journal,) = [m for m in parts if m.bounds[0, 2] < -1]
    a, b = np.unique(journal.vertices[:, 2])[1:-1]
    radius = np.linalg.norm(journal.vertices[:, :2] - pivot[:2], axis=1).max()
    assert radius * np.tan(np.arcsin(sine)) < min(-1.03 - a, b + 1.03)
    print("Upper tilt limit without lift (degrees)", np.degrees(np.arcsin(sine)))
    return sine


def check_float(scene, meshes, pivot, axis, radius, end, center, cone, tilt=False):
    """Can lateral journal play close both contacts anywhere in the stroke?"""
    play = journal_limit(scene, pivot)
    blade = meshes["balanceStop"]["horn"]
    tip = meshes["balanceStop"]["tip"].vertices - pivot
    v = blade.vertices - pivot
    plane, intercept, slope, extent, _, _ = cone
    # One separating normal is enough. Align it with the arm's high
    # face at the nominal full pull using the two long edges.
    top = tip[tip[:, 2] > 1.65] @ turn(end).T
    _, axes = np.linalg.eigh(np.cov(np.unique(top[:, :2], axis=0).T))
    n = axes[:, 0]
    n *= np.sign(n @ (axis - pivot)[:2])
    # Include the free-play probes on each end. Bound each vertex's
    # departure from the midpoint by its arc length in that half bin.
    sine = tilt_limit(scene, pivot, play) if tilt else 0
    shrink = 1 - np.sqrt(1 - sine**2)
    edges = np.linspace(-0.03, end + 0.03, 4001 if tilt else 1501)
    half = (edges[1] - edges[0]) / 2
    rh = np.linalg.norm(v[:, :2], axis=1)
    rt = np.linalg.norm(tip[:, :2], axis=1)
    dh, dt = rh * half, rt * half
    hh, ht = v[:, 2] + 1.03, tip[:, 2] + 1.03
    dy = dh + shrink * rh + sine * abs(hh)
    # Refine the supporting planes near the working edge of the flare.
    # Any of these nonnegative weights gives a valid separation test.
    slopes = np.linspace(0, 1, 11)
    if tilt:
        slopes = np.append(slopes, [0.12, 0.13, 0.14])
    supports = []
    for t in slopes:
        u = np.array([1, t * slope])
        b = (1 - t) * plane + t * intercept
        for weight in (0, 0.58 if tilt else 0.55):
            # Bound positive combinations for a common translation and
            # tilt. The norm is convex in the two lever heights.
            loss = play * np.linalg.norm(u - weight * n)
            if tilt:
                loss = loss + sine * np.maximum.reduce(
                    [
                        np.linalg.norm(hh[:, None] * u - weight * z * n, axis=1)
                        for z in (ht.min(), ht.max())
                    ]
                )
            supports.append((u, b, weight, loss))
    results = []
    for angle in edges[:-1] + half:
        rot = turn(angle).T
        # For tilt toward horizontal unit e the extra displacement is
        # h sin(a) e − (1−cos(a))(r·e)e. The extrema of (r·e)(u·e)
        # over e are (r·u ± |r||u|)/2. Include yaw error in both terms.
        proj = (tip @ rot)[:, :2] @ n
        g = (
            (axis - pivot)[:2] @ n - proj - radius - dt + shrink * (proj - dt - rt) / 2
        ).min()
        if g > play + sine * np.max(abs(ht)):
            continue
        r = (v @ rot)[:, :2]
        q = r + pivot[:2] - center[:2]
        faces = blade.faces[(q[:, 1] - dy)[blade.faces].min(axis=1) <= extent + play]
        bounds = []
        for u, b, weight, loss in supports:
            norm = np.linalg.norm(u)
            f = q @ u + b - dh * norm - shrink * (r @ u + (rh + dh) * norm) / 2
            bound = f + weight * g - loss
            bounds.append(bound[faces].min(axis=1))
        results.append(np.max(bounds, axis=0).min())
    print(
        "Post float upper bound and minimum separation certificate", play, min(results)
    )
    assert min(results) > 0


def check(scene, poses, replay=None, tilt=False, reference=False):
    meshes = components(scene)
    origin = {g: scene.graph[g][0][:3, 3] for g in meshes}
    bodies = {
        name: fcl.CollisionObject(shape(m.vertices - origin[g], m.faces))
        for g, parts in meshes.items()
        for name, m in parts.items()
    }

    def distance(a, b):
        return gap(bodies[a], bodies[b])

    def position(p):
        for g, parts in meshes.items():
            xyz = origin[g].copy()
            if g in p["translation"]:
                xyz[:2] = p["translation"][g]
            if g in p["axial"]:
                c, s = np.cos(p["axial"][g]), np.sin(p["axial"][g])
                rot = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
            else:
                rot = turn(p["rotation"][g])
            for name in parts:
                bodies[name].setRotation(rot)
                bodies[name].setTranslation(xyz)

    def slide(name, x):
        bodies[name].setTranslation(np.array([x, *origin["slidingPinion"][1:]]))

    def seat(name, target, start, step, rotate=turn):
        # Bracket the adjacent flank in a small angular or axial window
        # around the viewer pose. Keep the free endpoint of each bracket.
        def clear(q):
            if name in meshes["slidingPinion"]:
                slide(name, q)
            else:
                bodies[name].setRotation(rotate(q))
            return (
                fcl.collide(
                    bodies[name],
                    bodies[target],
                    fcl.CollisionRequest(),
                    fcl.CollisionResult(),
                )
                == 0
            )

        lo, hi = start - step, start + step
        assert clear(lo) and not clear(hi), (name, target, start, step)
        for _ in range(21):
            mid = (lo + hi) * 0.5
            if clear(mid):
                lo = mid
            else:
                hi = mid
        assert clear(lo) and distance(name, target) < 2e-7
        return lo

    pulled = max(poses, key=lambda p: p["translation"]["slidingPinion"][0])
    position(pulled)
    angle = pulled["rotation"]["balanceStop"]
    x = pulled["translation"]["slidingPinion"][0]
    axis = origin["balance"]
    pivot = origin["balanceStop"]
    radius = np.linalg.norm(
        (meshes["balance"]["balance"].vertices - axis)[:, :2], axis=1
    ).max()
    # Enclose even the bevels of the complete upright by projection.
    hull = MultiPoint(
        (meshes["balanceStop"]["tip"].vertices - pivot)[:, :2]
    ).convex_hull

    def cylinder(a):
        return hull.distance(Point(((axis - pivot) @ turn(a))[:2])) - radius

    nominal = distance("tip", "balance")
    print("Playback gap to cylinder and held mesh", cylinder(angle), nominal)
    base = origin["slidingPinion"]
    if reference:
        lower = seat("horn", "winding", angle, -0.01)
        upper = seat("horn", "setting", angle, 0.01)
        bodies["tip"].setRotation(turn(lower))
        direct = distance("tip", "balance")
        smooth = brentq(cylinder, angle, upper)
        hit = seat("tip", "balance", angle, 0.005)
        assert lower < angle < smooth < hit < upper
        assert 0 < cylinder(angle) <= nominal < cylinder(lower) <= direct
        print("Direct shoulder gap to cylinder and held mesh", cylinder(lower), direct)
        print(
            "Angular offsets (deg), pulling shoulder, cylinder, mesh, return shoulder",
            np.degrees(np.array([lower, smooth, hit, upper]) - angle),
        )

        # At cylinder tangency every blade triangle must still be to the
        # right of the winding shoulder, for ANY slider roll. Support the
        # bevel by the same cone as groove_sweep. Radius >= signed Y.
        cone = shoulder(meshes["slidingPinion"]["winding"], -1, base, 0.35)
        plane, intercept, slope, extent, _, _ = cone
        check_float(scene, meshes, pivot, axis, radius, angle, [x, *base[1:]], cone)
        blade = meshes["balanceStop"]["horn"]
        v = (blade.vertices - pivot) @ turn(smooth).T + pivot - [x, *base[1:]]
        faces = blade.faces[v[blade.faces, 1].min(axis=1) <= extent]
        # A different supporting plane may separate each triangle.
        supports = [
            ((1 - t) * plane + t * (intercept + slope * v[:, 1]) + v[:, 0])[faces].min(
                axis=1
            )
            for t in np.linspace(0, 1, 21)
        ]
        bound = np.max(supports, axis=0).min()
        bodies["horn"].setRotation(turn(hit))
        for part in ("floor", "setting", "winding"):
            assert distance("horn", part) > 0
        required = seat("winding", "horn", x, 0.025)
        slide("slider", required)
        print(
            "Extra slider travel, all-roll bound at cylinder and held-mesh sample",
            bound,
            required - x,
        )
        assert 0.011 < bound <= required - x
        assert distance("toe", "winding") <= 0
        assert distance("slider", "settingGear") <= 0

        # The original overtravel witness above is for one setting phase.
        # Re-seat the horn at the same held rim across a full dog pitch.
        # Roll both gears together so their relative tooth phase is preserved.
        if replay is not None:
            stops = []
            for delta in np.arange(360) * (np.pi / 6) / 360:
                phase = pulled["axial"]["slidingPinion"] + delta
                c, s = np.cos(phase), np.sin(phase)
                for name in ("slider", "winding"):
                    bodies[name].setRotation(np.array([[1, 0, 0], [0, c, -s], [0, s, c]]))
                bodies["settingGear"].setRotation(
                    turn(pulled["rotation"]["settingGear"] - delta * 12 / 14)
                )
                slide("slider", x)
                assert distance("slider", "settingGear") > 0
                limit = seat("winding", "horn", x, 0.025)
                slide("slider", limit)
                stops.append(
                    [
                        limit - x,
                        distance("toe", "winding"),
                        distance("slider", "settingGear"),
                    ]
                )
            stops = np.array(stops)
            print("Required overtravel", stops[:, 0].min(), stops[:, 0].max())
            print("Toe and setting wheel interference", (stops[:, 1:] <= 0).sum(axis=0))
            print("Largest setting gap after overtravel", stops[:, 2].max())
            assert np.all(stops[:, 0] >= bound)
            assert np.all(stops[:, 1] <= 0)
            # The gear alone cannot exclude overtravel for every phase.
            assert 0 < (stops[:, 2] <= 0).sum() < len(stops)
            poses = replay

    else:
        # Measure the active and opposing shoulders separately. A
        # free post can still turn between these angular limits.
        lower = seat("horn", "winding", angle, -0.01)
        upper = seat("horn", "setting", angle, 0.01)
        smooth = brentq(cylinder, angle, upper)
        hit = seat("tip", "balance", angle, 0.005)
        print("Pull, playback, tangent, held rim, return", lower, angle, smooth, hit, upper)
        assert lower < angle < smooth < hit < upper
        assert 0 < cylinder(angle) <= nominal < 0.005
        if replay is not None:
            poses = replay

    # Retain a loose coordinate until the opposing surface reaches it.
    # Start at the end of a preceding insertion. Assume the existing
    # yoke spring can keep the follower against the flank. No such
    # assumption for the horn, slider or stem stud.
    # Bound possible axial engagement independently of the controller.
    # The rotating setting wheel can bring any of its tips to the left.
    slide_mesh = meshes["slidingPinion"]["slider"]
    dogs = meshes["windingPinion"]["windingPinion"]
    gear = meshes["settingGear"]["settingGear"]
    center = origin["settingGear"]
    outer = np.linalg.norm((gear.vertices - center)[:, :2], axis=1).max()
    leave = dogs.bounds[1, 0] - slide_mesh.bounds[0, 0]
    enter = center[0] - outer - slide_mesh.bounds[1, 0]
    previous = None
    trace = []
    phase_gaps = []
    for p in poses:
        position(p)
        lift = p["rotation"]["settingLever"]
        yoke = p["rotation"]["yoke"]
        slider = p["translation"]["slidingPinion"][0]
        stop = p["rotation"]["balanceStop"]

        def play(i, low, high, previous=previous):
            assert low < high
            if previous is None:
                return low if i == 0 else high
            return np.clip(previous[i], low, high)

        lever = play(
            0, seat("stud", "outer", lift, -0.01), seat("stud", "inner", lift, 0.01)
        )
        bodies["stud"].setRotation(turn(lever))
        bodies["flank"].setRotation(turn(lever))
        follower = seat("follower", "flank", yoke, -0.01)
        bodies["toe"].setRotation(turn(follower))
        x = play(
            1,
            seat("setting", "toe", slider, -0.05),
            seat("winding", "toe", slider, 0.05),
        )
        for name in meshes["slidingPinion"]:
            slide(name, x)
        horn = play(
            2, seat("horn", "winding", stop, -0.03), seat("horn", "setting", stop, 0.03)
        )
        for name in meshes["balanceStop"]:
            bodies[name].setRotation(turn(horn))
        for a, others in (
            ("stud", ("inner", "outer")),
            ("toe", ("setting", "winding", "floor")),
            ("horn", ("setting", "winding", "floor")),
            ("slider", ("settingGear", "windingPinion")),
        ):
            for b in others:
                assert distance(a, b) > 0, (p["segment"], p["ms"], a, b)
        # A nonintegral phase at both ends is only admissible between
        # meshes. Check both the commanded slide and the seated one.
        roll = p["axial"]["slidingPinion"]
        wind = 12 * (roll - p["axial"]["windingPinion"])
        setting = 12 * roll + 14 * p["rotation"]["settingGear"]
        if min(abs(np.sin(wind / 2)), abs(np.sin(setting / 2))) > 1e-9:
            for pos in (slider, x):
                travel = pos - base[0]
                phase_gaps.append([travel - leave, enter - travel])
        if p["segment"] == 3:
            # Retain purchase in the setting teeth at this reduced depth.
            for sign in (-1, 1):
                phase = p["axial"]["slidingPinion"] + sign * 0.06 * np.pi / 6
                c, s = np.cos(phase), np.sin(phase)
                bodies["slider"].setRotation(
                    np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
                )
                assert distance("slider", "settingGear") <= 0
        previous = lever, x, horn
        trace.append(
            [
                p["segment"],
                p["ms"],
                lever,
                x,
                horn,
                x - slider,
                cylinder(horn),
                distance("tip", "balance"),
            ]
        )

    print("Axial phase limits", leave, enter, "probes", len(phase_gaps))
    assert phase_gaps
    minimum = np.min(phase_gaps, axis=0)
    print("Minimum space for changing phase, dogs and setting teeth", minimum)
    assert np.all(minimum > 0)
    rows = np.array(trace)
    assert len(rows) == 812
    print(
        "Minimum coupled gap to cylinder and held/moving mesh", rows[:, 6:].min(axis=0)
    )
    assert np.all(rows[:, 6] <= rows[:, 7] + 1e-7)
    if reference:
        assert rows[:, 6].min() > direct
    else:
        held = rows[rows[:, 0] == 3]
        print("Dwell cylinder range", held[:, 6].min(), held[:, 6].max())
        actual = np.array([[p["rotation"]["settingLever"], p["translation"]["slidingPinion"][0],
                            p["rotation"]["balanceStop"]] for p in poses])
        deviation = np.max(np.abs(actual - rows[:, 2:5]), axis=0)
        print("Max playback deviation from independently seated linkage", deviation)
        assert np.all(deviation < [0.00006, 0.0007, 0.0003])
        assert rows[:, 6].min() > 0
        assert held[:, 6].max() < 0.0015
        assert np.max(rows[:, 7] - rows[:, 6]) < 0.000052
    for i in range(7):
        section = rows[rows[:, 0] == i]
        print(
            "Segment", i, "last slider offset, cylinder and mesh gaps", section[-1, 5:]
        )
        if i == 3:
            print("Dwell mesh gap range", section[:, 7].min(), section[:, 7].max())
            continue
        # Detect onset of macroscopic motion, ignoring facet jitter.
        changes = np.abs(section[:, 2:5] - section[0, 2:5]) > 1e-5
        assert changes.any(axis=0).all()
        onset = section[changes.argmax(axis=0), 1]
        print("First lever, pinion and stop movement (ms)", onset)
        assert 0 < onset[0] <= onset[1] <= onset[2]

    if not tilt:
        return rows
    if not reference:
        from stop_bearing import check as check_bearing
        check_bearing(MODEL)
        return

    position(pulled)
    nominal = pulled["translation"]["slidingPinion"][0]
    coupled = rows[poses.index(pulled), 3]
    check_float(
        scene, meshes, pivot, axis, radius, angle, [coupled, *base[1:]], cone, tilt=True
    )

    # Falsify stronger claims by finding contacts once one condition
    # at a time is removed. These configurations prescribe the tilt.
    for group in ("plate", "bridge", "balanceStop"):
        mesh = trimesh.util.concatenate(list(pieces(scene, group)))
        ref = pivot if group == "balanceStop" else np.zeros(3)
        bodies[group] = fcl.CollisionObject(shape(mesh.vertices - ref, mesh.faces))

    # Grant an arbitrary point reaction anywhere on the post or
    # its boss. Compare its available arm to the minimum moment from
    # the two measured contact normals per unit sum of their forces.
    post = [m for m in pieces(scene, "balanceStop") if m.extents[0] < 0.7]
    origin_z = np.array([0, 0, -1.03])
    arm = np.linalg.norm(
        trimesh.util.concatenate(post).vertices - pivot - origin_z, axis=1
    ).max()

    def witness(x, lift, azimuth):
        for name in meshes["slidingPinion"]:
            slide(name, x)
        az = np.radians(azimuth)
        direction = np.array([-np.cos(az), np.sin(az), 0])

        def reaches_rim(beta):
            lean = Rotation.from_rotvec(beta * direction).as_matrix()
            shift = pivot + origin_z - lean @ origin_z + [0, 0, lift]
            bodies["horn"].setTranslation(shift)
            yaw = seat("horn", "winding", angle, -0.03, lambda a: lean @ turn(a))
            for part in ("tip", "balanceStop"):
                bodies[part].setRotation(lean @ turn(yaw))
                bodies[part].setTranslation(shift)
            return distance("tip", "balance") <= 0

        lo, hi = 0, 0.04
        assert not reaches_rim(lo) and reaches_rim(hi)
        for _ in range(25):
            mid = (lo + hi) / 2
            if reaches_rim(mid):
                hi = mid
            else:
                lo = mid
        assert not reaches_rim(lo) and distance("tip", "balance") < 2e-7
        for part in ("plate", "bridge", "setting", "floor"):
            assert distance("balanceStop", part) > 0
        print(
            "Slider X, lift, tilt (degrees), unsupported gap to plate",
            x,
            lift,
            np.degrees(lo),
            distance("balanceStop", "plate"),
        )

        def moment(part, other):
            result = fcl.DistanceResult()
            request = fcl.DistanceRequest(enable_nearest_points=True)
            gap = fcl.distance(bodies[part], bodies[other], request, result)
            assert 0 < gap < 2e-7
            a, b = result.nearest_points
            normal = (a - b) / np.linalg.norm(a - b)
            return np.cross(a - pivot - origin_z - [0, 0, lift], normal)

        horn = moment("horn", "winding")
        delta = moment("tip", "balance") - horn
        ratio = np.clip(-(horn @ delta) / (delta @ delta), 0, 1)
        required = np.linalg.norm(horn + ratio * delta)
        print("Minimum arm for those normals and maximum post radius", required, arm)
        assert required > arm

    witness(nominal, 0, 40)
    witness(coupled, 0.006, 20)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offset",
        action="store_true",
        help="repeat at 145 seconds and probe 360 overtravel phases",
    )
    parser.add_argument(
        "--tilt", action="store_true", help="test tilt with and without axial lift"
    )
    parser.add_argument("--reference-458", type=Path, help="original 4256c0c GLB")
    args = parser.parse_args()
    script = Path(__file__).with_name("selector_reversals.mjs")
    reference = args.reference_458 is not None
    command = ["node", script, "--drive"]
    if reference:
        command.append("--centred")
    poses = json.loads(subprocess.check_output(command))
    scene = trimesh.load_scene(args.reference_458 or MODEL, process=False)
    check(scene, poses, tilt=args.tilt, reference=reference)
    if args.offset:
        replay = json.loads(subprocess.check_output([*command, "--offset"]))
        check(scene, poses, replay, reference=reference)
