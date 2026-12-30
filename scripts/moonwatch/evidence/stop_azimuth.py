"""Investigate five unresolved azimuths from stop_support.py --scan.

At fixed azimuth and X lean, solve for radial position, lift, Y lean and
yaw using the upper journal, bed, horn and balance. Test the withheld
lower journal directly on the meshes. This samples one local branch.
Distances are model mm. Run from the repository root.
"""

import fcl
import numpy as np
from scipy.optimize import minimize_scalar
from stop_lifted import Lifted
from stop_support import contacts, gap, inputs, project

FILM = 2e-7
PAIRS = [
    ("journal", "upper"),
    ("journal", "lower"),
    ("horn", "winding"),
    ("tip", "balance"),
    ("journal", "bed"),
]
FOUR = [PAIRS[k] for k in (0, 2, 3, 4)]


def fit(case, directions, q, retreat):
    # A Newton iterate may cross a surface. Translate only that body
    # until FCL has a free pair, extrapolate its tangent back and restore
    # the body. This linearization is used only to seed the next iterate.
    bodies = case.bodies
    for _ in range(15):
        case.place(q)
        ds, rs, ns = [], [], []
        for (key, other), v in zip(FOUR, retreat, strict=True):
            piece = bodies[key]
            p = piece.getTranslation()
            try:
                for s in (0, 0.00004, 0.0004, 0.003, 0.008, 0.025, 0.07):
                    if s:
                        piece.setTranslation(p + s * v)
                    if gap(piece, bodies[other]) > 0:
                        d, r, n = contacts(bodies, [(key, other)], case.center)
                        break
                else:
                    raise ValueError("No free tangent", key, q)
            finally:
                piece.setTranslation(p)
            ds.append(d[0] - n[0] @ (s * v))
            rs.append(r[0] - s * v)
            ns.append(n[0])
        d, r, n = map(np.array, (ds, rs, ns))
        if max(abs(d - FILM)) < 1e-10:
            break
        inv = case.rot(q).inv()
        rates = np.array(
            [(case.rot(q + u * 1e-7) * inv).as_rotvec() / 1e-7 for u in np.eye(6)[3:]]
        )
        jacobian = np.c_[n, np.cross(r - q[:3], n) @ rates.T] @ directions.T
        q += np.linalg.solve(jacobian, FILM - d) @ directions
    else:
        raise ValueError("No four-contact fit", q)

    # Discard all estimated distances. Apply the rigid pose afresh
    # before measuring all four true gaps, without any retreat.
    case.place(q)
    actual = contacts(bodies, FOUR, case.center)[0]
    error = max(abs(actual - FILM))
    assert error < 1e-9
    return error


def lower(bodies, radial, radius):
    # If the original meshes intersect, estimate how far the journal
    # alone must retreat radially to clear the lower wall. This is a
    # diagnostic translation, not a change to the installed geometry.
    journal, wall = bodies["journal"], bodies["lower"]
    start = journal.getTranslation()

    def hit(t):
        journal.setTranslation(start - t * radial)
        return (
            fcl.collide(journal, wall, fcl.CollisionRequest(), fcl.CollisionResult())
            > 0
        )

    try:
        distance = gap(journal, wall)
        assert (distance <= 0) == hit(0)
        if distance > 0:
            return distance
        # If even centering the post fails, cap the negative score
        # at the radius. No penetration depth is inferred there.
        if hit(radius):
            return -radius
        lo, hi = 0.0, radius
        for _ in range(20):
            mid = (lo + hi) / 2
            if hit(mid):
                lo = mid
            else:
                hi = mid
        assert hit(lo) and not hit(hi) and hi - lo < 1e-8
        return -lo
    finally:
        journal.setTranslation(start)


def scan(case, azimuth):
    bodies = case.bodies
    a = np.deg2rad(azimuth)
    radial = np.array([np.cos(a), np.sin(a), 0])
    directions = np.vstack([np.r_[radial, [0] * 3], np.eye(6)[[2, 4, 5]]])
    case.place(np.array([0.00022, 0.0003, 0, -0.00005]) @ directions)
    retreat = contacts(bodies, FOUR, case.center)[2]
    retreat[0] = -radial
    samples = []

    def trial(x):
        # Near the two controls the ratio n_y/n_x at the balance is
        # about 0.89. Use it to predict the Y lean for a change of X.
        # The fit below solves the Y lean independently in every case.
        if samples:
            q = min(samples, key=lambda r: abs(r[0] - x))[1].copy()
            q[4] += 0.89 * (x - q[3])
        else:
            q = np.array([0.00773, -0.006, 0.002, 0.001]) @ directions
        q[3] = x
        error = fit(case, directions, q, retreat)
        radius = q[:3] @ radial
        assert 0 < radius < 0.011
        d = lower(bodies, radial, radius)
        samples.append((x, q.copy(), d, error))
        return -d

    for x in np.arange(0, 0.0161, 0.002):
        trial(x)
    for x in np.arange(-0.002, -0.0161, -0.002):
        trial(x)
    coarse = max(samples, key=lambda row: row[2])
    sol = minimize_scalar(
        trial,
        bounds=(coarse[0] - 0.002, coarse[0] + 0.002),
        method="bounded",
        options={"xatol": 1e-7},
    )
    assert sol.success
    x, q, d, _ = max(samples, key=lambda row: row[2])
    residual = max(row[3] for row in samples)
    print(
        "Azimuth, trials, max four-gap error, best X lean, lower gap or negative radial retreat",
        azimuth,
        len(samples),
        residual,
        x,
        d,
    )
    if azimuth in (-130, -100):
        assert d > FILM
        # Confirm that each control also admits all five contacts
        # from the ordinary seed, with the original FCL tolerance.
        q, _, _ = project(
            bodies, PAIRS, case.pivot, case.center, case.angle, azimuth, deep=True
        )
        case.place(q)
        error = max(abs(contacts(bodies, PAIRS, case.center)[0] - FILM))
        assert error < 1e-9
        print("Control five-gap error", error)
    else:
        assert -0.0002 < d < -0.00002
        assert all(row[2] < 0 for row in samples)
        return len(samples)
    return 0


def check():
    _, models, centers, poses = inputs()
    case = Lifted(models, centers, poses[0])
    total = sum(scan(case, a) for a in range(-130, -95, 5))
    print("Interfering four-contact placements across five azimuths", total)


if __name__ == "__main__":
    check()
