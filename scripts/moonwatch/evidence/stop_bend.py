"""Can the thin 080 detent retain a load while the pull falls to zero?

Run at the repository root. This is a local, small-deflection study of
one candidate seat. Lengths are model mm. Static load transfer at rest
does not establish an approach or change the viewer's motion.
"""

import json
import subprocess

import fcl
import numpy as np
import trimesh
from assembly import shape
from detent_assembly import neighbours
from keyless_contact import gap, pieces
from scipy.linalg import block_diag
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from shapely import LineString
from shapely.ops import polygonize
from stop_detent import angle
from stop_drive import turn
from stop_float import Play, body
from stop_hairpin import Return
from stop_lifted import Lifted
from stop_support import contacts, inputs, iterate, seat
from yoke_leaf import leaf_shapes

MU = 0.45
SITES = [
    ("flank", "follower"),
    ("upper", "finger"),
    ("shaft", "land"),
    ("hub", "land"),
    ("stud", "inner"),
]


class Beam:
    """Beam fixed at the exported heel, rigid beyond the straight neck."""

    def __init__(self, scene):
        code = """
        import {settingPivot,keyless,settingBeam as beam,settingSpringAngle,settingJumperCenter}
          from './src/features/moonwatch/mechanism.ts';
        const a=.98;
        console.log(JSON.stringify([beam,settingSpringAngle(a),settingJumperCenter(a),
          -Math.asin(a*keyless.stemTravel/settingPivot[1])]))
        """
        info, bend, pin, a = json.loads(
            subprocess.check_output(["node", "--input-type=module", "-e", code])
        )
        (self.mesh,) = [
            m for m in pieces(scene, "settingBridge") if 4 < m.extents[0] < 8
        ]
        self.h = self.mesh.extents[2]
        B = scene.graph["settingBridge"][0][:3, 3]
        self.B = np.r_[B[:2], self.mesh.bounds[:, 2].mean()]
        self.shape = shape(self.mesh.vertices - self.B, self.mesh.faces)
        axis = np.array([info["dx"], info["dy"], 0])
        self.axes = np.array([axis, np.cross([0, 0, 1], axis), [0, 0, 1]])
        self.lo, self.hi = info["clamp"], info["end"]
        xyz = (self.mesh.vertices - self.B) @ self.axes.T
        self.u = xyz[:, 0]
        edges = np.array(
            [
                np.quantile(xyz[abs(self.u - t) < 1e-6, 1], [0, 1])
                for t in [self.lo, self.hi]
            ]
        )
        self.width = np.ptp(edges, axis=1)
        self.center = edges.mean(axis=1)
        print("Neck, ends and thickness", self.width, self.h)
        self.abscissa, self.weights = np.polynomial.legendre.leggauss(6)
        # Cross-check the reduced mode with the viewer at a comparable
        # small deflection. Use a pure transverse load at the same stud
        # station and match the first-order transverse travel there.
        pos = self.B + np.r_[pin, 0]
        compliance = self.compliance(pos)
        normal = self.axes[1]
        load = normal * (bend * (pos - self.B) @ axis) / (normal @ compliance @ normal)
        x = self.deform(pos, load)
        stream = leaf_shapes(
            self.mesh, B, [{"rotation": {"settingLever": a}}], driver="settingLever"
        )
        viewer = stream[a] @ turn(bend).T + B
        difference = np.linalg.norm(x - viewer, axis=1)
        print(
            "Near-release bend and maximum 3-D difference to flexSettingFinger",
            bend,
            difference.max(),
        )
        assert difference.max() < 0.000002
        np.testing.assert_allclose(
            viewer[:, 2], self.mesh.vertices[:, 2], atol=1e-6, rtol=0
        )

    def mode(self, pos, load, station=None, nu=0.30):
        # Load is force divided by Young's modulus (mm^2). Integrate
        # extension and curvatures to each section. Local axes are
        # along strip, across strip, Z. Include eccentricity and the
        # thin-rectangle approximation to Saint-Venant torsion.
        if station is None:
            station = self.hi
        length = station - self.lo
        s = length * (self.abscissa + 1) / 2
        weight = self.weights * length / 2
        span = self.hi - self.lo
        w = self.width[0] + s / span * np.diff(self.width)[0]
        h = self.h

        def line(s):
            return self.center[0] + s / span * np.diff(self.center)[0]

        c = np.c_[self.lo + s, line(s), s * 0]
        reach = (pos - self.B) @ self.axes.T - c
        f = self.axes @ load
        moments = np.cross(reach, f)
        inertia = np.c_[
            w * h**3 * (1 - 0.63 * h / w) / (6 * (1 + nu)), w * h**3 / 12, h * w**3 / 12
        ]
        increments = weight[:, None] * moments / inertia
        root = np.array([station, line(length), 0])
        delta = np.cross(increments, root - c).sum(0)
        delta[0] += weight @ (f[0] / (w * h))
        return increments.sum(0) @ self.axes, delta @ self.axes, root @ self.axes

    def compliance(self, pos, nu=0.30):
        def displacement(f):
            t, d, g = self.mode(pos, f, nu=nu)
            return d + np.cross(t, pos - self.B - g)

        c = np.array([displacement(v) for v in np.eye(3)]).T
        np.testing.assert_allclose(c, c.T, atol=1e-7)
        assert min(np.linalg.eigvalsh(c)) > 0
        return c

    def deform(self, pos, f):
        x = self.mesh.vertices.copy()
        # GLB has two banks of vertices at each of 13 material stations.
        indices = np.clip(np.rint(12 * (self.u - self.lo) / (self.hi - self.lo)), 0, 12)
        for i, s in enumerate(np.linspace(self.lo, self.hi, 13)):
            ix = indices == i
            if 0 < i < 12:
                assert max(abs(self.u[ix] - s)) < 1e-6
            t, d, g = self.mode(pos, f, s)
            R = Rotation.from_rotvec(t).as_matrix()
            center = self.B + g
            x[ix] = (x[ix] - center) @ R.T + center + d
        return x


