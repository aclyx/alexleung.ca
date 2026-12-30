"""Test whether play at the 080 bearing can bring the upper pin to its lip.

Run at the checkout root. All rolls use the loaded selector with its yoke
and stem kept in place. A tilt schedule and gap targets choose test poses.
No detent preload or source of the trial displacements is assumed.
"""

import fcl
import numpy as np
import trimesh
from assembly import shape
from detent_assembly import neighbours
from keyless_contact import gap, pieces
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from stop_detent import angle
from stop_lifted import Lifted
from stop_support import contacts, inputs

C = 2e-7
PAIRS = [
    ("flank", "follower"),
    ("upper", "finger"),
    ("stud", "inner"),
    ("shaft", "land"),
]


def body(m, axis=None):
    if axis is None:
        axis = np.zeros(3)
    return fcl.CollisionObject(
        shape(m.vertices - axis, m.faces), fcl.Transform(np.eye(3), axis)
    )


class Play:
    def __init__(self, scene, case, axis):
        self.L = axis
        self.O = axis + [0, 0, -2.45]
        self.A = angle(case.bodies["stud"])
        self.b = {k: case.bodies[k] for k in ("inner", "follower")}
        lever = list(pieces(scene, "settingLever"))

        def centered(m):
            return np.linalg.norm((m.bounds.mean(axis=0) - axis)[:2]) < 1e-5

        (shaft,) = [m for m in lever if centered(m) and 0.34 < m.extents[0] < 0.36]
        (upper,) = [m for m in lever if m.bounds[0, 1] > 4]
        (stud,) = [m for m in lever if m.extents[2] > 1.5]
        (flank,) = [m for m in lever if m.extents[1] > 4]
        (land,) = [
            m
            for m in pieces(scene, "dialPlate")
            if centered(m) and abs(m.extents[0] - 0.87) < 1e-5
        ]
        (finger,) = [m for m in pieces(scene, "settingBridge") if 4 < m.extents[0] < 8]
        self.b.update(finger=body(finger), land=body(land))
        self.moving = {
            "shaft": shaft,
            "upper": upper,
            "stud": stud,
            "flank": flank,
            "lever": trimesh.util.concatenate(lever),
        }
        for k, m in self.moving.items():
            self.b[k] = body(m, self.O)

    def rotation(self, q):
        return Rotation.from_rotvec([q[3], q[4], 0]) * Rotation.from_rotvec(
            [0, 0, self.A + q[2]]
        )

    def place(self, q):
        rotation = self.rotation(q).as_matrix()
        for name in self.moving:
            self.b[name].setRotation(rotation)
            self.b[name].setTranslation(self.O + q[[0, 1, 5]])

    def distance(self, q):
        self.place(q)
        return np.array([gap(self.b[i], self.b[j]) for i, j in PAIRS])

    def solve(self, start, target):
        # With both tilts chosen, find XY and yaw by seating the stem
        # and follower at each requested upper gap. Finally let tilt X
        # change as well as the bearing wall approaches.
        q = start.copy()
        k = len(target)
        for _ in range(30):
            self.place(q)
            d, r, n = contacts(self.b, PAIRS, self.O)
            if max(abs(d[:k] - target)) < 1e-10:
                return q, d, r, n
            inv = self.rotation(q).inv()
            rates = np.array(
                [
                    ((self.rotation(q + 1e-7 * e) * inv).as_rotvec() / 1e-7)
                    for e in np.eye(6)[2:k]
                ]
            )
            jac = np.c_[n[:, :2], np.cross(r - q[[0, 1, 5]], n) @ rates.T][:k]
            step = np.zeros(6)
            step[:k] = np.linalg.solve(jac, target - d[:k])
            for _ in range(24):
                if self.distance(q + step).min() > 0:
                    break
                step /= 2
            else:
                raise AssertionError("Lost trial clearance")
            q += step
        raise AssertionError("No seat")

    def path(self):
        free = self.distance(np.zeros(6))[1]
        assert free > 0.008
        q = np.array([-0.00005, -0.0001, 0.0, 0.0, 0.0, 0.0])
        for s in np.linspace(0, 1, 17):
            if s:
                # Seed slightly clear of the contact planes. The two
                # rotation-vector components and lift are trial values.
                q = q.copy()
                q[3:] = s * np.array([0.015, -0.014, -0.004])
                q[:3] += [-0.00057, -0.00080, 0.0001]
            q, d, r, n = self.solve(q, np.array([C, free * (1 - s) + C * s, C]))
            yield q, d, r, n
        for a in np.linspace(d[3], C, 9)[1:]:
            q, d, r, n = self.solve(q, np.array([C, C, C, a]))
            yield q, d, r, n


