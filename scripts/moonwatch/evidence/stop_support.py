"""Check local seated seconds-stop trials. Run from the repository root.

All lengths are model mm. Test local static force balance at measured mesh
normals. The trial poses, friction coefficients and virtual velocities do
not set the viewer's motion.
"""

import argparse
import json
import subprocess
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from keyless_contact import gap, pieces
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from stop_drive import components, turn


class Unseated(RuntimeError):
    """The local iteration did not reach the requested set of contacts."""


def contacts(bodies, pairs, center):
    """Closest points on the lever and unit normals into it."""
    samples = []
    for name, support in pairs:
        result = fcl.DistanceResult()
        request = fcl.DistanceRequest(enable_nearest_points=True)
        d = fcl.distance(bodies[name], bodies[support], request, result)
        assert d > 0, (name, support, d)
        a, b = result.nearest_points
        samples.append(np.r_[d, a - center, (a - b) / np.linalg.norm(a - b)])
    data = np.array(samples)
    return data[:, 0], data[:, 1:4], data[:, 4:]


def project(bodies, pairs, pivot, center, angle, azimuth, deep=False, seed=None):
    """Seat five surfaces while fixing the azimuth of the journal shift."""
    az = np.radians(azimuth)
    # Unknowns are radial shift, lift, lean X, lean Y, and yaw from the
    # prescribed pose. Start short of each face on this branch of solutions.
    directions = np.vstack([[np.cos(az), np.sin(az), 0, 0, 0, 0], np.eye(6)[2:]])
    q = np.array([0.006, 0.006, -0.031, 0.0109, -0.017]) @ directions
    if deep:
        # Seed inside the upper and lower bore, with the arm clear
        # of the balance. Do not carry over the short post's tilt.
        q = np.array([0.00022, 0.0003, 0, 0, -0.00005]) @ directions
    if seed is not None:
        q = np.asarray(seed) @ directions
    # Both angular components of the lean refer to the fixed frame.

    def rotation(v):
        lean = Rotation.from_rotvec([v[3], v[4], 0])
        return lean * Rotation.from_rotvec([0, 0, angle + v[5]])

    def place(v):
        matrix = rotation(v).as_matrix()
        shift = center + v[:3] - matrix @ (center - pivot)
        for name in ("horn", "tip", "journal", "boss", "balanceStop"):
            if deep and name == "boss":
                continue
            bodies[name].setRotation(matrix)
            bodies[name].setTranslation(shift)

    return iterate(bodies, pairs, center, rotation, place, q, directions)


def iterate(bodies, pairs, center, rotation, place, q, directions):
    """Find one contact per free coordinate, approaching from outside."""
    place(q)
    # Use the free side of each face to estimate its normal.
    goal = 2e-7
    for _ in range(20):
        d, r, n = contacts(bodies, pairs, center)
        if max(abs(d - goal)) < 1e-9:
            return q, r, n
        # Unit angular rates of the composed rotations, in world axes.
        inverse = rotation(q).inv()
        rates = np.array(
            [
                (rotation(q + axis * 1e-7) * inverse).as_rotvec() / 1e-7
                for axis in np.eye(6)[3:]
            ]
        )
        jacobian = np.c_[n, np.cross(r - q[:3], n) @ rates.T] @ directions.T
        step = np.linalg.solve(jacobian, goal - d) @ directions
        for _ in range(20):
            place(q + step)
            if all(gap(bodies[a], bodies[b]) > 0 for a, b in pairs):
                q += step
                break
            step *= 0.5
        else:
            raise Unseated("Seated stop iteration crossed a face")
    raise Unseated("Seated stop failed to converge")


def work(r, n, velocity, spin, cap, radius=0, slip=None):
    """Minimum virtual power per unit normal load at each trial contact."""
    u = velocity + np.cross(spin, r)
    # A force n + t has t perpendicular to n and |t| <= cap. The worst
    # tangential power is attained directly opposite the tangent velocity.
    loss = np.linalg.norm(np.cross(u, n), axis=1)
    if slip is not None:
        # For an imposed sliding direction at the horn, permit any
        # coefficient from zero to the cap, but no opposing direction.
        loss[2] = max(0, -u[2] @ slip)
    # Moving a force anywhere within radius of its point can lose at most
    # this much power, provided its normal and friction cone are unchanged.
    margin = radius * np.linalg.norm(spin) * np.hypot(1, cap)
    return (u * n).sum(axis=1) - cap * loss - margin


