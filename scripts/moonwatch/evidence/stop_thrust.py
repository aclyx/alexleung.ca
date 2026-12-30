"""Load 080's shoulder with both stem flanks clear. Run at the repo root."""

import fcl
import numpy as np
from detent_assembly import neighbours
from keyless_contact import gap, pieces
from scipy.optimize import linprog
from stop_float import Play, body
from stop_lifted import Lifted
from stop_support import inputs, iterate, separation


def witness(r, n, yoke):
    # Balance all six wrench components using compressive point contacts
    # on an inscribed polygon of the friction cone. Impose unit follower.
    mu = 0.40
    t = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    u = np.cross(n, np.eye(3)[np.argmin(abs(n), axis=1)])
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(n, u)
    forces = n[:, None] + mu * (
        u[:, None] * np.cos(t)[None, :, None] + v[:, None] * np.sin(t)[None, :, None]
    )
    matrix = np.concatenate([forces, np.cross(r[:, None], forces)], axis=2).reshape(
        -1, 6
    )
    system = np.vstack([matrix.T, np.repeat([1, 0, 0, 0], len(t))])
    result = linprog(np.ones(len(matrix)), A_eq=system, b_eq=[0] * 6 + [1])
    assert result.success
    loads = np.sum(forces * result.x.reshape(4, -1, 1), axis=1)
    normal = (loads * n).sum(axis=1)
    assert min(normal) > 0
    assert np.linalg.norm(loads.sum(axis=0)) < 1e-8
    assert np.linalg.norm(np.cross(r, loads).sum(axis=0)) < 1e-8
    assert np.cross(r[0] - yoke, -loads[0])[2] > 0
    shear = np.linalg.norm(loads - normal[:, None] * n, axis=1)
    assert max(shear - mu * normal) < 1e-8
    # Minimize axial load at the finger with a circumscribed polygon,
    # relaxing the cone at all four contacts. Verify the dual bound.
    approx = n[:, None] + (forces - n[:, None]) / np.cos(np.pi / len(t))
    matrix = np.concatenate([approx, np.cross(r[:, None], approx)], axis=2).reshape(
        -1, 6
    )
    system = np.vstack([matrix.T, np.repeat([1, 0, 0, 0], len(t))])
    cost = np.zeros((4, len(t)))
    cost[1] = approx[1, :, 2]
    rhs = [0] * 6 + [1]
    solution = linprog(cost.ravel(), A_eq=system, b_eq=rhs)
    assert solution.success
    dual = solution.eqlin.marginals
    print("Minimum finger axial per follower, relaxed cone", dual[-1])
    assert max(dual @ system - cost.ravel()) < 1e-8
    assert dual[-1] > 0.4397
    return normal, shear / normal


def check():
    scene, models, centers, poses = inputs()
    cases = [Lifted(models, centers, p) for p in poses]
    play = Play(scene, cases[0], centers["settingLever"])
    (hub,) = [
        m for m in pieces(scene, "settingLever") if abs(m.extents[0] - 0.87) < 1e-5
    ]
    play.b["hub"] = body(hub, play.O)
    play.moving["hub"] = hub
    pairs = [
        ("flank", "follower"),
        ("upper", "finger"),
        ("shaft", "land"),
        ("hub", "land"),
    ]

    # Keep yaw and lean Y fixed. Bring the follower, free finger, bore,
    # shoulder into contact. Verify BOTH flanks of the stem remain free.
    def order(q):
        return q[[0, 1, 5, 3, 4, 2]]

    start = np.array(
        [-0.00189218, -0.00775523, -0.00199707, 0.01531897, -0.020, 0.00897533]
    )
    q, r, n = iterate(
        play.b,
        pairs,
        play.O,
        lambda q: play.rotation(order(q)),
        lambda q: play.place(order(q)),
        start,
        np.eye(6)[:4],
    )
    print("Lean and shift", order(q), "Loci and normals", np.c_[r, n])
    print("Pressure, shear/pressure", witness(r, n, centers["yoke"] - play.O))
    print("Exclusion margin at .39", separation(r, n, 0.39))
    other = [0, 2, 3]
    print("No lip exclusion at .40", separation(r[other], n[other], 0.40))
    stem = []
    for case in cases:
        case.seat()
        assert gap(play.b["lever"], case.bodies["balanceStop"]) > 0
        stem.append([gap(play.b["stud"], case.bodies[k]) for k in ["inner", "outer"]])
        assert (
            np.linalg.norm(
                case.bodies["follower"].getRotation() - play.b["follower"].getRotation()
            )
            < 1e-9
        )
    print("Stem gaps", np.min(stem, 0), np.max(stem, 0))
    assert len(stem) == 16 and np.min(stem) > 0.0044
    tests = 0
    for j, g, fixed, obj in neighbours(scene, cases):
        if g == "settingLever":
            continue
        if g == "settingBridge" and not fixed:
            obj = play.b["finger"]
        assert not fcl.collide(
            play.b["lever"], obj, fcl.CollisionRequest(), fcl.CollisionResult()
        ), (j, g)
        tests += 1
    print("Other mounted pairs", tests)
    assert tests == 1824


if __name__ == "__main__":
    check()
