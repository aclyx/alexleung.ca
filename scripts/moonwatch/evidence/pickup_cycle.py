"""Join the withdrawn slides to the next turn without a radial reset.

Prescribe positive staff rotation with the loaded flats retained. Test
the two stationary reset tails and the backlash and lift on the next
turn. The web's initial capture and the source of fork pressure remain
open. Run at the repository root in the assembly environment.
"""

import counter_load
import numpy as np
import pickup_depart
import pickup_takeup
import trimesh
from chrono_bridge import MODEL, solids
from pickup_crest import collar_bounds, register
from pickup_orbit import Orbit, samples


def run(scene):
    starts = pickup_depart.check(scene)
    at_zero = pickup_takeup.check(scene)
    cases = [(6, beta, s) for beta, s in starts.items()] + [(16, 0, at_zero)]
    o = Orbit(scene, 0)
    a = np.linspace(-o.lag, np.radians(350), 701)
    traces = []
    for minute, beta, s in cases:
        o.beta = beta
        sections = o.path(s, True, start=-np.degrees(o.lag))
        path = np.array(list(samples(sections, a)))
        assert abs(path[0] - s) < 1e-10 and abs(path[-1] - o.hi) < 1e-10
        assert abs(path[400] - o.lo) < 1e-9
        assert sections[-2][1] == o.hi and np.degrees(sections[-2][0]) < 324
        print(
            "Reset, backing coefficient, slide at zero, final extension at pickup angle",
            minute,
            0.2 * beta,
            s,
            np.degrees(sections[-2][0]),
        )
        traces.append(path)
    assert o.min_flat > 0
    # No estimate of actual applied torque. Carry just the zero-shear
    # cases to the next *loaded* arc. Test both ends of free play.
    rocker, load = counter_load.check(scene)
    (bar,) = solids(scene, "finger", "chrome")
    play, lag, *_ = collar_bounds(scene, bar)
    assert abs(lag - o.lag) < 1e-9
    leads, _, pitch, _ = register(scene)
    # Bound the just-before-crest angle separately from the older
    # half-pitch trial. No reassignment of tooth spaces during a turn.
    delta = np.degrees(2 * np.pi + leads - play - (load[-1, 1] + lag))
    other = delta + np.degrees(pitch)
    print(
        "Drive turn margin to last resisting station, displayed captured space (deg)",
        delta,
    )
    print("One further pitch (deg)", other)
    assert (delta > 0).sum() == 1 and max(delta) < 0.04
    assert 0.28 < other.min() < 0.29
    return a, np.array(traces), rocker, load, delta


if __name__ == "__main__":
    run(trimesh.load_scene(MODEL, process=False))
