"""How much forward load can the collar sustain at low flat friction?"""

import numpy as np
import trimesh
from backing_support import backing_loads
from chrono_bridge import MODEL
from pickup_drive import wrench
from pickup_extended import FORK, seat
from pickup_lap import static_limit, trial
from pickup_sliding import Trial, run


def check(scene):
    model = Trial(scene)
    supports, _ = seat(scene, model)
    positions = []
    trial(scene, 128, True, observe=lambda a, _, load: positions.append((a, load)))
    w = []
    centers = []
    for a, _ in positions:
        center, field = model.field(a, model.end)
        w.append(field(0))
        centers.append(center)
    w = np.array(w)
    loads = np.array([q[1] for q in positions])
    angles = np.degrees([q[0] for q in positions])
    x, y = np.max(model.faces[0], axis=0)
    print(
        "max nose alone needed", max(static_limit(model.faces, load) for load in loads)
    )
    # A linear functional vanishing on the two rays for full
    # outward flat friction is nonpositive on both opposing rays
    # and on the inward wall normal. At a negative dot product
    # with the nose wrench this gives an upper bound on pressure.
    for mu in [0.04, 0.05]:
        test = np.array([1, -mu * mu * y / x, -mu / x])
        rays = np.array(
            [wrench(p, n + [mu, 0]) for p, n in zip(*model.faces, strict=True)]
        ).T
        weak = np.array(
            [wrench(p, n - [mu, 0]) for p, n in zip(*model.faces, strict=True)]
        ).T
        assert np.linalg.norm(test @ rays) < 1e-8 and max(test @ weak) < 1e-9
        assert test @ supports[:, 2] < 0
        slope = loads @ test
        assert slope.min() < 0
        sensitivity = []
        for outward_shear in (-0.10, 0, 0.10):
            # Positive outward_shear denotes the backing opposing incipient inward
            # slip. Static coefficients at the faces are only trial values.
            Y = centers + model.h / 2 * FORK * (w[:, :2] - [outward_shear, 0])
            assert all(min(backing_loads(p, model.support)) > 0 for p in Y)
            F = FORK * (
                w
                + outward_shear
                * np.column_stack((np.ones(len(w)), np.zeros(len(w)), -Y[:, 1]))
            )
            assert (F @ test).min() > 0
            bounds = np.full(len(w), np.inf)
            mask = slope < 0
            bounds[mask] = -(F @ test)[mask] / slope[mask]
            i = bounds.argmin()
            # Exhibit all contacts at the worst station's limiting force
            # using only the two saturated flats and an inward end force.
            A = np.column_stack((rays, supports[:, 2]))
            low = np.linalg.solve(A, -F.T)
            high = np.linalg.solve(A, -(F + bounds[i] * loads).T)
            assert min(low.min(), high.min()) >= -1e-8
            assert abs(high[2, i]) < 1e-7
            sensitivity.append(bounds[i])
            assert i == len(loads) - 1
            assert test @ (F[i] + (bounds[i] + 1e-5) * loads[i]) < 0
            print(mu, outward_shear, "capacity and angle", bounds[i], angles[i])
        assert np.min(np.diff(sensitivity)) > 0
        if model.joined:
            # Uniform trial at the same limiting angle. The level web
            # of the U contributes additional outward friction.
            expected = ([0.30389, 0.37566, 0.44743] if mu == 0.04
                        else [0.47837, 0.58592, 0.69348])
            np.testing.assert_allclose(sensitivity, expected, atol=1e-5, rtol=0)
        else:
            assert 0.27 < min(sensitivity) < max(sensitivity) < 0.65
        assert run(model, mu, 0.10)[2]


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
