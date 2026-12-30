"""Can drag during the next sweep restore a withdrawn sliding collar?

A conditional quasi-static trial with continuous forward rotation,
parallel flats and an axial load pressing the collar against the web.
Pressure and coefficients are trial parameters. No preload or return
motion is added to playback. Run at the repository root.
"""

import numpy as np
import shapely
import trimesh
from backing_support import backing_limit, backing_loads
from chrono_bridge import MODEL, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import seat
from pickup_crest import collar_bounds, exclude
from pickup_drive import drive_faces, wrench
from pickup_fork import axial_face, continuous_face, drag
from pickup_lap import extension
from pickup_seat import bore, slide_axis
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient


class Trial:
    def __init__(self, scene):
        (bar,) = solids(scene, "finger", "chrome")
        (ring,) = solids(scene, "finger", "silver")
        self.support = backing_limit(scene)
        (fork,) = solids(scene, "levers", "brushed", "runnerSpring")
        self.h = ring.extents[2]
        along = slide_axis(ring, bar)
        self.frame = np.column_stack((along, [-along[1], along[0]]))
        self.faces = drive_faces(scene, self.frame)
        _, lag, *_ = collar_bounds(scene, bar)
        self.end = extension(scene, ring, along, lag)
        self.foot = axial_face(fork, 1)
        self.joined = continuous_face(self.foot)
        self.ring = axial_face(ring, 0)

        self.quad(16)

    def quad(self, n):
        self.nodes, self.weights = np.polynomial.legendre.leggauss(n)

    def field(self, angle, slide):
        # Express the fork contact in the rotating slot frame.
        turn = rotation(angle, False)[:2, :2]
        axes = turn @ self.frame
        moving = affine_transform(self.ring, (*turn.ravel(), *(slide * axes[:, 0])))
        steps = []
        edges = []
        area = 0.0
        center = np.zeros(2)
        for prong in shapely.get_parts(self.foot):
            patch = prong.intersection(moving)
            assert patch.geom_type == "Polygon" and not patch.interiors
            path = np.asarray(orient(patch).exterior.coords) @ axes
            steps.extend(np.diff(path, axis=0))
            edges.extend(path[:-1])
            center += patch.area * (np.asarray(patch.centroid.coords[0]) @ axes)
            area += patch.area
        center /= area
        step, start = np.array(steps), np.array(edges)
        p = start[:, None, :] + (self.nodes + 1)[None, :, None] * step[:, None, :] / 2

        def drag_at(v):
            # For positive rotation, v = d(slide)/d(angle). The local
            # slip field is rotation about (0,v). Green's theorem gives
            # force -integral r (dx,dy) and the moment about that point
            # -integral r (x dy - (y-v) dx)/3. Return to the staff axis.
            radius = np.hypot(p[:, :, 0], p[:, :, 1] - v) @ self.weights / (2 * area)
            fx, fy = -radius @ step
            moment = (
                -(radius @ (start[:, 0] * step[:, 1] - (start[:, 1] - v) * step[:, 0]))
                / 3
                - v * fx
            )
            return np.array([fx, fy, moment])

        return center, drag_at

    def reaction(self, mu):
        # During outward slip the two staff faces apply inward friction.
        rays = []
        for p, n in zip(*self.faces, strict=True):
            tangent = np.array([-n[1], n[0]])
            rays.append(wrench(p, n - mu * np.sign(tangent[0]) * tangent))
        return np.array(rays).T

    def solve(self, angle, s, mu, beta, fork_mu=0.2, check=False):
        center, drag_at = self.field(angle, s)

        def residual(v, k=1.0, inspect=False):
            rays = self.reaction(mu * k)
            b = beta * k
            w = drag_at(v)
            # Unit axial load, shear normalized by the total local drag.
            # The backing co-rotates. Its drag on the sliding collar acts
            # inward. Apply the flat forces at mid-height. Balance both
            # tilt moments to recover the required pressure centre.
            support = center + self.h / 2 * fork_mu * (w[:2] + [b, 0])
            w[0] -= b
            w[2] += b * support[1]
            normal = np.linalg.solve(rays[1:], -w[1:])
            err = w + rays @ normal
            if inspect:
                assert normal.min() > 0 and np.linalg.norm(err) < 1e-9
                return normal.min(), min(backing_loads(support, self.support))
            return err[0]

        zero = residual(0)
        if zero > 0:
            v = brentq(residual, 0, 0.35)
            k = 1.0
        else:
            # A sticking witness, scaling both static shears until
            # the unused radial equation also balances.
            v = 0.0
            k = brentq(lambda t: residual(0, t), 0.0, 1.0)
        test = residual(v, k, True)
        return (v, zero, k, *test) if check else v


