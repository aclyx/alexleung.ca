"""DTK 22 balance proportions, conditional on the fitted gold rim.

Use the uncompressed GLB at rest. The geometry tests in mechanism.test.ts
and all_pairs.py exercise the breathing ribbon at operating angles.
"""

import sys
from pathlib import Path

import numpy as np
import trimesh

from chrono_bridge import MODEL, axis, body, distance, solids

# Native 800-pixel JPEG. Fit the outside ellipse on 720 radial lines at
# red-minus-blue thresholds 40, 60 and 80. Vary the depth assumption from
# zero to half the modeled rim height. The crest and heads are held out.
RIMS = [
    (306.714, 237.690, 203.894, 189.302, -2.785),
    (306.619, 237.509, 203.179, 188.060, -2.110),
    (306.551, 237.290, 202.431, 186.817, -1.629),
]
HEADS = [[259, 96], [458, 182], [363, 372], [154, 278]]
CREST = [
    [244, 187],
    [259, 173],
    [275, 165],
    [295, 159],
    [310, 159],
    [325, 160],
    [340, 164],
    [362, 179],
    [379, 198],
    [386, 221],
    [387, 239],
]


def estimates(radius):
    for x, y, major, minor, angle in RIMS:
        a = np.deg2rad(angle)
        basis = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        scale = major / radius
        for thickness in (0, 0.215):
            tilt = minor / major
            tilt -= thickness * np.sqrt(1 - tilt**2) / radius
            depth = basis[1] * scale * np.sqrt(1 - tilt**2)
            inverse = np.linalg.inv(np.diag([scale, scale * tilt]) @ basis)

            def radii(points, dz):
                uv = np.asarray(points) - [x, y] - dz * depth
                return np.linalg.norm(uv @ inverse, axis=1)

            yield [
                np.median(radii(HEADS, 0)),
                np.median(radii(CREST, 0.288)),
                radii([[218, 258]], 0.30)[0],
            ]


def check(scene):
    origin = axis(scene, "balance")

    def radius(mesh):
        return np.linalg.norm(mesh.vertices[:, :2] - origin, axis=1)

    def center(mesh):
        return mesh.bounds.mean(0)[:2]

    def radial(mesh):
        return np.linalg.norm(center(mesh) - origin)

    rim = max(radius(m).max() for m in solids(scene, "balance", "gold"))
    head = [m for m in solids(scene, "balance", "polish") if radial(m) > 4]
    assert len(head) == 8
    # Two polished ends on the same shaft, four shafts a quarter-turn apart.
    head.sort(key=radial)
    directions = np.asarray([center(m) - origin for m in head[:4]])
    phases = np.sort(np.arctan2(directions[:, 1], directions[:, 0]))
    assert np.max(abs(np.diff(phases) - np.pi / 2)) < 1e-5
    for m, a in zip(head[:4], directions, strict=True):
        assert abs(radial(m) - 4.36) < 0.001
        tip = origin + a * 4.58 / np.linalg.norm(a)
        assert min(np.linalg.norm(center(n) - tip) for n in head[4:]) < 0.001
    (ribbon,) = solids(scene, "spring", "steel")
    (stud,) = solids(scene, "spring", "gold")
    model = [radial(head[0]), radius(ribbon).max(), radial(stud)]
    targets = np.array(list(estimates(rim)))
    print("DTK 22 head, spiral crest, stud radius in model mm")
    print("conditional medians", targets.min(0).round(4), targets.max(0).round(4))
    print("export", np.round(model, 4))
    assert np.all(np.max(abs(targets - model), axis=0) < [0.11, 0.06, 0.05])
    # Resolve an actual socket over the stud. A cylinder hovering above
    # it would pass a nearest-distance test on its own.
    socket, cap = sorted(
        (
            m
            for m in solids(scene, "balanceCock", "brushed")
            if np.linalg.norm(center(m) - center(stud)) < 2e-5
        ),
        key=lambda m: m.bounds[0, 2],
    )
    penetration = stud.bounds[1, 2] - socket.bounds[0, 2]
    assert 0.0369 < penetration < 0.0371
    assert socket.bounds[0, 2] - ribbon.bounds[1, 2] > 0.0129
    post = body(stud)
    gap = distance(body(socket), post)
    # The stud ends in a 45-degree chamfer. The projected radial
    # and axial offsets are each 0.008. Bound distance to that bevel
    # with 0.0002 for the 72-sided socket wall and GLB roundoff.
    assert abs(gap - np.hypot(0.008, 0.008)) < 0.0002
    assert abs(distance(body(cap), post) - 0.008) < 2e-6
    print(f"Stud overlap {penetration:.6f}, chamfer gap {gap:.6f}")
    # Positive control. Make sure all four sides of the receiver exist.
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        post.setTranslation(np.array([dx, dy, 0]) * 0.020)
        assert distance(body(socket), post) <= 0


if __name__ == "__main__":
    check(
        trimesh.load_scene(
            Path(sys.argv[1]) if len(sys.argv) > 1 else MODEL, process=False
        )
    )