def torque(r, n, axis, cap, drag=None, *, strict=False):
    """Construct balanced loads at rest using inscribed friction polygons."""
    tangent = np.eye(3)[np.abs(n).argmin(axis=1)]
    tangent -= n * (n * tangent).sum(axis=1, keepdims=True)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    side = np.cross(n, tangent)
    theta = (np.arange(64) * np.pi / 32)[:, None]
    f = n[:, None] + cap * (
        tangent[:, None] * np.cos(theta) + side[:, None] * np.sin(theta)
    )
    # In the sliding trial every generator at the horn has the same
    # direction. Only its nonnegative normal force is unknown.
    if drag is not None:
        assert abs(n[2] @ drag) < 1e-10 and np.linalg.norm(drag) <= cap
        f[2] = n[2] + drag
    # Normalize the sum of all normal loads to one. Optimize torque on
    # the balance about its staff. Only the tip contacts the rim.
    matrix = np.concatenate([f, np.cross(r[:, None], f)], axis=2).reshape(-1, 6)
    target = np.zeros(f.shape[:2])
    target[3] = np.cross(r[3] - axis, -f[3])[:, 2]
    torques = []
    for sign in (1, -1):
        eq = np.c_[matrix, np.ones(len(matrix))].T
        objective = sign * target.ravel()
        extra = {}
        if strict:
            # Torque extrema may completely unload a support. Instead
            # maximize the least of all normal loads and the requested
            # signed torque divided by the contact radius. The added
            # variable is determined by equilibrium, not a preload.
            radius = np.linalg.norm((r[3] - axis)[:2])
            groups = np.repeat(np.eye(len(r)), len(theta), axis=1)
            bounds = np.vstack([-groups, objective / radius])
            extra = {
                "A_ub": np.c_[bounds, np.ones(len(bounds))],
                "b_ub": np.zeros(len(bounds)),
            }
            eq = np.c_[eq, np.zeros(7)]
            objective = np.r_[np.zeros(len(matrix)), -1.0]
        solution = linprog(
            objective,
            A_eq=eq,
            b_eq=[0, 0, 0, 0, 0, 0, 1],
            method="highs",
            options={"primal_feasibility_tolerance": 1e-9},
            **extra,
        )
        assert solution.success
        weights = solution.x[:len(matrix)].reshape(target.shape)
        assert weights.min() >= -1e-10 and abs(weights.sum() - 1) < 1e-8
        loads = (weights[:, :, None] * f).sum(axis=1)
        assert np.linalg.norm(loads.sum(axis=0)) < 1e-8
        assert np.linalg.norm(np.cross(r, loads).sum(axis=0)) < 1e-8
        normal = np.sum(loads * n, axis=1)
        assert normal[2] > 0 and normal[3] > 0
        assert np.all(np.linalg.norm(np.cross(n, loads), axis=1) <= cap * normal + 1e-8)
        if drag is not None:
            assert np.linalg.norm(loads[2] - normal[2] * (n[2] + drag)) < 1e-8
        torques.append(np.cross(r[3] - axis, -loads[3])[2])
        if strict:
            bound = solution.x[-1]
            assert bound > 1e-8 and min(normal) >= bound - 1e-8
            assert -sign * torques[-1] >= (bound - 1e-8) * radius
    assert torques[0] < 0 < torques[1]
    return torques


def seat(bodies, driver, target, free, crossed, move):
    """Bracketing convention of stop_drive. Retain the free side."""

    def clear(value):
        move(value)
        return gap(bodies[driver], bodies[target]) > 0

    assert clear(free) and not clear(crossed)
    for _ in range(25):
        mid = (free + crossed) / 2
        if clear(mid):
            free = mid
        else:
            crossed = mid
    assert clear(free) and gap(bodies[driver], bodies[target]) < 1e-8
    return free


