"""Check alternating impulse opportunities on the exported contact meshes.

Run from the repository root with the lock.py dependencies. The viewer
prescribes motion. The signs below test a possible compressive force at
the closest pair, without assuming that the numerical gap actually closes.
"""

import numpy as np
from lock import dist, load, raw, setpose


def longest(mask):
    spans = np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2)
    if not len(spans):
        raise ValueError("No compatible interval")
    return max(spans, key=lambda p: p[1] - p[0])


def check(rows, route):
    phase, wheel, fork, roller = rows.T
    driven = roller if route == "direct" else fork
    incoming = "entry" if route == "direct" else "exit"
    outgoing = "exit" if route == "direct" else "entry"
    active, idle = ("long", "direct"), ("short", "middle")
    if route == "lever":
        active, idle = idle, active
    readings = []
    for e, f, r in zip(wheel, fork, roller, strict=True):
        setpose(e, f, r)
        gap, arm_in, arm_out, *_ = dist(*active, True)
        readings.append((
            gap, arm_in, arm_out, dist(*idle),
            dist("long", incoming), dist("long", outgoing),
            dist("pin", "hornLeft"), dist("pin", "hornRight"),
        ))
    data = np.array(readings)
    gap, arm_in, arm_out, other, first, last, left, right = data.T
    assert np.all(data[:, [0, 3, 4, 5, 6, 7]] > 0)
    if not (first[0] < 1e-5 and last[-1] < 1e-5 and
            last[0] > 0.5 and first[-1] > 0.5):
        raise ValueError(f"Wrong lock order for {route}")

    # The normal points from driver to follower. Positive projection
    # of the driver's velocity closes the gap to a held follower.
    # Positive work on the follower requires its corresponding velocity
    # to have the same sign. Ignore tiny arms close to a radial normal.
    near = gap < 0.016
    compatible = (
        near & (arm_in > 0.005) & (np.gradient(wheel) > 0)
        & (arm_out * np.sign(np.gradient(driven)) > 0.005)
        & (first > 0.03) & (last > 0.03) & (other > 0.03)
        & (left < 0.04) & (right < 0.04)
    )
    i, j = longest(compatible)
    print(route, "closest", gap.min(), "at", phase[gap.argmin()],
          "compatible samples", compatible.sum(), "of", near.sum(),
          "longest", phase[i], phase[j - 1], j - i)
    assert j - i >= 25
    # Verify the signs independently by moving just one member at a
    # time at the centre of the interval. The guard is much larger
    # than the virtual turn, so this is a distance derivative test.
    mid = (i + j) // 2
    base = rows[mid, 1:]
    probe = 0.0001
    for index, sign in ((0, 1), (2 if route == "direct" else 1,
                                  np.sign(np.gradient(driven)[mid]))):
        delta = np.eye(3)[index] * sign * probe
        setpose(*(base + delta))
        forward = dist(*active)
        setpose(*(base - delta))
        reverse = dist(*active)
        if index == 0:
            assert 0 < forward < gap[mid] < reverse
        else:
            assert 0 < reverse < gap[mid] < forward


if __name__ == "__main__":
    load("revised")
    beats = np.asarray(raw["beats"])
    for side, route in enumerate(("direct", "lever")):
        samples = beats[beats[:, 0] == side, 1:]
        np.testing.assert_allclose(samples[:, 0], np.arange(-50, 1051) / 1000)
        check(samples, route)
        # Keep the two paths but feed the other beat's phase to the test.
        try:
            check(beats[beats[:, 0] != side, 1:], route)
        except ValueError as error:
            assert "Wrong lock order" in str(error)
        else:
            raise AssertionError(f"Missed reversed {route} lock order")
