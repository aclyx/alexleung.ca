"""Audit the 065 mounting and the lock's available travel in the exported GLB.

Run from the repository root in the assembly.py environment. Optional path
to another GLB, e.g. the previous build. All distances are model mm unless
marked as pixels. Closing a gap here is a trial, never a simulated force.
"""

import json
import math
import subprocess
import sys

import numpy as np
import trimesh

from chrono_bridge import MODEL, axis, distance, solids
from click import body, rotate
from hour_switch_fit import INSTALLED, frame, plate_marks


def registration(scene):
    anchors, marks = plate_marks(scene)
    rocker = axis(scene, "hourSwitch")
    seat = axis(scene, "lockSpring")
    estimates = []
    plate_errors = []
    for j in (37, 45):
        observed, (pivot, fixing) = marks[j]
        errors = []
        for omit in range(-1, len(anchors)):
            keep = np.arange(len(anchors)) != omit
            camera = np.linalg.lstsq(anchors[keep], np.array(observed)[keep], rcond=None)[0]
            # Fit orientation and scale far from the rim. Transfer just
            # the local vector to reduce errors from extrapolated translation.
            vector = np.subtract(fixing, pivot) @ np.linalg.inv(camera[:2])
            if omit == -1:
                estimates.append(rocker + vector)
            errors.append(np.linalg.norm(np.r_[seat, 1] @ camera - fixing))
        plate_errors.extend(errors)
        print("DTK", j, "spring at 800 px, all and worst omission", errors[0], max(errors))
    print("Local estimates", np.round(estimates, 4))

    # DTK 2, installed hardware. Neither these marks nor the squeeze
    # sensitivity range enter the selection of the spring position.
    (head,) = [m for m in solids(scene, "hourSwitch", "silver") if m.extents[2] > 0.3]
    basis = frame(rocker, head.bounds.mean(0)[:2])
    studs = [m.bounds.mean(0)[:2] for m in solids(scene, "lockSpring", "silver")
             if 0.35 < m.extents[0] < 0.36]
    assert len(studs) == 2
    marks = [seat, *sorted(studs, key=lambda pos: -pos[1])]
    local = (marks - rocker) @ np.linalg.inv(basis)
    errors = []
    for squeeze in (0.85, 0.9, 0.95, 1):
        scale = np.array([1, squeeze])
        p, q = 1.35 * INSTALLED[:2] / scale
        prediction = (p + local @ frame(p, q)) * scale
        offsets = prediction - [[163, 310], [185, 261], [152, 371]]
        errors.append(np.linalg.norm(offsets, axis=1))
    print("DTK 2 fixing and two marks at 1080 px, scales 0.85 to 1", np.round(errors, 3))
    # Check sensitivity to a different choice of landmarks. The local
    # similarity above cannot measure a common error in adjacent pivots.
    # This affine alternative holds out both rocker screws, but mixes
    # bearings and hardware at different depths across the movement.
    installed = {
        "center": [535, 402],
        "hourLock": [301, 598],
        "hourRecorder": [457, 583],
        "fourth": [350, 335],
        "third": [405, 417],
        "balance": [555, 196],
        "motion": [625, 347],
        "barrel": [550, 607],
    }
    anchors = np.array([np.r_[axis(scene, name), 1] for name in installed])
    wide = np.linalg.lstsq(anchors, list(installed.values()), rcond=None)[0]
    print("DTK 2 wide fit, fixing and rocker pivot errors",
          np.linalg.norm(np.r_[seat, 1] @ wide - [163, 310]),
          np.linalg.norm(np.r_[rocker, 1] @ wide - 1.35 * INSTALLED[0]))

    # Keep the projected axis within the observed head even with
    # uncertain foreshortening. Allow for ambiguity at the slotted edge.
    assert max(np.array(errors)[:, 0]) < 18
    assert max(plate_errors) < 9
    assert max(np.linalg.norm(estimates - seat, axis=1)) < 0.12


def approach(driver, follower, start, end):
    # Retain a small positive distance for differentiating across the
    # near-contact point. Verify that continued motion would interfere.
    rotate(driver, start)
    assert distance(driver, follower) > 1e-5
    rotate(driver, end)
    assert distance(driver, follower) <= 0
    for _ in range(20):
        mid = (start + end) / 2
        rotate(driver, mid)
        if distance(driver, follower) > 1e-5:
            start = mid
        else:
            end = mid
    rotate(driver, start)
    return start


def reaction(follower, driver, angle):
    # Change of gap per radian equals torque per unit normal load.
    arms = []
    for delta in (1e-6, 5e-7):
        rotate(follower, angle + delta)
        hi = distance(driver, follower)
        rotate(follower, angle - delta)
        lo = distance(driver, follower)
        assert min(hi, lo) > 0
        arms.append((hi - lo) / (2 * delta))
    rotate(follower, angle)
    assert abs(arms[0] - arms[1]) < 0.01
    return arms[-1]