def withdraw(bodies, slider):
    """Freeze the seated stop. Back the slider away at unchanged roll."""

    def slide(x):
        for name in ("winding", "setting", "floor", "slider"):
            bodies[name].setTranslation(np.r_[x, slider[1:]])

    x = slider[0]
    bank = seat(bodies, "setting", "horn", x, x - 0.035, slide)
    assert gap(bodies["winding"], bodies["horn"]) > 0
    # Seat the toe on the return flank independently. The stem and
    # return spring are outside this local displacement experiment.
    before = bodies["toe"].getRotation()
    angle = np.arctan2(before[1, 0], before[0, 0])
    for trial in np.linspace(x, bank, 17)[1:]:
        slide(trial)
        seat(
            bodies,
            "toe",
            "winding",
            angle,
            angle - 0.01,
            lambda value: bodies["toe"].setRotation(turn(value)),
        )
        for name in ("setting", "floor"):
            assert gap(bodies["toe"], bodies[name]) > 0
        for name in ("balanceStop", "settingGear", "windingPinion"):
            assert gap(bodies[name], bodies["slider"]) > 0
    bodies["toe"].setRotation(before)
    slide(x)
    return x - bank


def seated_stop(scene, bodies, pivot, axis, angle):
    """Use the first fully pulled balance phase and the coupled slider X."""
    center = pivot + [0, 0, -1.03]
    post = list(pieces(scene, "balanceStop"))
    (journal,) = [m for m in post if m.bounds[0, 2] < -1]
    (boss,) = [m for m in post if 0.6 < m.extents[0] < 0.7]
    for name, mesh in (("journal", journal), ("boss", boss)):
        bodies[name] = fcl.CollisionObject(shape(mesh.vertices - pivot, mesh.faces))
    pairs = [
        ("journal", "plate"),
        ("boss", "plate"),
        ("horn", "winding"),
        ("tip", "balance"),
        ("tip", "plate"),
    ]
    slider = bodies["winding"].getTranslation()
    samples = []
    for azimuth in (-40, -35, -30, -25, -20):
        q, r, n = project(bodies, pairs, pivot, center, angle, azimuth)
        assert q[0] > 0
        assert np.linalg.norm(q[:2]) < 0.011 and 0 < q[2] < 0.006
        for name in ("plate", "bridge", "slider", "balance", "setting", "floor"):
            assert gap(bodies["balanceStop"], bodies[name]) > 0
        assert gap(bodies["horn"], bodies["plate"]) > 0
        # Explicit separating twists. No combination of nonzero forces
        # in these cones has zero total moment AND zero total force.
        point = work(r, n, [-0.0293, 0.2794, 0.825], [1, 0.0263, 0.2402], 0.334)
        patch = work(r, n, [0, 0.29, 0.65], [1, 0, 0.245], 0.29, radius=0.05)
        # A sliding shoulder can drag the horn along the tangent of its
        # relative velocity only. Test the negative-X spin at this phase.
        relative = np.cross([-1, 0, 0], r[2] + center - slider)
        slip = relative - n[2] * (relative @ n[2])
        slip /= np.linalg.norm(slip)
        assert slip[2] < -0.99
        rolling = work(
            r, n, [-0.165, -0.0159, 0.0527], [1, -0.0765, 0.0926], 0.90, slip=slip
        )
        assert min(point.min(), patch.min()) > 0 and rolling[2] > 0
        low, high = torque(r, n, axis - center, 0.34)
        # Reverse the imposed slip. These are witnesses of feasibility,
        # not an estimate of either coefficient on the actual movement.
        reverse = torque(r, n, axis - center, 0.40, drag=-0.35 * slip)
        backoff = withdraw(bodies, slider)
        # Once the horn loses support, the same twist still separates
        # the four remaining cones even with the larger friction cap.
        assert np.all(rolling[[0, 1, 3, 4]] > 0)
        samples.append(
            [
                np.linalg.norm(q[:2]),
                q[2],
                np.degrees(np.linalg.norm(q[3:5])),
                point.min(),
                patch.min(),
                rolling.min(),
                low,
                high,
                backoff,
                *reverse,
            ]
        )
    return samples


