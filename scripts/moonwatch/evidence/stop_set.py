"""Test whether changing the free bend of 082 alone can sustain the pull.

Same bearing seats and one in-plane return mode as stop_hairpin and
stop_bend. This test estimates no actual torque, preload or modulus.
"""

import numpy as np
from pickup_chain import read
from scipy.optimize import brentq
from stop_bend import Beam, capacity, hairpin, solve
from stop_detent import angle
from stop_hairpin import Return
from stop_lifted import Lifted
from stop_support import inputs

STROKES = """
import {selectorPosition} from './src/features/moonwatch/mechanism.ts';
let p=selectorPosition(0);
const paths=[1,-1].map(direction=>Array.from({length:1001},(_,i)=>{
  const stem=direction>0 ? i/1000 : 1-i/1000;
  p=selectorPosition(stem,p);
  return [stem,p.yoke,p.travel,p.stop];
}));
console.log(JSON.stringify(paths));
"""


def check():
    scene, models, centers, poses = inputs()
    cases = [Lifted(models, centers, p) for p in poses]
    beam = Beam(scene)
    demand = hairpin(scene, cases[0])
    limits = []
    for scale in [0, 1e-9, 3e-9]:
        play, _, r, n, _ = solve(scene, cases, centers, beam, scale)
        y = centers["yoke"] - play.O
        limits.extend(
            capacity(beam, r[:4], n[:4], play.O, y, nu) for nu in [0, 0.30, 0.49]
        )
    # Use the least restrictive limit from the three seats, even though
    # those reaction sets need not be available during continuous motion.
    fraction = max(limits) / demand
    wire = Return(scene)
    end = angle(cases[0].bodies["follower"])
    full = wire.check(end, 2)[0][3]
    qfree = full * (1 - fraction)
    print(
        "Largest modulus ratio at zero set, minimum free bend at equal moduli",
        fraction,
        qfree,
    )
    stations = wire.stations(end)
    # The four reactions computed for positive restoring moment have
    # unique amplitudes. Reversal of the moment reverses all four signs.
    trials = [(t, q[3], f.min(), f.max()) for t, q, f in stations if f is not None]
    a, b, least, most = np.array(trials).T
    assert len(trials) == 129 and np.all(np.diff(b) > 0)
    if wire.turns is None:
        assert least.min() > 0
    else:
        # The failed early seats already need forces of opposite signs.
        # Reversing the spring moment cannot make all four compressive.
        assert np.flatnonzero(least <= 0).tolist() == [*range(17), 22]
        assert np.all(most > 0)
    i = np.searchsorted(b, qfree)
    assert np.all(least[i - 1 :] > 0)
    print(
        "Bends below threshold, compressive before changing free set",
        i,
        "of",
        len(trials),
        np.count_nonzero(least[:i] > 0),
        a[i - 1 : i + 1],
        b[i - 1 : i + 1],
    )
    assert a[i - 1] > 0.062
    k = 2
    if wire.turns is not None:
        # The new rounded stud still bears on the middle post pair
        # when the threshold bend is reached. Check both sides.
        k = np.searchsorted(wire.turns, a[i - 1])
        assert k == np.searchsorted(wire.turns, a[i]) == 1
    onset = brentq(lambda t: wire.solve(t, k)[3] - qfree, a[i - 1], a[i])
    assert abs(wire.check(onset, k)[0][3] - qfree) < 1e-10
    print("Earliest onset in trial", onset, "full seat", end)
    assert 0 < fraction < 0.26 and qfree > 0.054
    # Compare with the prescribed stud and follower travel, even though
    # the positive restoring pressure they would need is no longer present.
    for stroke in read(STROKES):
        travel = np.array(stroke)
        above = travel[:, 1] > onset
        (j,) = np.flatnonzero(above[:-1] != above[1:])
        print("Crossing, stem fraction, yoke, slider and stop", travel[j : j + 2])
        assert travel[j : j + 2, 0].min() > 0.6


if __name__ == "__main__":
    check()