def run(model, mu, beta, start=-1.0, fork=0.2, refine=False):
    # Assume the advance starts at 310 degrees with the forward
    # drive flats already seated. Stop integration at the slot end.
    def f(a, x):
        s = min(model.end, x[0])
        return [model.solve(a, s, mu, beta, fork)]

    def target(a, x):
        return x[0] - model.end

    target.terminal = True
    p = solve_ivp(
        f,
        np.radians([310, 350]),
        [start * model.end],
        events=target,
        atol=1e-11 if refine else 1e-9,
        rtol=1e-9 if refine else 1e-7,
        max_step=0.005 if refine else 0.015,
    )
    assert p.success and np.min(np.diff(p.y[0])) >= -1e-10
    print(
        "Flat friction, backing ratio, initial slide, last angle, slide, reached stop",
        mu,
        beta,
        p.y[0, 0],
        np.degrees(p.t[-1]),
        p.y[0, -1],
        p.status,
    )
    return np.degrees(p.t[-1]), p.y[0, -1], bool(p.status)


def check(scene):
    model = Trial(scene)
    print("Symmetric loaded travel", model.end)
    # Check both limits, including the actual slot walls at the
    # retracted end. All half-space tests are affine in the slide.
    (collar,) = solids(scene, "finger", "silver")
    (bar,) = solids(scene, "finger", "chrome")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    _, lag, *_ = collar_bounds(scene, bar)
    v = staff.vertices[:, :2] @ rotation(lag, False)[:2, :2].T
    planes = bore(collar)
    for s in [-model.end, 0, model.end]:
        wall = (v - s * model.frame[:, 0]) @ planes[:, :2].T + planes[:, 2]
        assert abs(np.max(wall)) < 1e-7
    # Through the final approach, enclose every intermediate radial
    # position. Include the crest of the next tooth with the transfer
    # on either of its two backlash flanks against a seated counter.
    delta = np.r_[model.end * model.frame[:, 0], 0]
    swept = trimesh.convex.convex_hull(
        np.vstack((bar.vertices + delta, bar.vertices - delta))
    )
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    pose = {"rotation": {"counter": 0.0, "transfer": 0.0}, "translation": {}}
    counter.place(pose)
    for sign in (-1, 1):
        transfer.place(pose, seat(counter, transfer, pose, sign))
        exclude(swept, transfer, 310, 350, 0.0006)
    # The rotated pressure field at zero slide speed must reproduce
    # the independent scalar projection in pickup_fork.
    for a in range(310, 351, 4):
        t = np.radians(a)
        for s in [-model.end, 0, model.end]:
            expected = drag(model.foot, model.ring, model.frame[:, 0], t, s)
            assert abs(model.field(t, s)[1](0)[0] - expected) < 1e-10
    arrivals = []
    for mu, beta in [
        (0.10, 0),
        (0.10, 0.10),
        (0.10, 0.30),
        (0.15, 0),
        (0.15, 0.10),
        (0.23256, 0),
    ]:
        angle, slide, reached = run(model, mu, beta)
        if mu == 0.10 and beta <= 0.10:
            assert reached and angle < 335
            arrivals.append(angle)
        elif model.joined and mu == 0.15 and beta == 0:
            # The level web of the fork now supplies enough radial
            # drag to reach the end at this trial flat friction.
            assert reached and 334.83 < angle < 334.84
        else:
            assert not reached
        if model.joined and beta == 0.30:
            assert -0.01420 < slide < -0.01419
        elif model.joined and mu == 0.15 and beta == 0.10:
            assert 0.00437 < slide < 0.00438
        elif beta == 0.30 or mu > 0.23:
            assert abs(slide + model.end) < 1e-8
    # The total load can scale. Keep a check on the required support
    # distribution and compare changes in the assumed fork coefficient.
    for mu in [0.10, 0.20, 0.30]:
        probes = np.array(
            [
                model.solve(np.radians(a), s, 0.10, 0.10, mu, True)
                for a in np.arange(310, 351)
                for s in np.linspace(-model.end, model.end, 9)
            ]
        )
        print(
            "Fork, min/max speed, radial residual at onset, factor, normal, sector",
            mu,
            probes.min(0),
            probes.max(0),
        )
        assert probes[:, 0].min() > 0
        if model.joined:
            # Greater pressure eccentricity at the heel shifts more
            # force onto the opposing sector. Both remain compressed.
            assert 0.1630 < probes[:, 4].min() < 0.1638
        else:
            assert probes[:, 4].min() > 0.17
    model.quad(32)
    for reference, beta in zip(arrivals, [0, 0.10], strict=True):
        angle, _, reached = run(model, 0.10, beta, refine=True)
        assert reached and abs(reference - angle) < 0.0002
    for s in [-0.019, 0, 0.019]:
        assert run(model, 0.10, 0.10, s / model.end)[2]


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
