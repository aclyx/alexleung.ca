"""Test one angular-backlash alternative to pickup_inertia.py.

Prescribe the staff alone. Coast at constant angular speed in the slot,
match speed inelastically at either wall, and grant free radial passage
through every impact. Neglect angular feedback from radial motion. This
numerical control leaves the actual impact law unresolved.
"""

from math import hypot

import numpy as np
import trimesh
from chrono_bridge import MODEL, solids
from pickup_crest import collar_bounds
from pickup_inertia import geometry, release
from pickup_seat import reset_stroke


def motion(pulse, duration, half_play, start):
    # Offset is finger angle minus staff angle. Project the free angular
    # increment only when it would carry the collar through a stop.
    dt = duration / len(pulse)
    offset, omega = start, 0
    history = []
    for staff in pulse:
        free = offset + (omega - staff) * dt
        position = min(max(free, -half_play), half_play)
        if position != free:
            omega = staff + (position - offset) / dt
        history.append((position, omega))
        offset = position
    # The last sample may be coasting toward the opposite wall after
    # recoil. The stationary staff stops that motion during the lock.
    assert omega > 0
    coast = (half_play - offset) / omega
    assert 0 <= coast < 0.0001
    offset, speed = np.array(history).T
    phase = np.arange(len(pulse)) / len(pulse)
    # Use wider windows than the two intervals credited with braking
    # below. Leave a margin of at least two samples at either resolution.
    approach = (phase >= 0.299) & (phase < 0.451)
    departure = (phase >= 0.959) & (phase < 0.988)
    assert np.all(offset[approach] == -half_play)
    assert np.all(offset[departure] == half_play)
    assert np.all(offset[(phase > 0.51) & (phase < 0.95)] != half_play)
    assert speed[(phase >= 0.30) & (phase < 0.95)].min() > 3.2
    exchange = phase[(phase > 0.51) & (offset == half_play)][0]
    return [
        np.abs(speed[phase < 0.301]).max(),
        np.abs(speed).max(),
        np.abs(speed[phase >= 0.986]).max(),
        coast,
        np.diff(speed[approach]).min() / dt,
        -np.diff(speed[departure]).max() / dt,
        exchange,
    ]


def envelope(speed, duration, half_play):
    trials = np.array(
        [
            motion(pulse, duration, half_play, start)
            for pulse in speed
            for start in (-half_play, 0, half_play)
        ]
    )
    return np.r_[trials.max(0)[:4], trials.min(0)[4:]]


def distance(bound, radius, inertia, arm, duration, lock, mu):
    # For every sampled waveform allow the maxima independently over
    # each free interval. Carry all final speed through the entire lock.
    early, peak, tail, coast, alpha, beta, _ = bound
    end = tail**2 * radius * (0.013 * duration + coast)
    drift = end * (0.013 * duration + lock)
    for initial, maximum, free, braking, decel in [
        (end, early, 0.30, 0.15, alpha),
        (0, peak, 0.51, 0.027, beta),
    ]:
        time = duration * free
        accel = radius * maximum**2
        speed = initial + accel * time
        # The two full-contact windows use the same torque lower
        # bound as the co-rotating trial. Round up the drag penalty
        # from radial motion and all outward rotational acceleration.
        moment = inertia * decel - 2 * radius * peak * speed
        net = mu * moment / (arm * hypot(1, mu)) - radius * peak**2
        assert net > 0 and net * duration * braking > speed
        drift += time * (initial + speed) / 2 + speed**2 / (2 * net)
    return drift


def check(scene):
    lo, hi, extension, inertia, arm, _ = geometry(scene)
    (bar,) = solids(scene, "finger", "chrome")
    play = collar_bounds(scene, bar)[1]
    duration, period, _, speed = release()
    bounds = envelope(speed, duration, play)
    coarse = envelope(speed.reshape(6, -1, 2).mean(axis=2), duration, play)
    print("Angular speeds, idle coast (s), minimum accelerations, exchange fraction")
    print(bounds, coarse)
    assert 0.955 < bounds[-1] < 0.958
    assert bounds[4] > 225 and bounds[5] > 1650
    withdrawn = reset_stroke()
    # Control: with zero friction, credit only the acceleration over
    # 30–95% of each release and only the travel in the following locks.
    # All six such speed increments persist through their remaining locks.
    increment = (lo - withdrawn) * 3.2**2 * 0.65 * duration
    free = increment * (period - duration) * sum(range(1, 7))
    print("Minimum frictionless return in six pulses (mm)", free)
    assert free > withdrawn
    for mu in (0.07, 0.28):
        fine, half = [
            360
            * distance(b, hi + extension, inertia, arm, duration, period - duration, mu)
            for b in (bounds, coarse)
        ]
        print("mu, 360 pulses (mm), full and half resolution", mu, fine, half)
        assert abs(fine - half) < 0.00001
        assert max(fine, half) < 0.01 < withdrawn


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