def rays(n, count, mu):
    t = 2 * np.pi * np.arange(count) / count
    u = np.cross(n, np.eye(3)[np.argmin(abs(n), axis=1)])
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(n, u)
    return n[:, None] + mu * (
        u[:, None] * np.cos(t)[None, :, None] + v[:, None] * np.sin(t)[None, :, None]
    )


def transition(r, n, Y):
    # Inscribed cones. Normalize released follower pressure to one.
    # Same lip force and yoke torque at both endpoints, so interpolation
    # keeps the same spring deflection and the same opposing yoke load.
    count = 16
    force = rays(n, count, MU)
    matrix = np.concatenate([force, np.cross(r[:, None], force)], axis=2).reshape(-1, 6)
    pressure = np.repeat(np.eye(5), count, axis=1)
    all_rows = np.vstack([pressure[0], pressure[4], matrix.T])
    system = block_diag(all_rows, all_rows)
    rhs = [1, 0] + [0] * 6 + [0, 0.1] + [0] * 6
    torque = np.zeros(force.shape[:2])
    torque[0] = np.cross(r[0] - Y, -force[0])[:, 2]
    system[8] = np.r_[torque.ravel(), -torque.ravel()]
    lip = np.zeros_like(force)
    lip[1] = force[1]
    system = np.vstack([system, np.c_[lip.reshape(-1, 3).T, -lip.reshape(-1, 3).T]])
    stem = np.zeros_like(force)
    stem[-1] = force[-1]
    system = np.vstack(
        [system, np.c_[np.zeros((3, len(matrix))), stem.reshape(-1, 3).T]]
    )
    rhs += [0] * 3 + list(0.1 * n[4])
    result = linprog(np.ones(system.shape[1]), A_eq=system, b_eq=rhs)
    assert result.success
    f = (result.x.reshape(2, 5, -1, 1) * force).sum(axis=2)
    normal = (f * n).sum(2)
    assert normal[:, :4].min() > 0 and normal[:, 4].min() > -1e-9
    assert abs(normal[0, 0] - 1) < 1e-8
    np.testing.assert_allclose(normal[:, 4], [0, 0.1], atol=1e-9)
    assert max(np.linalg.norm(f.sum(1), axis=1)) < 1e-8
    assert max(np.linalg.norm(np.cross(r, f).sum(1), axis=1)) < 1e-8
    assert (
        np.max(np.linalg.norm(f - normal[:, :, None] * n, axis=2) - MU * normal) < 1e-8
    )
    assert np.linalg.norm(f[0, 1] - f[1, 1]) < 1e-8
    m = np.cross(r[0] - Y, -f[:, 0])[:, 2]
    assert m.min() > 0 and np.ptp(m) < 1e-8
    return f


