"""Is unit axial compression enough without a tipping couple?

Grant the runner a pure driving torque and an in-plane force opposite
the net fork friction at one height. Test the extended collar before
or after the tooth load, with zero nose force and zero backing shear.
Run at the repository root with Shapely 2.1 and GEOS >= 3.10.
"""

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, solids
from gears import rotation
from pickup_extended import seat
from pickup_fork import axial_face
from pickup_sliding import Trial, run
from scipy.spatial import ConvexHull
from shapely.affinity import affine_transform
from shapely.geometry import Point


class Pressure(Trial):
    def __init__(self, scene, strength=1.0, degree=6):
        super().__init__(scene)
        self.strength = strength
        # Pressure fixed to the fork varies linearly from the shaft in
        # the direction of its two tines' centroid. Scale to be nonnegative
        # everywhere on the possible overlap, even with the collar at a stop.
        centroid = np.array(self.foot.centroid.coords[0])
        self.axis = centroid / np.linalg.norm(centroid)
        self.length = (
            np.linalg.norm(shapely.get_coordinates(self.ring), axis=1).max() + self.end
        )
        self.order(degree)

    track = None

    def solve(self, angle, s, mu, beta, fork_mu=0.2, check=False):
        v = super().solve(angle, s, mu, beta, fork_mu, check)
        if self.track is not None:
            assert beta == 0 and not check
            c, w = self.field(angle, s)
            self.samples.append(self.track(c, fork_mu * w(v)[:2]))
        return v

    def order(self, n):
        u, w = np.polynomial.legendre.leggauss(n)
        u = (u + 1) / 2
        self.spatial = np.outer((1 - u) * w, w) / 4
        b, c = np.meshgrid(u, u, indexing="ij")
        c *= 1 - b
        self.factors = np.stack([1 - b - c, b, c], axis=2).reshape(-1, 3)

    def field(self, angle, slide, transverse=0):
        axes = rotation(angle, False)[:2, :2] @ self.frame
        foot = affine_transform(self.foot, (*axes.T.ravel(), 0, 0))
        collar = affine_transform(self.ring, (*self.frame.T.ravel(), slide, transverse))
        face = foot.intersection(collar)
        triangles = shapely.get_parts(shapely.constrained_delaunay_triangles(face))
        points = shapely.get_coordinates(triangles).reshape(-1, 4, 2)
        xy = (self.factors @ points[:, :3]).reshape(-1, 2)
        weights = (
            np.outer(2 * shapely.area(triangles), self.spatial).ravel() / face.area
        )
        assert abs(weights.sum() - 1) < 1e-10
        gradient = (axes.T @ self.axis) / self.length
        assert np.max(points @ gradient) < 1 + 1e-9
        weights *= 1 - self.strength * (xy @ gradient)
        assert min(weights) > 0
        weights /= weights.sum()
        x, y = xy.T
        r2 = x * x + y * y

        def field(v, j=0):
            # Rotation about (j,v), including lateral travel -j per radian.
            ratio = weights / np.hypot(x - j, y - v)
            return np.array(
                [ratio @ (y - v), ratio @ (j - x), ratio @ (j * x + v * y - r2)]
            )

        return weights @ xy, field