def separation(r, n, cap, slip=None, *, drag=None):
    """Find a separating velocity and verify it on entire circular cones."""
    tangents = np.eye(3)[np.abs(n).argmin(axis=1)]
    tangents -= (tangents * n).sum(axis=1)[:, None] * n
    tangents /= np.linalg.norm(tangents, axis=1, keepdims=True)
    theta = (np.arange(32) * np.pi / 16)[:, None]
    forces = n[:, None] + cap / np.cos(np.pi / 32) * (
        tangents[:, None] * np.cos(theta) + np.cross(n, tangents)[:, None] * np.sin(theta)
    )
    if slip is not None:
        # With an imposed direction the sliding reaction at the
        # horn is confined to a segment even if drag is unknown.
        forces[2, ::2] = n[2]
        forces[2, 1::2] = n[2] + cap * slip
    if drag is not None:
        # A measured or trial sliding coefficient fixes the entire
        # reaction direction. Only its nonnegative magnitude is free.
        assert slip is None and abs(drag @ n[2]) < 1e-10
        forces[2] = n[2] + drag
    A = np.concatenate([forces, np.cross(r[:, None], forces)], axis=2)
    result = linprog(np.zeros(6), A_ub=-A.reshape(-1, 6),
                     b_ub=-np.ones(A.shape[0] * A.shape[1]), bounds=(None, None))
    assert result.success
    v = result.x / np.linalg.norm(result.x)
    margins = work(r, n, v[:3], v[3:], cap, slip=slip)
    if drag is not None:
        margins[2] = (v[:3] + np.cross(v[3:], r[2])) @ (n[2] + drag)
    assert min(margins) > 0
    return min(margins)


def supported(bodies, pivot, axis, angle, scan=False):
    """Resolve upper and lower journal reactions and the blind floor."""
    center = pivot + [0, 0, -1.03]
    pairs = [
        ("journal", "upper"),
        ("journal", "lower"),
        ("horn", "winding"),
        ("tip", "balance"),
        ("journal", "bed"),
    ]
    slider = bodies["winding"].getTranslation()
    rows = []
    bearings = range(-180, 180, 5) if scan else (-50, -45, -40, -35, -30)
    for azimuth in bearings:
        try:
            q, r, n = project(bodies, pairs, pivot, center, angle, azimuth, deep=True)
        except Unseated as error:
            if not scan:
                raise
            print("Unresolved bearing direction", azimuth, error)
            continue
        az = np.radians(azimuth)
        assert q[:2] @ [np.cos(az), np.sin(az)] > 0
        assert np.linalg.norm(q[:2]) < 0.011
        assert -0.007 < q[2] < 0
        for name in ("plate", "bridge", "slider", "balance", "setting", "floor"):
            assert gap(bodies["balanceStop"], bodies[name]) > 0
        margin = separation(r, n, 0.25)
        velocity = np.cross([1, 0, 0], r[2] + center - slider)
        tangent = velocity - n[2] * (n[2] @ velocity)
        slip = tangent / np.linalg.norm(tangent)
        # Test the two spin directions independently. A symmetric
        # friction cone at the horn overstates the available reactions.
        assert slip[2] > 0.99
        negative = separation(r, n, 0.5, -slip)
        positive = separation(r, n, 0.3, slip)
        if scan:
            rows.append([margin, negative, positive])
            continue
        low, high = torque(r, n, axis - center, 0.5)
        if azimuth == -40:
            # A counterexample at greater friction in the positive
            # direction. Verify the explicit reactions and both torques.
            torque(r, n, axis - center, 0.5, drag=0.4 * slip)
        backoff = withdraw(bodies, slider)
        rows.append([np.linalg.norm(q[:2]), q[2], np.degrees(np.linalg.norm(q[3:5])),
                     np.degrees(q[5]), margin, low, high, negative, positive, backoff])
    return rows