def solve(scene, cases, centers, beam, scale):
    play = Play(scene, cases[0], centers["settingLever"])
    Y = centers["yoke"] - play.O
    (hub,) = [
        m for m in pieces(scene, "settingLever") if abs(m.extents[0] - 0.87) < 1e-5
    ]
    play.b["hub"] = body(hub, play.O)
    play.moving["hub"] = hub
    # Numerical seed, with Y lean held fixed. Choose the phase of the stem
    # that would touch at full pull. Verify all other phases afterwards.
    seed = np.array([-0.00057, -0.00862, -0.00213, 0.01498, -0.020, 0.01054])

    def order(q):
        return q[[0, 1, 5, 3, 4, 2]]

    def place(q):
        play.place(order(q))

    def orientation(q):
        return play.rotation(order(q))

    place(seed)
    roll = np.argmin([gap(play.b["stud"], c.bodies["inner"]) for c in cases])
    assert roll == 5
    play.b["inner"] = cases[roll].bodies["inner"]
    R, shift = np.eye(3), beam.B
    for _ in range(16):
        play.b["finger"] = fcl.CollisionObject(beam.shape, fcl.Transform(R, shift))
        q, r, n = iterate(
            play.b,
            SITES,
            play.O,
            orientation,
            place,
            seed.copy(),
            np.eye(6)[[0, 1, 2, 3, 5]],
        )
        f = transition(r, n, Y)
        p = beam.B + R.T @ (r[1] + play.O - shift)
        assert (p - beam.B) @ beam.axes[0] > beam.hi + 0.5
        load = -scale * f[0, 1]
        t, d, g = beam.mode(p, load)
        new = Rotation.from_rotvec(t).as_matrix()
        x = beam.B + d + g - new @ g
        err = max(np.linalg.norm(x - shift), np.linalg.norm(new - R))
        if err < 2e-10:
            break
        R, shift = new, x
    else:
        raise AssertionError("No static fit")
    full = beam.mesh.copy()
    full.vertices = beam.deform(p, load)
    play.b["finger"] = body(full)
    assert abs(gap(play.b["upper"], play.b["finger"]) - 2e-7) < 5e-9
    stem = np.array(
        [[gap(play.b["stud"], c.bodies[k]) for k in ["inner", "outer"]] for c in cases]
    )
    assert min(stem[:, 0]) > 1.9e-7 and min(stem[:, 1]) > 0.01
    # The zero scale gives limiting force directions only. Positive
    # scales must store energy without prescribing initial stress.
    energy = 0.5 * load @ beam.compliance(p) @ load
    if scale:
        assert energy > 0 and (r[1] + play.O - p)[2] < 0
    else:
        assert energy == 0
    print("Stored energy/E", energy)
    print("Load/E, roll, lever pose, stem minima", scale, roll, q, stem.min(0))
    print(
        "Lip movement and two pressures",
        beam.axes @ (r[1] + play.O - p),
        np.sum(f * n, axis=2),
    )
    return play, full, r, n, f