def unloaded(r, n, yoke):
    # The stem carries no force here. Test a virtual twist about the
    # finger contact. Any force at the finger does zero virtual work.
    # At the other two points use the worst opposing tangential force
    # in the full circular cone. The test direction is a witness, not
    # a model axis. It need not be the strongest possible witness.
    v = np.cross([-0.31, 0.14, -0.18], r[[0, 2]] - r[1])
    normals = n[[0, 2]]
    p = (v * normals).sum(axis=1)
    side = np.linalg.norm(v - p[:, None] * normals, axis=1)

    assert min(p - 0.439 * side) > 0
    # Conditional countercheck. Equilibrated point reactions at three
    # non-collinear sites lie in the plane of those sites. Intersect
    # their circular force cones with this plane, using its two edge
    # rays for each contact. Minimize the total in-plane normal load
    # with one unit of follower pressure. There is no spring force law.
    a, b, c = r
    plane = np.cross(b - a, c - a)
    plane /= np.linalg.norm(plane)
    axis = n - (n @ plane)[:, None] * plane
    w = np.linalg.norm(axis, axis=1)
    axis /= w[:, None]
    trial = 0.45
    cross = np.cross(plane, axis)
    width = np.sqrt((1 + trial**2) * w**2 - 1)
    rays = np.stack(
        [axis - width[:, None] * cross, axis + width[:, None] * cross], axis=1
    )
    scales = np.zeros((3, 2))
    scales[0] = rays[0] @ n[0]
    eq = np.stack(
        [rays @ axis[0], rays @ cross[0], np.cross(r[:, None], rays) @ plane, scales]
    )
    result = linprog(np.ones(6), A_eq=eq.reshape(4, 6), b_eq=[0, 0, 0, 1])
    assert result.success
    loads = (result.x.reshape(3, 2, 1) * rays).sum(axis=1)
    assert np.linalg.norm(loads.sum(axis=0)) < 1e-8
    assert np.linalg.norm(np.cross(r, loads).sum(axis=0)) < 1e-8
    pressure = (loads * n).sum(axis=1)
    tangent = np.linalg.norm(loads - pressure[:, None] * n, axis=1)
    assert min(pressure) > 0 and max(tangent - trial * pressure) < 1e-8
    assert np.cross(r[0] - yoke, -loads[0])[2] > 0
    return np.r_[p / side, pressure, tangent / pressure]


def check():
    scene, models, centers, poses = inputs()
    cases = [Lifted(models, centers, p) for p in poses]
    play = Play(scene, cases[0], centers["settingLever"])
    probe = play.b["lever"]
    groups = [{} for _ in cases]
    for j, g, fixed, obj in neighbours(scene, cases):
        if g == "settingLever":
            continue
        if g == "settingBridge" and not fixed:
            obj = play.b["finger"]
        groups[j][g, fixed] = obj
    checks = 0
    request = fcl.CollisionRequest()
    terminal = []
    loads = []
    for j, (c, g) in enumerate(zip(cases, groups, strict=True)):
        c.seat()
        g["balanceStop", False] = c.bodies["balanceStop"]
        # Rolling the stem can move the support edge of its groove
        # against the tilted lower stud. Resolve each phase separately.
        play.b["inner"] = c.bodies["inner"]
        play.b["follower"] = c.bodies["follower"]
        assert abs(angle(c.bodies["stud"]) - play.A) < 1e-10
        path = list(play.path())
        q, d, r, n = path[-1]
        assert len(path) == 25 and np.max(abs(d - C)) < 1e-9
        moments = np.cross(r, n)
        yaw = np.cross(r - q[[0, 1, 5]], n) @ play.rotation(q).as_matrix()[:, 2]
        assert yaw[0] > 0 > yaw[1]
        active = [0, 1, 3]
        assert moments[2, 1] < 0 < min(moments[active, 1])
        terminal.append(np.r_[q, yaw[1]])
        loads.append(unloaded(r[active], n[active], centers["yoke"] - play.O))
        for i, (q, _, _, _) in enumerate(path):
            play.place(q)
            for name, other in g.items():
                assert not fcl.collide(probe, other, request, fcl.CollisionResult()), (
                    i,
                    j,
                    name,
                    q,
                )
                checks += 1
    print("Assembled pairs with tilted lever", checks)
    for title, rows in [
        ("Terminal XY, yaw delta, lean XY, Z and signed lip arm", terminal),
        (
            "Friction exclusions at two contacts, three trial pressures and ratios at .45",
            loads,
        ),
    ]:
        print(title)
        print("Min", np.min(rows, axis=0))
        print("Max", np.max(rows, axis=0))


if __name__ == "__main__":
    check()
