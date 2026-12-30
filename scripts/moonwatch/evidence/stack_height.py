"""Compare loose 058, 060 and 026 with the exported hand seats.

Run at the repo root. The optional DTK inputs are the native JPEGs
in the geometry audit. See CENTER-REVIEW.md for camera assumptions.
"""

import argparse
from pathlib import Path

import numpy as np
import trimesh
from center_profile import cannon_photo, read, silhouette
from chrono_bridge import MODEL, body, distance, solids
from power_path import teeth
from scipy.ndimage import binary_erosion, binary_fill_holes, label
from scipy.optimize import least_squares


def group(scene, name):
    return trimesh.util.concatenate(list(solids(scene, name)))


def radius(mesh):
    return np.linalg.norm(mesh.vertices[:, :2], axis=1).max()


def cannon_length(grey, cutoff, diameter):
    widths, camera = cannon_photo(grey, cutoff)
    a, b, center, tips, sine = camera
    marks, _ = label(grey < cutoff)
    y, x = np.where(marks == marks[400, 120])
    u = x * np.cos(a) + (y - b) * np.sin(a)
    # Distances from the end-face centre to the most distant pixel,
    # and from the lip centre to its edge, calibrated by the tooth span.
    span = (center - u.min()) * diameter / tips
    lip = widths[0] * diameter / 2

    def length(s, distance=np.inf):
        # Pinhole centred on the mouth. The lip is farther from the
        # lens but its extreme edge is nearer than its axis.
        c = np.sqrt(1 - s**2)
        return (span * (1 - lip * c / distance) - lip * s) / (c - span * s / distance)

    trials = [
        length(np.sin(np.radians(t)), d) for t in (8, 11.55, 16) for d in (np.inf, 100)
    ]
    print(
        "058 axial span, tilt and perspective trials", length(sine), np.round(trials, 4)
    )
    return length(sine), camera


def hour_pipe(grey, cut, r, depth):
    # Support of a finite cylinder. Fit only the outside of the teeth.
    # Leave the upper and lower edges of the opening out of the fit.
    lab, _ = label(grey < cut)
    filled = binary_fill_holes(lab == lab[151, 696])
    y, x = np.where(filled & ~binary_erosion(filled))
    phi = np.arange(0, 2 * np.pi, 0.025)
    normals = np.column_stack([np.cos(phi), np.sin(phi)])
    edge = (normals @ np.vstack([x, y])).max(axis=1)

    def residual(p):
        cx, cy, a, b, angle = p
        scale = np.sqrt(a**2 - b**2) / r
        c, s = np.cos(phi - angle), np.sin(phi - angle)
        projected = np.hypot(a * c, b * s) + abs(s) * depth * scale / 2
        return normals @ [cx, cy] + projected - edge

    fit = least_squares(
        residual,
        [695, 292, 250, 230, 0],
        loss="soft_l1",
        bounds=([680, 280, 245, 215, -0.2], [710, 305, 260, 244, 0.2]),
    )
    cx, cy, a, b, angle = fit.x
    k = np.sqrt(a**2 - b**2) / r
    # Opening at x ~693 spans y ~149..261. Vary centre by +/-3 px
    # for the reflected lower edge, bright bore and partial occlusion.
    observed = np.array([202, 205, 208])
    delta = (693 - cx) * np.sin(angle) + (cy - observed) * np.cos(angle)
    print("060 cut, depth, scale, reach", cut, depth, round(k, 3), (delta / k).round(4))
    return delta / k


def runner_length(grey, cut, r, depth):
    # DTK 19. Use the visible shaft to set direction, the two strips
    # beyond the heart to solve tilt, and the rim width alone for scale.
    lab, _ = label(grey < cut)
    y, x = np.where(lab == lab[181, 510])
    u = np.array([428, 117]) / np.hypot(428, 117)
    along, across = np.array([u, [-u[1], u[0]]]) @ [x - 510, y - 181]
    a = (np.ptp(across) + 1) / 2
    mid = (across.min() + across.max()) / 2
    k = a / r
    rows = []
    for h in np.arange(-a + 4, a - 4, 3):
        if abs(h) < 0.56 * a:
            continue
        x = along[abs(across - mid - h) < 1.5]
        rows.append([h, x.min(), x.max()])
    v, left, right = np.array(rows).T

    def residual(p):
        b, cx = p
        face = b * np.sqrt(1 - (v / a) ** 2)
        width = face + k * depth * np.sqrt(1 - (b / a) ** 2) / 2
        return np.r_[left - cx + width, right - cx - width]

    b, cx = least_squares(residual, [0.25 * a, 0], loss="soft_l1").x
    scale = k * np.sqrt(1 - (b / a) ** 2)
    observed = (np.ptp(along) + 1) / scale
    print(
        "026 cut, depth, scale, full length, rim to tip",
        cut,
        depth,
        round(scale, 3),
        round(observed, 4),
        round((along.max() - cx) / scale, 4),
    )
    return observed, (along.max() - cx) / scale, scale


