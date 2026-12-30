"""Can a surrounding part support the upper finger before it sheds its stud?

Use stop_bend's local four-contact seat, no stem load and no further
assumptions on the yoke torque.  Dimensions in model mm.  From repo root.
"""

import numpy as np
from detent_assembly import neighbours
from keyless_contact import gap, pieces
from scipy.optimize import linprog
from stop_bend import MU, Beam, rays, solve
from stop_float import body
from stop_lifted import Lifted
from stop_support import inputs


def bound(beam, p, r, n, nu):
    # Follower, detent, bore and shoulder. Permit all equilibria in a
    # circumscribed friction cone before the fixed point leaves the lip.
    count = 64
    forces = rays(n, count, MU / np.cos(np.pi / count))
    w = np.concatenate([forces, np.cross(r[:, None], forces)], axis=2).reshape(-1, 6).T
    lip = np.zeros_like(forces)
    lip[1] = forces[1]
    lip = lip.reshape(-1, 3).T
    travel = beam.compliance(p, nu)[2] @ lip * 1e-6
    budget = beam.mesh.bounds[1, 2] - p[2]
    assert budget > 0

    # Force components in 1e-6 E. Check each dual upper bound.
    def upper(row):
        result = linprog(-row, A_eq=w, b_eq=[0] * 6, A_ub=[travel], b_ub=[budget])
        assert result.success, result.message
        dual = result.ineqlin.marginals[0]
        assert dual <= 0
        assert max(result.eqlin.marginals @ w + dual * travel + row) < 1e-8
        return -dual * budget

    Fmax = np.array([max(upper(row), upper(-row)) for row in lip]) * 1e-6
    return Fmax


def spans(beam):
    index = np.clip(np.rint(12 * (beam.u - beam.lo) / (beam.hi - beam.lo)), 0, 12)
    keep = beam.u[beam.mesh.faces].min(axis=1) > beam.lo - 1e-6
    edge = index[beam.mesh.faces].min(axis=1) == 0
    # The heel is integral to the cover. Split out the first bay, the
    # only region near the neighbouring rigid face of the same part.
    return index, [keep & edge, keep & ~edge]


def motion(beam, p, Fmax, nu):
    index, bays = spans(beam)
    upper = np.zeros(len(index))
    for i, s in enumerate(np.linspace(beam.lo, beam.hi, 13)):
        ix = index == i
        x = beam.mesh.vertices[ix]
        t, d, g = map(
            np.asarray, zip(*(beam.mode(p, f, s, nu) for f in np.eye(3)), strict=True)
        )
        a = x - beam.B - g[0]
        moves = d[:, None] + np.cross(t[:, None], a)
        u = np.linalg.norm(np.einsum("kij,k->ij", abs(moves), Fmax), axis=1)
        angle = np.linalg.norm(Fmax @ abs(t))
        # Allow rigid rotations of the sections instead of truncating
        # at linear order. The second derivative norm is <= |a| theta^2.
        upper[ix] = u + 0.5 * angle**2 * np.linalg.norm(a, axis=1)
    # Every triangle interpolates vertex translations.
    return np.array([upper[beam.mesh.faces[faces]].max() for faces in bays])


def installed(beam, scene, cases, plays):
    test = [body(beam.mesh.submesh([k], append=True)) for k in spans(beam)[1]]
    distances = {}
    pairs = 0

    def measure(name, b):
        nonlocal pairs
        x = np.array([gap(obj, b) for obj in test])
        distances[name] = np.minimum(distances.get(name, np.inf), x)
        pairs += 2

    for m in pieces(scene, "settingLever"):
        if m.bounds[0, 1] > 4:
            continue  # already active upper stud
        for play in plays:
            obj = body(m, play.O)
            obj.setRotation(play.b["lever"].getRotation())
            obj.setTranslation(play.b["lever"].getTranslation())
            measure("lever except stud", obj)
    for c in cases:
        c.seat()
        measure("balanceStop", c.bodies["balanceStop"])
    for _, name, fixed, other in neighbours(scene, cases):
        if name == "settingLever" or (name == "settingBridge" and not fixed):
            continue
        measure(name, other)
    assert len(cases) == 16 and pairs == 3678
    print(pairs, "comparisons")
    for name, d in sorted(distances.items(), key=lambda pair: min(pair[1])):
        if min(d) < 1.0:
            print(name, d)
    return np.min(list(distances.values()), axis=0)


def check():
    scene, models, centers, poses = inputs()
    cases = [Lifted(models, centers, p) for p in poses]
    beam = Beam(scene)
    plays = []
    envelope = np.zeros(2)
    relaxed = np.zeros(2)
    for scale in (0, 1e-9, 3e-9):
        play, _, r, n, _ = solve(scene, cases, centers, beam, scale)
        plays.append(play)
        p = r[1] + play.O
        print("contact", p, "vertical budget", beam.mesh.bounds[1, 2] - p[2])
        for nu in (0, 0.30, 0.49):
            F = bound(beam, p, r[:4], n[:4], nu)
            m = motion(beam, p, F, nu)
            envelope = np.maximum(envelope, m)
            # Sensitivity only. Even allowing the whole mesh thickness
            # of downward motion at the same frozen point, no backing.
            enlarged = F * beam.h / (beam.mesh.bounds[1, 2] - p[2])
            relaxed = np.maximum(relaxed, motion(beam, p, enlarged, nu))
            print("nu", nu, "component limits", F, "max displacement", m)
    distances = installed(beam, scene, cases, plays)
    print(
        "Minimum gaps, maximum motions, remaining",
        distances,
        envelope,
        distances - envelope,
    )
    print("Whole-thickness budget, motion and remaining", relaxed, distances - relaxed)
    assert np.all(distances > relaxed) and np.all(relaxed > envelope)


if __name__ == "__main__":
    check()