def capacity(beam, r, n, O, Y, nu=0.30):
    # First-order limit at these four specific contact sites. Normalize
    # delivered yoke torque to one. A circumscribed polygon relaxes every
    # circular cone. A dual bound on the resulting minimum downward motion
    # gives an upper bound on the torque before the stud runs off the lip.
    count = 64
    force = rays(n, count, MU / np.cos(np.pi / count))
    w = np.concatenate([force, np.cross(r[:, None], force)], axis=2).reshape(-1, 6)
    torque = np.zeros(force.shape[:2])
    torque[0] = np.cross(r[0] - Y, -force[0])[:, 2]
    matrix = np.c_[w, torque.ravel()].T
    p = r[1] + O
    cost = np.zeros_like(torque)
    cost[1] = force[1] @ beam.compliance(p, nu)[2] / 1e6
    result = linprog(cost.ravel(), A_eq=matrix, b_eq=[0] * 6 + [1])
    assert result.success
    dual = result.eqlin.marginals
    assert np.max(dual @ matrix - cost.ravel()) < 1e-8
    assert dual[-1] > 0.8
    allowance = beam.mesh.bounds[1, 2] - p[2]
    assert allowance > 0
    return allowance / dual[-1] / 1e6


def hairpin(scene, case):
    # Estimate a conservative bending rate for the seated 082 branch.
    # In the straight-sided band bound a .120-wide strip contained
    # inside the GLB. Use the solid centerline from the two rigid lands.
    wire = Return(scene)
    strip = wire.strip
    z = np.unique(strip.vertices[:, 2])
    height = 0.038
    assert z[2] - z[1] > height
    overlap = (strip.triangles[:, :, 2].max(1) > z[1]) & (
        strip.triangles[:, :, 2].min(1) < z[2]
    )
    assert max(abs(strip.face_normals[overlap, 2])) < 1e-8
    sections = trimesh.intersections.mesh_plane(strip, [0, 0, 1], [0, 0, z.mean()])
    xy = sections[:, :, :2] - wire.O[:2]
    outline = max(polygonize(np.round(xy, 7).tolist()), key=lambda p: p.area)
    t = np.linspace(0, np.pi, 37)
    arc = 0.331 * np.c_[np.cos(t), np.sin(t)]
    path = LineString(
        np.vstack(
            [
                [0.677, -2.16],
                [0.677, -2.04],
                [0.5265, -1.058],
                arc,
                [-0.5435, -1.549],
                [-0.755, -3.135],
            ]
        )
    )
    width = 0.120
    assert (
        outline.contains(path) and path.distance(outline.exterior) > width / 2 + 0.001
    )
    assert not outline.interiors and path.length < 6.4
    theta = angle(case.bodies["follower"])
    q, _ = wire.check(theta, 2)
    step = 1e-6
    gain = (wire.solve(theta + step, 2)[3] - wire.solve(theta - step, 2)[3]) / (
        2 * step
    )
    assert 0.91 < gain < 0.93 and 0.0754 < q[3] < 0.0755
    # For a linear bending mode with total relative angle a,
    # integral(kappa^2 ds) >= a^2/length, so stiffness/E >= I_min/L.
    # Ignore the additional extension energy and take zero initial strain.
    inertia = height * width**3 / 12
    demand = inertia / 6.4 * q[3] * gain
    print(
        "Strip path, minimum half-width, angle, gain, return moment/E",
        path.length,
        path.distance(outline.exterior),
        q[3],
        gain,
        demand,
    )
    return demand


