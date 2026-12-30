"""Local in-plane seats for the yoke return at fixed rocker axes.

Run from the repository root with the assembly dependencies. Positive bend
means closing the hairpin, starting from its exported shape. This assumes
a passive return in the one deformation mode used for playback. No spring
rate, friction, axial retention or initial load is inferred.
"""

import json
import subprocess

import fcl
import numpy as np
import trimesh
from assembly import shape
from keyless_contact import gap, pieces
from scipy.optimize import brentq, root
from scipy.spatial import ConvexHull
from stop_detent import angle
from stop_drive import turn
from stop_feed import arm, normal
from stop_lifted import Lifted
from stop_support import contacts, inputs
from yoke_leaf import leaf_shapes

FILM = 2e-7
# Candidate pairs of inner edges, numbered from the short arm. Solved
# and checked as separate local contact sets. Others are not excluded.
COARSE = ((0, 3), (6, 7), (6, 10))
ROUNDED = ((0, 3), (3, 6), (6, 10))


def section(mesh, origin):
    z = np.unique(mesh.vertices[:, 2])
    assert len(z) == 4
    return (
        np.unique(mesh.vertices[mesh.vertices[:, 2] == z[1], :2], axis=0) - origin[:2]
    )


def hull(mesh, origin):
    xy = section(mesh, origin)
    return np.asarray(xy[ConvexHull(xy).vertices])


def outward(q):
    v = np.roll(q, -1, axis=0) - q
    n = np.column_stack([v[:, 1], -v[:, 0]])
    return n / np.linalg.norm(n, axis=1)[:, None]


def rotate(a):
    return turn(a)[:2, :2].T


def body(mesh, origin=None):
    if origin is None:
        origin = np.zeros(3)
    return fcl.CollisionObject(
        shape(mesh.vertices - origin, mesh.faces), fcl.Transform(turn(0), origin)
    )


def settings():
    code = """
    import {yokeWire,yokeReturn,pose,initialClock} from './src/features/moonwatch/mechanism.ts';
    const {yoke:start}=pose(initialClock()).rotation;
    console.log(JSON.stringify({wire:yokeWire,driver:yokeReturn,start}));
    """
    return json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", code])
    )


