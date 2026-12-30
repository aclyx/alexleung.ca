"""Predict the sweep button from three register pivots in oblique views.

The T of the three pivots constrains the camera up to a two-way tilt
ambiguity. Report the best branch for each height separately. The cap
does not supply scale, angles, focal length, or the height adjustment.
See CENTER-REVIEW.md for the optical sensitivity model and limitations.
"""

import argparse
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from minute_reach import views
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

# Left register, right register, six, sweep cap in native pixels. The
# original reverse_panda.py runs the viewer verification on import.
PICKS = {
    "85": [[292, 217], [541, 290], [371, 374], [409, 241]],
    "86": [[325, 200], [518, 292], [369, 339], [417, 235]],
    "91": [[282, 221], [454, 243], [354, 323], [359, 229]],
    "96": [[333, 233], [598, 69], [555, 246], [457, 118]],
    "101": [[415, 302], [498, 178], [524, 279], [455, 232]],
    **{view.file: [*view.registers, view.hub] for view in views},
}


def project(points, camera, distance, index, distortion):
    # Camera axes point right, down and towards the lens. Positions are
    # in a local frame with +Z towards the glass and the register caps
    # at zero. Pinhole lens centred on the hand axis at the cap level.
    axes, normal = camera[:2], camera[2]

    def pinhole(p):
        return (p @ axes.T) / (1 - p @ normal / distance)[:, None]

    target = pinhole(points)
    uv = target.copy()
    if index > 1:
        for _ in range(6):
            # Trace rays back through both surfaces. Repeat with a small
            # image-plane correction to reach the specified object point.
            origins = uv @ axes
            rays = origins / distance - normal
            rays /= np.linalg.norm(rays, axis=1, keepdims=True)
            origins -= 20 * rays
            for height, eta in ((7.748, 1 / index), (6.68, index)):
                # Central cap approximation from housing.mjs to r=12.
                center = [0, 0, height - 3.899 - 200]
                q = origins - center
                b = np.sum(q * rays, axis=1)
                tau = -b - np.sqrt(b**2 + 200**2 - np.sum(q**2, axis=1))
                origins += tau[:, None] * rays
                assert np.max(np.linalg.norm(origins[:, :2], axis=1)) < 12
                n = (origins - center) / 200
                c = -np.sum(n * rays, axis=1, keepdims=True)
                rays = eta * rays + (eta * c - np.sqrt(1 - eta**2 * (1 - c**2))) * n
            p = origins + rays * (points[:, 2:] - origins[:, 2:]) / rays[:, 2:]
            uv += target - pinhole(p)
        assert np.max(abs(points - p)) < 1e-5
    return uv * (1 + distortion * np.sum(uv**2, axis=1, keepdims=True) / 15**2)


def flat(picks, radius):
    left, right, six, cap = picks
    mid = (left + right) / 2
    m = np.column_stack([right - mid, six - mid]) / radius
    u, s, _ = np.linalg.svd(m)
    # Append the projected height column so that camera rows have
    # equal length and are orthogonal. Either sign is possible.
    v = u[:, 1] * np.sqrt(s[0] ** 2 - s[1] ** 2)
    return cap - mid, v, m, s[0]


def errors(picks, radius, heights, distance=np.inf, index=1, distortion=0):
    observed, v, m, scale = flat(picks, radius)
    if distance == np.inf and index == 1 and not distortion:
        return np.min(
            [
                np.linalg.norm(sign * np.outer(heights, v) - observed, axis=1)
                for sign in (-1, 1)
            ],
            axis=0,
        )

    registers = np.array([[-radius, 0, 0], [radius, 0, 0], [0, radius, 0]])
    caps = np.outer(heights, [0, 0, 1])
    scores = []
    for sign in (-1, 1):
        rows = np.column_stack([m, sign * v]) / scale
        initial = np.vstack([rows, np.cross(*rows)])

        def predict(params, points, initial=initial):
            camera = Rotation.from_rotvec(params[:3]).as_matrix() @ initial
            uv = project(points, camera, distance, index, distortion)
            return params[3] * uv + params[4:]

        def residual(params):
            return (predict(params, registers) - picks[:3]).ravel()

        start = np.r_[0, 0, 0, scale, picks[:2].mean(axis=0)]
        fit = least_squares(residual, start)
        assert np.max(abs(fit.fun)) < 1e-4
        scores.append(np.linalg.norm(predict(fit.x, caps) - picks[3], axis=1))
    return np.min(scores, axis=0)


def levels(scene):
    def height(name):
        return -min(mesh.bounds[0, 2] for mesh in solids(scene, name))

    radius = np.linalg.norm(axis(scene, "second") - axis(scene, "minutes")) / 2
    for name in ("second", "minutes", "hours"):
        assert abs(np.linalg.norm(axis(scene, name)) - radius) < 1e-6
        assert abs(height(name) - 3.899) < 1e-6
    return radius, height("sweep") - height("second")


def rms(scores):
    return np.sqrt(np.mean(np.square(scores), axis=0))


def check(scene, before=None, optics=False):
    radius, level = levels(scene)
    prior = levels(before)[1] if before else 0.748
    heights = np.array([prior, level])
    print("Cap heights above register buttons", heights.round(5))
    oblique = []
    for name, coords in PICKS.items():
        picks = np.asarray(coords, float)
        obs, v, m, scale = flat(picks, radius)
        best = abs(v @ obs) / (v @ v)
        score = errors(picks, radius, heights)
        print(name, "best height, errors px", np.round([best, *score], 3))
        # Keep the nearly axial catalog control in the report. Its
        # scale anisotropy is less than 1%, within pick uncertainty.
        if abs(np.linalg.det(m)) / scale**2 < 0.98:
            oblique.append(picks)
    assert len(oblique) == 6
    zero = np.array([errors(p, radius, heights) for p in oblique])
    print("Oblique RMS px", rms(zero))
    assert np.all(zero[:, 1] < zero[:, 0]) and rms(zero)[1] < 2

    def stress(p):
        return [
            errors(p + step.reshape(4, 2), radius, heights)
            for step in 2 * np.vstack([np.eye(8), -np.eye(8)])
        ]

    worst = np.array([stress(p) for p in oblique]).max(axis=1)
    print("RMS of worst individual ±2 px perturbations", rms(worst))
    if optics:
        for distance, index, distortion in (
            (np.inf, 1.76, 0),
            (250, 1, 0),
            (250, 1.76, 0),
            (100, 1.76, 0),
            (100, 1.76, -0.01),
            (100, 1.76, 0.01),
        ):
            scores = [
                errors(p, radius, heights, distance, index, distortion) for p in oblique
            ]
            print(distance, index, distortion, "RMS px", rms(scores))
            assert rms(scores)[1] < rms(scores)[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--optics", action="store_true")
    args = parser.parse_args()
    check(
        trimesh.load_scene(args.model, process=False),
        trimesh.load_scene(args.before, process=False) if args.before else None,
        args.optics,
    )
