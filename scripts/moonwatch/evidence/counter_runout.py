"""Can a released minute step bring the next tooth back to the nose?

Use the actual 20 by 30 pair and fixed pivots, one hand turn at a time.
The finger is assumed to remain at its outer stop. Hold it stationary at
the last resisting contact. Check descent, departure and excess travel
separately. No starting impulse, damping or spring preload is measured.
"""

from math import lcm

import numpy as np
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from counter_load import Jumper, arm
from gears import rotation
from pickup_chain import seat
from pickup_crest import collar_bounds
from pickup_lap import extension, load_at
from pickup_seat import slide_axis
from scipy.optimize import brentq


def check(scene):
    count = lcm(30, 20)
    j = Jumper(scene)
    c = Surface(scene, "counter", "gold", 30)
    t = Surface(scene, "transfer", "brass", 20)
    (bar,) = solids(scene, "finger", "chrome")
    (ring,) = solids(scene, "finger", "silver")
    radial = slide_axis(ring, bar)
    _, lag, *_ = collar_bounds(scene, bar)
    stop = extension(scene, ring, radial, lag)
    bar.apply_translation(np.r_[radial * stop, 0])
    tip = body(bar)
    radius = np.linalg.norm(bar.vertices[:, :2], axis=1).max()

    def flank(f, side):
        p = {
            "rotation": {"counter": f * c.pitch, "transfer": -f * t.pitch},
            "translation": {},
        }
        c.place(p)
        return f * t.pitch - seat(c, t, p, side)

    def sweep(a):
        tip.setRotation(rotation(a, False))
        return distance(tip, t.mesh)

    def gap(turn):
        t.mesh.setRotation(rotation(-turn, False))
        return distance(tip, t.mesh)

    def clear(test, a, b, r, limit=0):
        # Bound the fastest vertex between evaluated poses.
        stack = [(a, b)]
        while stack:
            lo, hi = stack.pop()
            mid = (lo + hi) / 2
            d = test(mid)
            if d <= r * (hi - lo) / 2 + limit:
                assert hi - lo > 1e-10, (lo, hi, d)
                stack.extend([(lo, mid), (mid, hi)])

    # Use each actual tooth for its valley and sign reversal. Tiny offsets
    # keep the probes off the discontinuity between two facet normals.
    low = np.array([j.reversal(i - 0.002, i + 0.002, -1) for i in range(31)])
    peak = np.array([j.reversal(i + 0.49, i + 0.51, 1) for i in range(30)])
    valleys = low[:, 1] + 1e-6
    crests = peak[:, 0] - 1e-6
    # Choose the least rotation of the unloaded strip that closes all
    # sampled valleys. Recompute contact at the new free orientation.
    heel = []
    for v in valleys:
        a = j.measure(v)[0]
        heel.append(j.heel @ rotation(a, False)[:2, :2].T + j.pivot - j.root)

    def miss(a):
        return max((x @ rotation(a, False)[:2, 1]).min() - j.half for x in heel)

    print("Largest free gap at the drawing angle", miss(j.seat))
    assert miss(j.seat) > 0.006
    zero = brentq(miss, j.seat, j.seat + 0.01)
    print("Minimum free turn", zero - j.seat)
    j.axes = rotation(zero, False)[:2, :2]
    j.blade.setRotation(rotation(zero, False))

    def energy(f):
        # Integral of EI times curvature squared / 2 for a point-loaded
        # cantilever. Divide out E. Beyond the heel the blade is straight.
        row = j.measure(f)
        assert row[6] < 1e-8
        return 1.5 * j.inertia * min(0, row[6]) ** 2 / row[5] ** 3

    steps = []
    travel = []
    for i in range(count):
        k = i % 30
        valley = valleys[k] + i - k
        crest = crests[k] + i - k
        nextvalley = valleys[k + 1] + i - k

        # Approach on the loaded gear flank. Solve for the last resisting
        # pose independently of every time sample in the viewer.
        first = flank(valley, 1)
        takeup = flank(valley, -1)
        driven = flank(crest, -1)
        angles = []
        for turn in (first, takeup, driven):
            gap(turn)
            lo, hi = np.radians([351, 352] if turn != driven else [358, 359])
            assert sweep(lo) > 0 and sweep(hi) <= 0
            a = brentq(lambda x: sweep(x) - 9.5e-8, lo, hi, xtol=1e-14)
            assert sweep(a + 1e-5) <= 0
            sweep(a)
            x, n, y = load_at(tip, t.mesh)
            assert arm(x, n) < -1 and arm(y - t.center[:2], -n) < -1
            angles.append(a)
        assert min(np.diff(angles)) > 0
        held = angles[-1]
        parked = flank(nextvalley, 1)
        # From valley to valley the counter advances one pitch.
        # Leave it against the flank that carries the descending load.
        assert abs(parked - first - t.pitch) < 1e-5
        assert gap(parked) > 0.05
        hi = parked
        while gap(hi) > 0:
            hi += t.pitch / 72
            assert hi < parked + t.pitch
        collision = brentq(lambda v: gap(v) - 9.5e-8, hi - t.pitch / 72, hi, xtol=1e-14)
        assert gap(collision + 1e-5) <= 0
        gap(collision)
        x, n, y = load_at(tip, t.mesh)
        assert arm(x, n) > 0 and n @ (rotation(held, False)[:2, :2] @ radial) < 0
        clear(gap, driven, collision, t.radius)
        assert 0 < gap(collision) <= 1.01e-7
        # At fixed transfer position the counter may be on either wall
        # of the backlash. Bracket both limits, including coasting beyond
        # the valley. Keep angles unwrapped across counter rollover.
        base = collision / t.pitch * c.pitch
        p = {"rotation": {"counter": base}, "translation": {}}
        out = np.array([(base + seat(t, c, p, s)) / c.pitch for s in [-1, 1]])
        assert nextvalley < out[0] < out[1] < crest + 1
        # Both limiting positions are already on the next rising flank.
        assert all(j.measure(f)[2] < 0 for f in out)
        # A different outcome if motion is arrested at the next valley.
        # Check the entire free arc until just before the following touch.
        gap(parked)
        clear(sweep, held, 2 * np.pi, radius, 0.05)
        clear(sweep, 0, np.radians(351), radius, 0.0006)
        following = brentq(
            lambda x: sweep(x) - 9.5e-8, *np.radians([351, 352]), xtol=1e-14
        )
        clear(sweep, np.radians(351), following, radius)
        travel.append([first, parked, angles[0], following])
        floor = energy(nextvalley)
        top = energy(crest)
        cost = [(energy(v) - floor) / (top - floor) for v in out]
        steps.append(
            [
                *np.degrees(np.array(angles) + lag),
                np.degrees(parked - first),
                np.degrees(collision - parked),
                *((out - nextvalley) * 12),
                *cost,
                top,
            ]
        )

    table = np.asarray(steps)
    print(
        "Turns, first touch, lift, crest, pitch, excess transfer, excess counter, energy fractions and crest energy / E",
        len(steps),
    )
    print(table.min(0), table.max(0))
    # Lock down the contact sequence and the size of the potential
    # second hit. Both flanks must be tested even if no shear is assumed.
    assert 351.63 < table[:, 0].min() < table[:, 1].max() < 351.87
    assert 358.49 < table[:, 2].min() <= table[:, 2].max() < 358.51
    np.testing.assert_allclose(table[:, 3], 18, atol=0.0001, rtol=0)
    assert abs(table[:, 3].sum() - 1080) < 1e-6
    # The parked wheels are the next starting pair. Test the wrap to
    # the first two teeth after three transfer and two counter turns.
    start, end, touch, following = np.array(travel).T
    np.testing.assert_allclose(
        end, np.r_[start[1:], start[0] + 6 * np.pi], atol=1e-8, rtol=0
    )
    np.testing.assert_allclose(following, np.roll(touch, -1), atol=1e-8, rtol=0)
    assert 2.61 < table[:, 4].min() <= table[:, 4].max() < 2.63
    assert 1.54 < table[:, 5].min() < table[:, 6].max() < 1.76
    assert np.min(table[:, 8] - table[:, 7]) > 0.05
    assert 0.22 < table[:, 7].min() < table[:, 8].max() < 0.28


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