def approach(beam, O, Y, r, n, f):
    # First order at the relaxed endpoint along this particular family
    # of increasing loads. All contacts maintained. Allow six arbitrary
    # lever velocities and independent nonnegative pull and yoke rates.
    # Relative velocity is matrix @ rates minus the lip displacement.
    material = np.zeros_like(n)
    material[1] = -1e-9 * beam.compliance(O + r[1]) @ f[1]
    matrix = np.zeros((5, 3, 8))
    matrix[:, :, :3] = np.eye(3)
    matrix[:, :, 3:6] = np.cross(np.eye(3), r[:, None]).transpose(0, 2, 1)
    matrix[4, 0, 6] = 1
    matrix[0, :, 7] = -np.cross([0, 0, 1], r[0] - Y)

    # Contact-preserving velocities have zero projected normal speed.
    # Under Coulomb friction power at every contact must be nonpositive.
    def project(d):
        return np.c_[np.einsum("ij,ijk->ik", d, matrix), -(d * material).sum(1)]

    # Weight the work rates at the follower and lip, add arbitrary
    # multiples of those zero equations and eliminate six lever rates.
    rows = np.vstack([project(f)[:2], project(n)])
    coefficients = np.linalg.solve(
        np.vstack([rows[:, :6].T, [1, 1, 0, 0, 0, 0, 0]]), [0] * 6 + [1]
    )
    weighted = coefficients @ rows
    assert min(coefficients[:2]) > 0 and max(abs(weighted[:6])) < 1e-10
    assert min(weighted[6:]) > 0
    print(
        "Follower and lip weights, pull, yoke and intercept of relative power",
        coefficients[:2],
        weighted[6:],
    )


def arrival(Y, r, n, f):
    # At the loaded endpoint, any arrival with these same sites and
    # limiting reactions must have the follower sticking. It is strictly
    # inside the common .45 cone. At each bearing the tangential velocity
    # can only oppose its tangential reaction or vanish. Even without the
    # finger or stem kinematics, these seven conditions can lock the lever.
    t = (n * f).sum(1)
    assert t.min() > 0
    shear = np.linalg.norm(f - t[:, None] * n, axis=1) / t
    assert shear[0] < 0.2 and min(shear[2:4]) > 0.4
    motion = np.zeros((5, 3, 7))
    motion[:, :, :3] = np.eye(3)
    motion[:, :, 3:6] = np.cross(np.eye(3), r[:, None]).transpose(0, 2, 1)
    motion[0, :, 6] = -np.cross([0, 0, 1], r[0] - Y)
    rows = list(motion[0])
    for j in (2, 3):
        rows.extend([n[j] @ motion[j], np.cross(f[j], n[j]) @ motion[j]])
    sigma = np.linalg.svd(rows, compute_uv=False)
    print(
        "Loaded shear ratios and smallest constraint singular value", shear, sigma[-1]
    )
    assert sigma[-1] > 0.01


def insertion(play, case, Y, r, n, f, *, narrow=False, matched=False):
    # Keep the solved spring and opposing yoke torque unchanged. At fixed
    # roll, bank the other stem shoulder and bound the insertion pressure
    # that can coexist with the same seat. Only this local set is tested.
    outer = case.bodies["outer"]
    start = outer.getTranslation()

    def push(x):
        outer.setTranslation(start + [x, 0, 0])

    pair = {"outer": outer, "stud": play.b["stud"]}
    try:
        x = seat(pair, "outer", "stud", 0, 0.03, push)
        push(x - 2e-7)
        _, p, v = contacts(pair, [("stud", "outer")], play.O)
        assert v[0, 0] > 0.99
    finally:
        push(0)
    arm = np.vstack([r[[0, 2, 3]], p])
    axis = np.vstack([n[[0, 2, 3]], v])
    target = np.r_[-f[1], np.cross(r[1], -f[1]), np.cross(r[0] - Y, -f[0])[2]]
    count = 64
    limits = []
    for cap in [MU, MU / np.cos(np.pi / count)]:
        forces = rays(axis, count, cap)
        moment = np.cross(arm[:, None], forces)
        torque = np.zeros(forces.shape[:2])
        torque[0] = np.cross(arm[0] - Y, -forces[0])[:, 2]
        A = (
            np.concatenate([forces, moment, torque[:, :, None]], axis=2)
            .reshape(-1, 7)
            .T
        )
        cost = np.zeros_like(torque)
        cost[3] = -forces[3, :, 0]
        result = linprog(cost.ravel(), A_eq=A, b_eq=target)
        assert result.success
        assert max(abs(A @ result.x - target)) < 1e-8
        assert max(result.eqlin.marginals @ A - cost.ravel()) < 1e-8
        limits.append(-result.fun)
    print(
        "Stem reversal to opposite flank and sustained axial force bracket", x, limits
    )
    if narrow:
        # At equal absolute load the thinner neck permits greater axial
        # deflection and changes the local reactions. Tighten the bracket
        # around the new solution. Check equal section stress separately.
        # The new seated normal takes the bracket just above unity.
        assert 1.0032 < limits[0] < limits[1] < 1.0049
    elif matched:
        # Same seated geometry, reduced force per the width ratio.
        # Even the outer approximation stays just below unity.
        assert 0.9983 < limits[0] < limits[1] < 1
    else:
        assert 0.97 < limits[0] < limits[1] < 0.99