def check(scene, before=None, dtk5=None, dtk19=None):
    cannon, hour, runner = [group(scene, n) for n in ("cannon", "hourWheel", "runner")]
    diameter = 2 * radius(teeth(scene, "cannon", 12))
    wheel = teeth(scene, "hourWheel", 48)
    pipe = wheel.bounds[:, 2].mean() - hour.bounds[0, 2]
    actual = cannon.extents[2]
    print(
        "058 length, 060 from tooth midplane, 026 length",
        actual,
        pipe,
        runner.extents[2],
    )

    # Archive the photo measurements so testing a legacy export offline
    # still fails. Neither 060 nor 026 sets the common height.
    measured = 3.746
    if dtk5:
        grey = read(
            dtk5,
            {
                "700d3fb4bc95391e7bab9473e18ccd40eaf816a2a91e29fa7fd210324ce46bba",
                "d24f9de450eff9415b0da59d1af19471b0e9ebfd5e6faf2f729f6c54e2fdeddd",
            },
        )
        estimates, cameras = zip(
            *(cannon_length(grey, c, diameter) for c in (154, 184, 210))
        )
        measured = np.median(estimates)
        score = silhouette(scene, grey, cameras[1])
        assert np.min(score) > 0.93
        if before:
            assert np.all(score > silhouette(before, grey, cameras[1]))
        implied = [
            hour_pipe(grey, c, radius(wheel), t)
            for c in (176, 195, 210)
            for t in (0.08, 0.16, 0.24)
        ]
        print("060 sensitivity envelope", np.min(implied), np.max(implied))
        if before:
            old_wheel = teeth(before, "hourWheel", 48)
            old_pipe = (
                old_wheel.bounds[:, 2].mean() - group(before, "hourWheel").bounds[0, 2]
            )
            reach = np.array(implied)
            assert np.all(abs(reach - pipe) < abs(reach - old_pipe))
    if dtk19:
        grey = read(
            dtk19,
            {
                "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940",
            },
        )
        samples = [
            runner_length(grey, c, radius(runner), t)
            for c in (150, 175, 195, 210)
            for t in (0.102, 0.25, 0.35)
        ]
        # A deliberately adverse check. This would require a much larger
        # fine rim to explain the new shaft at fixed midplane and tilt.
        spans, tips, scales = np.array(samples).T
        rim = max(solids(scene, "runner"), key=radius)
        reach = rim.bounds[:, 2].mean() - runner.bounds[0, 2]
        errors = (reach - tips) * scales
        print("026 projected tip error px", errors.min(), errors.max())
        needed = radius(runner) * runner.extents[2] / spans
        print("026 unresolved. Required rim radius", needed.min(), needed.max())

    if before:
        # A pipe-only extension must not pass through the old roofs.
        for drive, receiver in (("cannon", "minute"), ("hourWheel", "hour")):
            gap = distance(body(group(scene, drive)), body(group(before, receiver)))
            assert gap <= 0, (drive, receiver, gap)
            print("Rejected long", drive, "at old", receiver, "level")
        # The old runner cannot reach the new socket. Test the actual
        # seated parts as well as this detached negative control.
        receiver = body(group(scene, "sweep"))
        assert distance(body(group(before, "runner")), receiver) > 1
        assert 0.0004 < distance(body(runner), receiver) < 0.0006
    assert abs(actual - measured) < 0.025, "058 outside loose profile"
    assert abs(pipe - 2.858) < 2e-6
    assert abs(runner.extents[2] - 9.823) < 2e-6


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--dtk5", type=Path)
    parser.add_argument("--dtk19", type=Path)
    args = parser.parse_args()
    check(
        trimesh.load_scene(args.model, process=False),
        trimesh.load_scene(args.before, process=False) if args.before else None,
        args.dtk5,
        args.dtk19,
    )