def contacts(scene):
    program = """
    import {initialClock, pose, primerClock} from './src/features/moonwatch/mechanism.ts';
    const samples = [initialClock()];
    for (let i=0; i<=600; i++) samples.push(primerClock(i/600));
    console.log(JSON.stringify(samples.map(c => pose(c).rotation)));
    """
    poses = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", program]))
    lock, spring, wheel, rocker, tail, hammer = [
        body(scene, name) for name in (
            "hourLock", "lockSpring", "hourRecorder", "hourSwitch", "switchTail", "hourHammer"
        )
    ]
    samples = sorted(set((p["hourLock"], p["lockSpring"]) for p in poses))
    assert samples[0][0] < -0.048 and len(samples) > 25
    loads = []
    for u, v in samples:
        rotate(lock, u)
        angle = approach(spring, lock, v, v + 0.001)
        loads.append([angle - v, reaction(lock, spring, u)])
    print(len(samples), "poses, additional spring angle and signed arm, min and max")
    print(np.round([np.min(loads, 0), np.max(loads, 0)], 7))
    assert min(np.array(loads)[:, 1]) > 0

    # Can the shoe reach the recorder if the rocker is frozen? Repeat
    # after taking up available clearance to the rear yoke pin.
    rest = poses[0]
    rotate(tail, rest["switchTail"])
    rotate(hammer, rest["hourHammer"])
    rotate(rocker, rest["hourSwitch"])
    stop = approach(lock, rocker, rest["hourLock"], 0.004)
    play = approach(rocker, tail, rest["hourSwitch"], -0.004)
    print("Lock to fixed rocker, rocker to yoke in radians", stop, play)
    seats = []
    for i in range(72):
        # Cover a revolution with a different sub-pitch phase on each tooth.
        phase = math.tau / 72 * (i + i / 72)
        rotate(wheel, phase)
        rotate(lock, stop)
        shortfall = distance(lock, wheel)
        angle = approach(lock, wheel, rest["hourLock"], 0.004)
        arm = reaction(lock, wheel, angle)
        wheel_arm = reaction(wheel, lock, phase)
        spring_angle = approach(spring, lock, rest["lockSpring"], 0.002)
        assert reaction(lock, spring, angle) > 0
        assert distance(lock, hammer) > 0
        seats.append([shortfall, angle, arm, wheel_arm, spring_angle, distance(lock, rocker)])
    print("Residual at fixed rocker, seat angle, lock and wheel arms, spring angle, residual at free rocker")
    print(np.round([np.min(seats, 0), np.max(seats, 0)], 7))
    _, _, arms, _, _, clearance = np.array(seats).T
    assert max(arms) < 0 and min(clearance) > 0

    # Release from zero. Give the lock its full travel to the
    # recorder, even if the rocker is allowed to float. The
    # hammer pin can only take normal work until it separates.
    rotate(wheel, 0)
    seat = approach(lock, wheel, 0, 0.004)
    assert seat < 0.0023 and samples[0][0] > -0.05
    rotate(lock, 0.0023)
    assert distance(lock, wheel) <= 0
    for angle in (0, stop, seat):
        rotate(lock, angle)
        opening = approach(hammer, lock, 0.33, 0.23)
        assert reaction(hammer, lock, opening) > 0
        print("Lock angle, last driven opening and remaining radians", angle, opening, 0.33 - opening)
    assert 0.245 < opening < 0.2465
    # Cover every angle pair from the next 0.0005 rad sample to
    # full opening, independent of the assigned timing. The midpoint
    # clearance can change by at most each body's radius times the
    # angular half-width. Split the larger displacement until clear.
    def radius(group):
        p = scene.graph[group][0][:2, 3]
        return max(np.linalg.norm(m.vertices[:, :2] - p, axis=1).max()
                   for m in solids(scene, group))
    r, h = radius("hourLock"), radius("hourHammer")
    limits = [(0.2465, 0.33, -0.05, 0.0023)]
    bounds = []
    while limits:
        a, b, u, v = limits.pop()
        mid, theta = (a + b) / 2, (u + v) / 2
        rotate(hammer, mid)
        rotate(lock, theta)
        dh, dr = h * (b - a) / 2, r * (v - u) / 2
        gap = distance(hammer, lock)
        assert gap > 0 and a < mid < b and u < theta < v
        if gap > dh + dr:
            bounds.append(gap - dh - dr)
        elif dh > dr:
            limits.extend([(a, mid, u, v), (mid, b, u, v)])
        else:
            limits.extend([(a, b, u, theta), (a, b, theta, v)])
    print("Release boxes, conservative minimum separation", len(bounds), min(bounds))


if __name__ == "__main__":
    scene = trimesh.load_scene(sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False)
    registration(scene)
    contacts(scene)