class Return:
    def __init__(self, scene):
        self.O = O = scene.graph["yokeSpring"][0][:3, 3]
        self.Y = Y = scene.graph["yoke"][0][:3, 3]
        springs = list(pieces(scene, "yokeSpring"))
        (self.strip,) = [m for m in springs if m.extents[1] > 3]
        (toe,) = [m for m in springs if m.bounds[1, 1] < 3]
        (post,) = [m for m in springs if 0.48 < m.extents[0] < 0.51]
        (wall,) = [
            m
            for m in pieces(scene, "dialPlate")
            if -7.6 < m.bounds[0, 0] < -7.5 and 2.5 < m.bounds[0, 1] < 2.65
        ]
        yoke = list(pieces(scene, "yoke"))
        (pin,) = [
            m for m in yoke if m.extents[1] < 0.5 and 2 < m.bounds.mean(axis=0)[1] < 3
        ]
        self.wire = trimesh.util.concatenate([self.strip, toe])
        self.wire.merge_vertices()
        self.bodies = {
            "post": body(post),
            "wall": body(wall),
            "pin": body(pin, Y),
            "remainder": body(
                trimesh.util.concatenate([m for m in yoke if m is not pin]), Y
            ),
        }
        self.T = hull(toe, O)
        self.F = hull(pin, Y)
        self.post = COARSE if len(self.F) == len(self.T) == 20 else ROUNDED
        self.turns = None
        self.P = hull(post, O)
        H = hull(wall, O)
        k = np.argmin(outward(H)[:, 0])
        self.n = outward(H)[k]
        self.corner = H[k]
        wire = section(self.strip, O)
        self.heel = wire[(wire[:, 0] > 0.72) & (wire[:, 1] < -1)]
        arc = wire[np.linalg.norm(wire, axis=1) < 0.28]
        arc = arc[arc[:, 1] > 0]
        self.arc = arc[np.argsort(np.arctan2(arc[:, 1], arc[:, 0]))]
        assert len(self.arc) == 35 and len(self.heel) == 2
        # Check an actual common contact plane inside the straight lands.
        lands = [
            np.unique(m.vertices[:, 2])[1:3] for m in [self.strip, toe, post, pin, wall]
        ]
        lo, hi = max(t[0] for t in lands), min(t[1] for t in lands)
        assert hi > lo
        print("Mount, yoke, common contact Z", O, Y, lo, hi)
        data = settings()
        w, d = data["wire"], data["driver"]
        self.start = data["start"]
        np.testing.assert_allclose(d["anchor"], O[:2])
        # flexSelectorSpring distributes a fraction of the relative angle
        # at each material station. The two bevel corners below Y=0 use
        # its tapered slip rule rather than the arc formula.
        r = (w["inner"] + w["outer"]) / 2
        lengths = np.array([-w["bend"][1] - w["bevel"], -d["toe"][1] - d["radius"]])
        total = sum(lengths) + np.pi * r
        self.share = (
            lengths[0] + r * np.arctan2(self.arc[:, 1], self.arc[:, 0])
        ) / total
        ends = wire[(np.linalg.norm(wire, axis=1) < 0.28) & (wire[:, 1] < 0)]
        self.ends = ends[np.argsort(-ends[:, 0])]
        slope = np.array(
            [
                (w["outer"] - w["bend"][0]) / w["bend"][1],
                (-r - d["toe"][0]) / d["toe"][1],
            ]
        )
        self.arm = self.ends[:, 0] + self.ends[:, 1] * slope
        self.slip = (lengths + self.ends[:, 1]) / total * [1, -1]
        self.pn = outward(self.P)
        self.pc = (self.pn * self.P).sum(axis=1)

    def gaps(self, q, yoke):
        shift, beta, alpha = q[:2], q[2], q[3]
        short, long = rotate(beta), rotate(beta + alpha)
        a = beta + alpha * self.share
        x = (
            self.arc * np.cos(a)[:, None]
            + np.column_stack([-self.arc[:, 1], self.arc[:, 0]]) * np.sin(a)[:, None]
        )
        slip = self.slip * alpha
        e = self.ends + np.column_stack(
            [self.arm * (np.cos(slip) - 1), self.arm * np.sin(slip)]
        )
        x = np.vstack([e[0] @ short, x, e[1] @ long]) + shift
        # Separating axes of each arc segment against the post, then
        # heel against the long wall, then both faceted studs.
        n = outward(x)[:-1]
        g = (x[:-1] * n).sum(axis=1) - (self.P @ n.T).max(axis=0)
        p = x @ self.pn.T - self.pc
        post = np.maximum(g, np.minimum(p[:-1], p[1:]).max(axis=1))
        wall = ((self.heel @ short + shift - self.corner) @ self.n).min()
        return np.r_[post, wall, max(self.support(q, yoke))]

    def support(self, q, yoke):
        t = self.T @ rotate(q[2] + q[3]) + q[:2]
        f = self.F @ rotate(yoke) + (self.Y - self.O)[:2]
        axes = np.vstack([outward(f), -outward(t)])
        gaps = (t @ axes.T).min(axis=0) - (f @ axes.T).max(axis=0)
        return gaps[: len(f)].max(), gaps[len(f) :].max()

    def solve(self, t, k, open_second=0.0):
        seed = (
            [-0.0105, 0.0005, 0.009, t - 0.009]
            if k == 0
            else [-0.0075, -0.0065, 0.00765, t - 0.009]
        )

        def active(x):
            gaps = self.gaps(x, t)[[*self.post[k], -2, -1]] - FILM
            gaps[1] -= open_second
            return gaps

        q = root(active, seed, tol=1e-11).x
        assert np.max(abs(active(q))) < 1e-10
        return q

    def reactions(self, t, k):
        q = self.solve(t, k)
        assert self.gaps(q, t).min() > FILM - 1e-9

        # Dg.T @ f balances one negative unit of generalized restoring
        # moment. First three rows are force and rigid moment balance.
        def active(x):
            return self.gaps(x, t)[[*self.post[k], -2, -1]]

        h = 1e-8
        J = np.stack(
            [(active(q + d) - active(q - d)) / (2 * h) for d in h * np.eye(4)], axis=1
        )
        np.testing.assert_allclose(np.linalg.norm(J[:, :2], axis=1), 1, atol=1e-6)
        force = np.linalg.solve(J.T, [0, 0, 0, 1])
        assert abs(np.linalg.det(J)) > 0.01
        return q, force

    def check(self, t, k):
        q, force = self.reactions(t, k)
        assert force.min() > 0
        return q, force

    def switches(self):
        # The separating axis switches from a follower edge to a toe
        # edge and back. Probe on both sides of each discontinuity.
        def difference(t):
            a, b = self.support(self.solve(t, 0), t)
            return a - b

        def pressure(t):
            return self.reactions(t, 0)[1][1]

        first = brentq(difference, 0.0183, 0.0184)
        second = brentq(difference, 0.0218, 0.02185)
        zero = brentq(pressure, 0.0217, 0.0218, xtol=1e-8)
        for t in (first, second):
            before, after = t - 1e-6, t + 1e-6
            assert difference(before) * difference(after) < 0
            assert pressure(before) < 0 < pressure(after)
            print(
                "Edge change, pressure before and after",
                t,
                pressure(before),
                pressure(after),
            )
        assert first < zero < second
        assert pressure(zero - 1e-6) > 0 > pressure(zero + 1e-6)
        print("Loss of pressure on the same facet", zero)

    def rounded(self, end):
        self.switches()
        # Seek equal closure in each overlap interval. Solve for
        # both branches at each crossing and check their reactions.
        free = brentq(lambda t: self.solve(t, 0)[3], 0.005, 0.015)
        turns = []
        for i, lo, hi in [(0, 0.0366, 0.038), (1, 0.078, 0.0787)]:
            t = brentq(
                lambda u, k=i: self.solve(u, k)[3] - self.solve(u, k + 1)[3], lo, hi
            )
            a, b = [self.check(t, k)[0] for k in (i, i + 1)]
            jump = np.linalg.norm(a[:2] - b[:2])
            print("Equal bends at", t, a, b, "jump", jump)
            assert jump > 0.001
            turns.append(t)
        self.turns = turns
        q0 = self.solve(free, 0)
        print("First touch with zero bend", free, q0)
        trials = [(t, q0, None) for t in np.linspace(self.start, free, 17)[:-1]]
        rejected = []
        for i, t in enumerate(np.linspace(free, end, 129)):
            k = np.searchsorted(turns, t)
            q, force = self.reactions(t, k)
            # Keep all 129 contact and bend checks. A negative normal
            # cannot be used as an available holding force. At zero bend
            # this tests the response to a unit restoring moment only.
            if force.min() <= 0:
                # Release only that edge. Holding the other three
                # contacts while reducing bend gives an independent
                # check on the sign of the linear reaction.
                away = self.solve(t, k, open_second=1e-6)
                assert self.gaps(away, t).min() > FILM - 1e-9
                assert away[3] < q[3]
                assert k == 0 and force[1] < 0 and min(force[[0, 2, 3]]) > 0
                for j in (1, 2):
                    assert self.gaps(self.solve(t, j), t).min() < 0
                rejected.append(i)
            trials.append((t, q, force))
        print("Stations requiring tension at post edge 3", rejected)
        assert rejected == [*range(17), 22]
        return trials

    def stations(self, end):
        if self.post == ROUNDED:
            return self.rounded(end)
        # Solve the onset of bend, a change of local minimum and a
        # continuous facet handoff separately. Check both solutions
        # at the equal-bend crossing, without interpolating between them.
        free = brentq(lambda t: self.solve(t, 0)[3], 0.005, 0.015)
        flip = brentq(lambda t: self.solve(t, 0)[3] - self.solve(t, 1)[3], 0.055, 0.057)
        edge = brentq(lambda t: self.gaps(self.solve(t, 1), t)[10] - FILM, 0.059, 0.062)
        q0 = self.check(free, 0)[0]
        a, b = [self.check(flip, i)[0] for i in (0, 1)]
        np.testing.assert_allclose(
            self.check(edge, 1)[0], self.check(edge, 2)[0], atol=1e-8
        )
        print("Zero bend at yoke angle and pose", free, q0)
        print(
            "Two equal bends at yoke angle",
            flip,
            a,
            b,
            "jump",
            np.linalg.norm(a[:2] - b[:2]),
        )
        print("Continuous post facet change at", edge)
        assert np.linalg.norm(a[:2] - b[:2]) > 0.008
        # In the loose interval this same unstressed placement can stay
        # still. End of loading is specific to this branch and free shape.
        trials = [(t, q0, None) for t in np.linspace(self.start, free, 17)[:-1]]
        for t in np.linspace(free, end, 129):
            k = 0 if t < flip else 1 if t < edge else 2
            trials.append((t, *self.check(t, k)))
        return trials

    def replay(self, trials):
        poses = [{"rotation": {"yokeSpring": q[3]}} for t, q, f in trials]
        shapes = leaf_shapes(self.wire, self.O, poses, driver="yokeSpring")
        b = self.bodies
        results = []
        unsupported = []
        for t, q, force in trials:
            pivot = self.O + np.r_[q[:2], 0]
            b["wire"] = fcl.CollisionObject(
                shape(shapes[q[3]], self.wire.faces),
                fcl.Transform(turn(q[2] + q[3]), pivot),
            )
            for k in ("pin", "remainder"):
                b[k].setRotation(turn(t))
            d, r, n = contacts(
                b, [("wire", "post"), ("wire", "wall"), ("pin", "wire")], self.Y
            )
            assert gap(b["wire"], b["remainder"]) > 0.01
            np.testing.assert_allclose(d[:2], FILM, atol=1e-7)
            if force is None:
                assert d[-1] > FILM
                continue
            np.testing.assert_allclose(d[-1], FILM, atol=3e-7)
            moment = np.cross(r[-1], n[-1])[2]
            assert moment < 0
            if force.min() < 0:
                unsupported.append(np.r_[d, moment, force])
            else:
                assert force.min() > 0
                results.append(np.r_[d, moment, force])
        if unsupported:
            print(
                "Unsupported count and negative reactions",
                len(unsupported),
                np.min(unsupported, axis=0)[5],
                np.max(unsupported, axis=0)[5],
            )
        assert len(results) + len(unsupported) == 129
        print("Unbent loose and seated samples", len(trials) - 129, len(results))
        print(
            "Post, wall and follower gaps, signed yoke arm, four reactions per unit restoring moment"
        )
        print("Minimum", np.min(results, axis=0))
        print("Maximum", np.max(results, axis=0))
        print("Hold offset, short angle, relative bend", trials[-1][1])
        print("Hold gaps, arm and reactions", results[-1])
        return -results[-1][3]


def check():
    scene, models, centers, poses = inputs()
    cases = [Lifted(models, centers, p) for p in poses]
    end = angle(cases[0].bodies["follower"])
    assert all(abs(angle(c.bodies["follower"]) - end) < 1e-10 for c in cases)
    wire = Return(scene)
    trials = wire.stations(end)
    ret = wire.replay(trials)
    b = cases[0].bodies
    stud, ns = normal(b, "stud", "inner", -1e-7)
    follower, nf = normal(b, "follower", "flank", 1e-7)
    l = centers["settingLever"]
    gain = ret * arm(follower, -nf, l) / (-arm(stud, ns, l) * arm(follower, nf, wire.Y))
    assert gain > 0
    print("Extra stem tension per unit seated follower load", gain)


if __name__ == "__main__":
    check()