def inputs(reference=None):
    scene = trimesh.load_scene(reference or MODEL, process=False)
    script = Path("scripts/moonwatch/evidence/selector_reversals.mjs")
    cmd = ["node", script, "--roll"]
    if reference:
        cmd.append("--centred")
    poses = json.loads(subprocess.check_output(cmd))
    assert len(poses) == 16
    meshes = components(scene)
    for group in ("plate", "bridge", "balanceStop"):
        meshes.setdefault(group, {})[group] = trimesh.util.concatenate(
            list(pieces(scene, group))
        )
    if not reference:
        meshes["balanceStop"]["journal"], = [
            m for m in pieces(scene, "balanceStop") if m.bounds[0, 2] < -1
        ]
        # Use separate exported shells to recover distinct reactions.
        for name, z in (("upper", -1.0), ("lower", -1.10), ("bed", -1.864)):
            meshes["plate"][name], = [
                m for m in pieces(scene, "plate")
                if abs(m.bounds[1, 2] - z) < 1e-5 and m.extents[0] > 20
            ]
    centers = {g: scene.graph[g][0][:3, 3] for g in meshes}
    models = {
        group: {
            name: shape(part.vertices - centers[group], part.faces)
            for name, part in parts.items()
        }
        for group, parts in meshes.items()
    }
    return scene, models, centers, poses


def check(reference=None, scan=False):
    scene, models, centers, poses = inputs(reference)
    if scan:
        result = np.array(loaded(scene, models, centers, poses[0], scan=True))
        print("Seated directions out of 72, minimum margins", len(result), result.min(axis=0))
        assert len(result) >= 66
        return
    samples = np.array([loaded(scene, models, centers, p) for p in poses])
    if not reference:
        assert samples.shape == (16, 5, 10)
        print("Upper offset, lift, lean (deg), yaw correction (deg),",
              "separating work margin, torque at rest, negative and positive roll margins, return travel")
        print(samples.min(axis=(0, 1)))
        print(samples.max(axis=(0, 1)))
        return
    assert samples.shape == (16, 5, 11)
    print(
        "Shift, lift, lean (deg), three work margins, torque bounds at rest,",
        "slider withdrawal, positive-X torque bounds",
    )
    print("Min and max across five shift directions and sixteen roll phases")
    print(samples.min(axis=(0, 1)))
    print(samples.max(axis=(0, 1)))


def loaded_bodies(models, centers, p):
    bodies = {}
    for group, parts in models.items():
        xyz = centers[group].copy()
        if group in p["translation"]:
            xyz[:2] = p["translation"][group]
        if group in p["axial"]:
            rotation = Rotation.from_rotvec([p["axial"][group], 0, 0]).as_matrix()
        else:
            rotation = turn(p["rotation"].get(group, 0))
        for name, model in parts.items():
            bodies[name] = fcl.CollisionObject(model, fcl.Transform(rotation, xyz))

    # On the incoming pull, take the contacting side of the stud, then
    # the follower against the lever, then the toe against the slider.
    for driver, target, group, also, step in (
        ("stud", "inner", "settingLever", "flank", -0.01),
        ("follower", "flank", "yoke", "toe", 0.01),
    ):
        a = p["rotation"][group]
        angle = seat(
            bodies,
            driver,
            target,
            a + step,
            a - step,
            lambda value, driver=driver: bodies[driver].setRotation(turn(value)),
        )
        bodies[also].setRotation(turn(angle))
    start = bodies["setting"].getTranslation()
    x = seat(
        bodies,
        "setting",
        "toe",
        start[0] + 0.05,
        start[0] - 0.05,
        lambda value: bodies["setting"].setTranslation(np.r_[value, start[1:]]),
    )
    for name in models["slidingPinion"]:
        bodies[name].setTranslation(np.r_[x, start[1:]])
    # Independent zero-film seat including the faceted follower.
    assert abs(x + 8.28601081) < 1e-6
    assert gap(bodies["slider"], bodies["settingGear"]) > 0
    return bodies


def loaded(scene, models, centers, p, scan=False):
    bodies = loaded_bodies(models, centers, p)
    if "upper" in bodies:
        return supported(bodies, centers["balanceStop"], centers["balance"],
                         p["rotation"]["balanceStop"], scan)
    return seated_stop(
        scene,
        bodies,
        centers["balanceStop"],
        centers["balance"],
        p["rotation"]["balanceStop"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--scan", action="store_true", help="scan the upper journal at the first roll")
    mode.add_argument("--reference-458", type=Path, help="original 4256c0c GLB")
    args = parser.parse_args()
    check(args.reference_458, args.scan)
