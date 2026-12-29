"""Read the last two pairs from a GLB. Optional argument overrides the asset.

Compare each pinion with the wheel on its own staff, then check its working
flanks against the driver on the adjacent staff. Angles, margins and bounds
are model regression targets only. See TRAIN-MESH.md for the photo limits.
"""

import sys
from math import cos, radians, sin, sqrt, tan, tau

import numpy as np
import trimesh
from assembly import MODEL
from chrono_bridge import axis, solids
from pinion_profile import fit, star, tips
from power_path import radii, teeth

def profile(mesh, count, pitch, angle):
    # Exclude the web and the radial dedendum below the base circle.
    # Each working station has two corners per tooth on each face.
    base = pitch * cos(angle)
    corners = np.unique(mesh.vertices, axis=0)
    r = np.linalg.norm(corners[:, :2], axis=1)
    tip = r.max()
    shoulder = r[r < tip - 1e-5].max()
    assert np.count_nonzero(r > tip - 1e-5) == 4 * count
    assert np.count_nonzero(abs(r - shoulder) < 1e-5) == 4 * count
    assert abs((tip - shoulder) * count / pitch - 0.07) < 1e-4
    # Determine phase from the paired tip corners, independently of the
    # generator. Fold every working vertex into a single tooth pitch.
    x, y = corners[:, :2].T
    u = np.exp(1j * count * np.arctan2(y, x))
    phase = u[r > tip - 1e-5].mean()
    measured = abs(np.angle(u / phase)) / count
    active = (r >= base - 1e-6) & (r < tip - 1e-5)
    beta = np.arccos(np.minimum(1, base / r[active]))
    expected = (tau / 4 - 0.024) / count + tan(angle) - angle - (np.tan(beta) - beta)
    # Tangential tolerance in model mm, above float32 quantization.
    assert np.max(abs(measured[active] - expected) * r[active]) < 2e-6
    return sqrt(shoulder**2 - base**2)


def check(scene):
    bodies = [
        teeth(scene, name, n)
        for name, n in (
            ("fourth", 60),
            ("intermediate", 16),
            ("intermediate", 78),
            ("escape", 13),
        )
    ]
    sizes = np.array([radii(m, np.zeros(2)).max() for m in bodies])
    (long,) = solids(scene, "escape", contact="long")
    long_tip = radii(long, axis(scene, "escape")).max()
    ratio = sizes[[1, 3]] / [sizes[2], long_tip]
    pin, wheel = [fit(pts, len(pts), np.arange(len(pts)))[4] for pts in (tips, star)]
    print("tips mm", sizes, "ratios", ratio, "DTK 27 escape ratio", pin / wheel)
    assert 0.258 < ratio[0] < 0.264 and abs(ratio[1] - pin / wheel) < 0.002
    for i, a, b, n, m, degrees in (
        (0, "fourth", "intermediate", 60, 16, 14),
        (2, "intermediate", "escape", 78, 13, 17),
    ):
        span = np.linalg.norm(axis(scene, a) - axis(scene, b))
        angle = radians(degrees)
        unit = span / (n + m)
        reaches = [profile(bodies[i + j], k, k * unit, angle) for j, k in enumerate((n, m))]
        # Involute path on the common tangent, ending *before* the relief.
        # Neither end may extend past the mate's base circle tangency.
        tangent = span * sin(angle)
        assert max(reaches) < tangent
        coverage = (sum(reaches) - tangent) / (tau * unit * cos(angle))
        assert coverage > 1.05, (a, b, coverage)
        print(a, b, "ideal working path / base pitch", round(coverage, 6))


if __name__ == "__main__":
    check(
        trimesh.load_scene(sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False)
    )
