"""Effect of replacing only the follower and toe by exact circular lands.

Keep the post, wall, wire, four candidate reactions and range of yoke
angles unchanged. This is a sensitivity study of unilateral support,
without any claim that the real studs have these nominal radii.
"""

import numpy as np
from scipy.optimize import brentq
from stop_detent import angle
from stop_hairpin import Return, rotate, settings
from stop_lifted import Lifted
from stop_support import inputs


class Circles(Return):
    def __init__(self, scene):
        super().__init__(scene)
        params = settings()["driver"]
        self.follow = params["follower"]
        self.toe = params["toe"]
        self.radius = params["stud"] + params["radius"]
        for poly, center, radius in [
            (self.T, self.toe, params["radius"]),
            (self.F, self.follow, params["stud"]),
        ]:
            assert np.max(abs(np.linalg.norm(poly - center, axis=1) - radius)) < 2e-7

    def support(self, q, yoke):
        t = self.toe @ rotate(q[2] + q[3]) + q[:2]
        f = self.follow @ rotate(yoke) + (self.Y - self.O)[:2]
        d = np.linalg.norm(t - f) - self.radius
        return d, d


def check():
    scene, models, centers, poses = inputs()
    end = angle(Lifted(models, centers, poses[0]).bodies["follower"])
    w = Circles(scene)
    free = brentq(lambda x: w.solve(x, 0)[3], 0.005, 0.015)
    zero = brentq(lambda x: w.reactions(x, 0)[1][1], 0.01, 0.03, xtol=1e-8)
    print("Zero bend and zero post reaction", free, zero)
    assert free < 0.0184 < zero < 0.0185
    assert w.reactions(zero - 1e-6, 0)[1][1] < 0 < w.reactions(zero + 1e-6, 0)[1][1]
    turns = []
    for i, lo, hi in [(0, 0.032, 0.045), (1, 0.07, 0.084)]:
        r = brentq(lambda t, k=i: w.solve(t, k)[3] - w.solve(t, k + 1)[3], lo, hi)
        q, a = w.check(r, i)
        p, b = w.check(r, i + 1)
        print("Crossing", r, "jump", np.linalg.norm(q[:2] - p[:2]), "forces", a, b)
        turns.append(r)
    bad = []
    for i, t in enumerate(np.linspace(free, end, 129)):
        k = np.searchsorted(turns, t)
        _, force = w.reactions(t, k)
        assert min(force[[0, 2, 3]]) > 0
        assert (force[1] < 0) == (t < zero)
        if force[1] < 0:
            assert k == 0
            bad.append(i)
    print("Stations requiring tension at post edge 3", bad)
    assert bad == list(range(17))
    # Check the same yoke angle inside the very short interval where
    # the faceted studs lose compression a second time.
    faceted = Return(scene)
    sample = 0.02177
    f = faceted.reactions(sample, 0)[1][1]
    c = w.check(sample, 0)[1][1]
    assert f < 0 < c
    print("Post pressure at", sample, "faceted and circular", f, c)
    delta = w.check(end, 2)[0][3] - faceted.check(end, 2)[0][3]
    assert abs(delta) < 5e-6
    print("Change in full-pull bend with circular lands", delta)


if __name__ == "__main__":
    check()
