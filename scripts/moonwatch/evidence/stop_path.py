"""Can the lifted seconds stop follow the selector through four reversals?

Replay from the repository root. Use --offset to include the second phase.
The two unforced azimuths are continued from the hold. This is a sampled
path on those supports, not a solution for their loads during motion.
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from keyless_contact import gap
from scipy.spatial.transform import Rotation
from stop_drive import check, turn
from stop_lifted import CONTACTS, lifted_cases
from stop_support import contacts, iterate, separation

RETURN = ("horn", "setting")
CLEAR = 2e-7
# Each contact flag corresponds to its position in CONTACTS + [RETURN].
PULL, RIM, INSERT = 1 << 2, 1 << 3, 1 << 5


def follow(case, start, contact, x):
    """Two opposite walls, underside of the fold and one pushing body."""
    directions = np.zeros((4, 6))
    directions[0, :2] = start[:2] / np.linalg.norm(start[:2])
    directions[1, 2] = 1
    directions[2, 3:5] = start[3:5] / np.linalg.norm(start[3:5])
    directions[3, 5] = 1
    pairs = [CONTACTS[0], CONTACTS[1], CONTACTS[4], contact]
    # Start clear of the chosen faces. These seeds are never used as
    # accepted poses. Recompute position and angles from the triangles.
    q = start.copy()
    if contact == CONTACTS[3]:
        q[5] -= 0.0001
        q[2] += 0.0001
        q[:2] *= 0.99
        q[3:5] *= 0.99
    else:
        q[:2] *= 0.7
        q[3:5] *= 0.7
        q[2] = 0.08
        q[5] += (x - case.slider[0]) / 2.64 + (-0.012 if contact == RETURN else 0.012)
    return iterate(
        case.bodies, pairs, case.center, case.rot, case.place, q, directions
    )[0]


def path(samples, xs):
    case = next(lifted_cases())
    b = case.bodies

    def position(i):
        p = samples[i]
        roll = Rotation.from_rotvec([p["axial"]["slidingPinion"], 0, 0])
        for name in ("slider", "winding", "setting", "floor"):
            b[name].setTranslation(np.r_[xs[i], case.slider[1:]])
            b[name].setRotation(roll.as_matrix())
        b["balance"].setRotation(turn(p["rotation"]["balance"]))

    end = xs.max()
    assert abs(end - case.slider[0]) < 1e-6
    position(np.argmax(xs))
    first, _, _ = case.seat()
    last = None
    for i, (p, x) in enumerate(zip(samples, xs)):
        position(i)
        if end - x < 1e-9:
            # This can be an unloaded configuration on the way back,
            # before the slider has moved after the thrust is removed.
            q, _, _ = case.seat()
            active = [2, 3]
        elif last is None or gap(b["horn"], b["setting"]) < CLEAR - 2e-9:
            q = follow(case, first, RETURN, x)
            active = [5]
        elif gap(b["horn"], b["winding"]) < CLEAR - 2e-9:
            q = follow(case, first, CONTACTS[2], x)
            active = [2]
        elif gap(b["tip"], b["balance"]) < CLEAR - 2e-9:
            # Even without horn load a rim facet can push the stop
            # back. Holding the previous angle here can cut the rim.
            q = follow(case, last, CONTACTS[3], x)
            active = [3]
        else:
            q = last
            active = []

        d, r, n = contacts(b, CONTACTS + [RETURN], case.center)
        np.testing.assert_allclose(d[[0, 1, 4, *active]], CLEAR, rtol=0, atol=1e-9)
        assert n[0] @ n[1] < 0 and n[4, 2] > 0.99
        moments = np.cross(r - q[:3], n) @ case.rot(q).as_matrix()[:, 2]
        assert moments[2] > 0 > moments[5] and moments[3] < 0
        other = [
            gap(b["balanceStop"], b[name])
            for name in ("plate", "balance", "slider", "floor", "bridge")
        ]
        assert min(other) > 0
        # The walls, tip and horn must be the first stop geometry to
        # reach each body, including when the slider reverses.
        np.testing.assert_allclose(
            other[:3], [min(d[0], d[1], d[4]), d[3], min(d[2], d[5])], atol=1e-9, rtol=0
        )
        if last is not None and len(active) == 1:
            assert moments[active[0]] * (q[5] - last[5]) > 0
        # Can the stop pause under a nonzero load in the same four
        # contacts? At each driven sample try even a full friction
        # cone on every face, independent of actual slip direction.
        margin = 0.0
        if last is not None and active in ([2], [5]):
            ids = [0, 1, 4, *active]
            margin = separation(r[ids] - q[:3], n[ids], 0.50)
        last = q
        yield (
            p["segment"],
            p["ms"],
            x,
            sum(1 << k for k in active),
            *q,
            *other,
            moments[2],
            moments[5],
            moments[3],
            margin,
        )


def replay(scene, offset):
    command = ["node", Path(__file__).with_name("selector_reversals.mjs"), "--drive"]
    if offset:
        command.append("--offset")
    samples = json.loads(subprocess.check_output(command))
    # Use the independent stud, follower and toe solve for every frame.
    xs = check(scene, samples)[:, 3]
    rows = np.array(list(path(samples, xs)))
    assert len(rows) == 812
    mode = rows[:, 3]
    hold = rows[rows[:, 0] == 3]
    assert len(hold) == 280 and np.all(hold[:, 3] == (PULL | RIM))
    moving = np.isin(mode, [PULL, INSERT])
    # The first sample only establishes the starting bank.
    moving[0] = False
    assert moving.sum() == 446
    assert np.all(rows[moving, -1] > 0)
    for name, flag in (("Pull", PULL), ("Insert", INSERT)):
        selected = rows[moving & (mode == flag), -1]
        print(
            name,
            "four-contact samples, minimum separating margin",
            len(selected),
            selected.min(),
        )
    assert np.all(rows[moving, 11] > CLEAR)
    print("Free, pull, rim only, both, return", np.unique(mode, return_counts=True))
    print("Smallest gap to groove floor and bridge (mm)", rows[:, 13:15].min(axis=0))
    print("Lift (mm), lean (deg), yaw correction (deg)")
    values = np.c_[
        rows[:, 6],
        np.degrees(np.linalg.norm(rows[:, 7:9], axis=1)),
        np.degrees(rows[:, 9]),
    ]
    print(values.min(axis=0), values.max(axis=0))
    print("Min and max shoulder and rim moments (mm)")
    print(rows[:, 15:18].min(axis=0), rows[:, 15:18].max(axis=0))
    for segment in [0, 1, 2, 4, 5, 6]:
        travel = rows[rows[:, 0] == segment]
        drive = PULL if segment in (0, 2, 5) else INSERT
        hit = np.where(travel[1:, 3] == drive)[0][0] + 1
        print(
            "Segment, shoulder onset (ms), final gap (mm)",
            segment,
            travel[hit, 1],
            travel[-1, 11],
        )
    print("Rim push after shoulder separation (ms)", rows[mode == RIM, 1])
    assert rows[-1, 11] > 1
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offset", action="store_true")
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    scene = trimesh.load_scene(MODEL, process=False)
    for offset in range(1 + args.offset):
        rows = replay(scene, offset)
        if args.csv:
            filename = args.csv.with_suffix(".offset.csv") if offset else args.csv
            np.savetxt(
                filename,
                rows,
                delimiter=",",
                header="segment,ms,slider,contacts,x,y,lift,leanX,leanY,yaw,plate,rim,pinion,floor,bridge,windingMoment,settingMoment,rimMoment,separation",
            )