def check(scene):
    model = Pressure(scene)
    support, lag = seat(scene, model)
    web = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    (hub,) = solids(scene, "heart", "steel")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (stone,) = [
        m
        for m in solids(scene, "works", "ruby")
        if np.linalg.norm(m.centroid[:2]) < 0.01
    ]
    (back,) = solids(scene, "runner", "silver")
    f = axial_face(staff, 1)
    g = axial_face(stone, 0)
    pts = shapely.get_coordinates(f) @ rotation(lag, False)[:2, :2].T @ model.frame
    planes = ConvexHull(pts).equations
    zj = (
        staff.bounds[1, 2]
        - hub.bounds[0, 2]
        + web.bounds[1, 2]
        - back.bounds[0, 2]
        + model.h
    )
    print("Fixed direction and radius", model.axis, model.length)
    print("Fork to jewel", zj)
    # The common support under the heart contains a full band through
    # any relative web rotation. The ruby covers all outer vertices of
    # the shoulder, hence the convex hull is exact for normal pressure.
    origin = Point(0, 0)
    for face in (
        axial_face(back, 1),
        axial_face(web, 0),
        axial_face(web, 1),
        axial_face(hub, 0),
    ):
        # The web has extra ports away from the measured thrust band.
        # Include an outer polygon whose inradius exceeds 0.35.
        outside = origin.buffer(0.351, quad_segs=32)
        assert outside.exterior.distance(origin) > 0.35
        assert face.covers(outside.difference(origin.buffer(0.329)))
    outer = np.linalg.norm(pts[ConvexHull(pts).vertices], axis=1)
    assert outer.min() > 0.22 and outer.max() < 0.276
    assert g.covers(origin.buffer(0.28, quad_segs=32).difference(origin.buffer(0.21)))
    # The centres of two uniformly loaded opposite quadrants in the
    # .33-.35 band span at least .33 sinc(pi/4) in every direction.
    reach = 0.33 * np.sinc(0.25)

    def bounds(c, F):
        # The outer load at height h above the fork face is -F. A
        # downward normal in the jewel must then pass through c+hF.
        # Project along n perpendicular to F to exclude all h at once.
        n = np.array([-F[1], F[0]]) / np.linalg.norm(F)
        span = planes[:, :2] @ c + planes[:, 2]
        return [
            n @ c - max(pts @ n),
            max(span),
            max(span + zj * (planes[:, :2] @ F)),
            np.linalg.norm(c + model.h / 2 * F),
        ]

    for strength in [0, 0.5, 0.75, 1]:
        model.strength = strength
        result = []
        for deg in np.arange(310, 360.1, 0.25):
            angle = np.radians(deg)
            c, field = model.field(angle, model.end)
            force = 0.2 * field(0)
            if strength == 0 and deg % 5 == 0:
                center, uniform = Trial.field(model, angle, model.end)
                assert np.linalg.norm(center - c) < 1e-9
                assert np.linalg.norm(force - 0.2 * uniform(0)) < 1e-8
            result.append(
                [*bounds(c, force[:2]), min(np.linalg.solve(support, -force))]
            )
        lo, hi = np.min(result, axis=0), np.max(result, axis=0)
        print(
            "Gradient, min/max separation for any height, fork, jewel, radius at hub, least staff reaction",
            strength,
            lo,
            hi,
        )
        assert hi[3] < reach and lo[4] > 0.05
        if strength == 0:
            assert lo[0] > 0.0022
        elif strength == 0.5:
            assert lo[0] < 0 < hi[0]
        elif strength == 0.75 and model.joined:
            # More contact toward the root moves the pressure center.
            # The fork-height case still fits. Jewel-height reactions
            # now exceed a shoulder plane by about a micron.
            assert -0.0056 < hi[1] < -0.0055
            assert lo[2] < 0 and 0.0010 < hi[2] < 0.0011
        else:
            assert hi[1] < -0.013 and hi[2] < -0.013
    # At the steepest pressure gradient, use the same pressure in
    # motion. Check the complete external load on the combined rotor
    # at every integration evaluation for a shear-free backing.
    model.strength = 1
    model.track = bounds
    model.samples = []
    _, slide, hit = run(model, 0.10, 0)
    assert not hit
    if model.joined:
        assert 0.01057 < slide < 0.01058
    else:
        assert 0.0031 < slide < 0.0033
    model.samples = []
    t, _, hit = run(model, 0.04, 0)
    assert hit
    model.order(10)
    refined, _, hit = run(model, 0.04, 0, refine=True)
    assert hit and abs(t - refined) < 0.0002
    a = np.max(model.samples, axis=0)
    print(
        "Sliding trials, maximum signed distances, largest backing offset",
        len(model.samples),
        a,
    )
    assert a[1:3].max() < 0 and a[3] < reach
    model.track = None
    model.order(6)
    assert not run(model, 0.10, 0.10)[2]
    assert run(model, 0.04, 0.10)[2]


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