def mounted(scene, cases, beam, play, full):
    # Separate the heel, which is intentionally integral with the cover.
    # The loaded span must clear even the stationary setting bridge.
    keep = beam.u[full.faces].min(axis=1) > beam.lo - 1e-6
    span = body(full.submesh([keep], append=True))
    count = 0
    tests = fcl.CollisionRequest()

    def clear(a, b):
        return not fcl.collide(a, b, tests, fcl.CollisionResult())

    finger, lever = play.b["finger"], play.b["lever"]
    assert clear(finger, lever)
    for c in cases:
        c.seat()
        stop = c.bodies["balanceStop"]
        assert clear(lever, stop) and clear(finger, stop)
    for j, name, fixed, other in neighbours(scene, cases):
        if name == "settingLever" or (name == "settingBridge" and not fixed):
            continue
        assert clear(lever, other), (j, name)
        assert clear(span if name == "settingBridge" else finger, other), (j, name)
        count += 2
    print("Mounted checks, lever and finger", count + 2 * len(cases) + 1)
    assert count == 3616 and len(cases) == 16


def check():
    scene, models, centers, poses = inputs()
    cases = [Lifted(models, centers, p) for p in poses]
    beam = Beam(scene)
    demand = hairpin(scene, cases[0])
    for scale in [0, 1e-9, 3e-9]:
        play, full, r, n, f = solve(scene, cases, centers, beam, scale)
        yoke = centers["yoke"] - play.O
        limit = [
            capacity(beam, r[:4], n[:4], play.O, yoke, nu) for nu in [0, 0.30, 0.49]
        ]
        print(
            "Yoke torque/E, first-order capacities",
            np.cross(r[0] - yoke, -scale * f[0, 0])[2],
            np.array(limit),
        )
        assert 0 < min(limit) <= max(limit) < demand
        if not scale:
            approach(beam, play.O, yoke, r, n, f[1])
    arrival(yoke, r, n, f[1])
    # Use each profile's actual dimensions. Keep the original test for
    # the wider profile and at matched sectional loading on the new one.
    original = np.array([0.43188563, 0.43355880])
    narrow = beam.width.max() < 0.4
    expected = [0.313, 0.313] if narrow else original
    np.testing.assert_allclose(beam.width, expected, atol=1e-6, rtol=0)
    insertion(play, cases[5], yoke, r, n, f[0], narrow=narrow)
    mounted(scene, cases, beam, play, full)
    if narrow:
        # Weak-axis stiffness is proportional to width at fixed thickness.
        # Repeat the original insertion limit at equal follower load per
        # unit mean width. Neither the prescribed stroke nor E changes.
        scale = 3e-9 * beam.width.mean() / original.mean()
        print("Matched load per width")
        play, _, r, n, f = solve(scene, cases, centers, beam, scale)
        insertion(play, cases[5], yoke, r, n, f[0], matched=True)


if __name__ == "__main__":
    check()
