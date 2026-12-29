"""Check the 018 fork under a rigid camera with the exported Z stack.

Run from the repo root, optionally supplying a directory with the offline
DTK img-041.jpg (installed) and img-044.jpg (loose) to repeat edge picks.
All fits exclude guard, horns, banking tail and both stops. Pixel units
are local to each image. See FORK-AUDIT.md for the competing hypotheses.
"""

import argparse
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape
from bank_registration import affine, pts
from banking import PINS
from chrono_bridge import solids
from fork_profile import WEB, profile, project
from fork_projection import OFFLINE, STONES, fork_meshes, geometry, measure, regions
from fork_service import PICKS, controls
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

# DTK 25 at 800 × 640. Fork, escape, two screw seats, balance and
# the two stops, in bank_registration order. Use the bright end of
# each arbor, not the bearing underneath. The last two are holdouts.
INSTALLED = np.array(
    [[438, 515], [406, 475], [432, 412], [492, 558], [469, 461], [433, 552], [460, 544]]
)
ENDS = {"guard": [460, 466], "forkTail": [450.5, 552]}
LOOSE = {"guard": [761, 339], "forkTail": [567.5, 429]}
DOT = [625, 356]  # DTK 27, manual pick of the small dark spot on the staff
ANGLES = (-0.13, 0.0, 0.13)


@dataclass
class Camera:
    matrix: np.ndarray
    shift: np.ndarray
    rms: float

    def __call__(self, xyz):
        return xyz @ self.matrix + self.shift

    @property
    def tilt(self):
        scale = np.linalg.norm(self.matrix[:, 0])
        return np.degrees(np.arcsin(np.linalg.norm(self.matrix[2]) / scale))


def cameras(xyz, pixels):
    """Weak perspective. Solve one scale, rotation and translation.

    Start at both possible tilts of the planar affine fit. Optimize
    rotation with every control at its own height. Translation follows
    from the centroids. Two starts may converge to the same camera.
    """
    a = affine(xyz[:, :2], pixels)[:2]
    _, scale, v = np.linalg.svd(a)
    dz = np.sqrt(scale[0] ** 2 - scale[1] ** 2) * v[1]
    x, y = xyz - xyz.mean(0), pixels - pixels.mean(0)

    def linear(p):
        return Rotation.from_rotvec(p[:3]).as_matrix()[:, :2] * p[3]

    def residual(p):
        return (x @ linear(p) - y).ravel()

    fits = []
    for sign in (-1, 1):
        xy = np.vstack((a, sign * dz)) / scale[0]
        r = Rotation.from_matrix(np.c_[xy, np.cross(*xy.T)]).as_rotvec()
        fit = least_squares(residual, np.r_[r, scale[0]])
        m = linear(fit.x)
        assert fit.success and fit.x[3] > 0 and np.linalg.det(m[:2]) < 0
        rms = np.linalg.norm(fit.fun) / np.sqrt(len(x))
        fits.append(Camera(m, pixels.mean(0) - xyz.mean(0) @ m, rms))
    return sorted(fits, key=lambda c: c.rms)


def rz(angle):
    return Rotation.from_euler("z", angle).as_matrix().T


def landmarks(scene, axes):
    # Use solid boundaries for seats batched into the same GLB mesh.
    plate = list(solids(scene, "plate"))

    def at(parts, axis):
        centered = [
            p for p in parts if np.linalg.norm(p.bounds.mean(0)[:2] - axis) < 1e-4
        ]
        return max(p.bounds[1, 2] for p in centered)

    bare = np.c_[axes, [at(plate, p) for p in axes]]
    mounted = bare.copy()
    for i, name in enumerate(("fork", "escape")):
        mounted[i, 2] = at(solids(scene, name), axes[i])
    pins = []
    for name in PINS:
        parts = list(solids(scene, "plate", contact=name))
        centers = np.array([part.bounds.mean(0)[:2] for part in parts])
        assert len(centers) and np.ptp(centers, axis=0).max() < 1e-5
        pins.append(np.r_[centers.mean(0), max(part.bounds[1, 2] for part in parts)])
    return mounted, bare, np.array(pins)


def loose_controls(scene, staff):
    _, pieces = geometry(scene)
    observed = regions(OFFLINE)[0]
    # The collar sits on the web. Fit the historical eye pick at the
    # underside of this collar, then try the dark dot as upper pivot.
    (eye,) = [
        p
        for p in solids(scene, "fork", "chrome")
        if np.linalg.norm(p.bounds.mean(0)[:2] - staff[:2]) < 1e-4
    ]
    xyz = [[0, 0, eye.bounds[0, 2]]]
    for name in STONES:
        (v,) = [np.c_[xy, z] for tag, xy, z, _ in pieces if tag == name]
        cap = v[v[:, 2] == v[:, 2].max()]
        xyz.append(cap[np.argmax(cap[:, 0])])
    yield "eye", np.array(xyz), observed.copy()
    xyz[0] = [0, 0, staff[2]]
    observed[0] = DOT
    yield "dot", np.array(xyz), observed


def loose_check(scene, staff):
    _, pieces = geometry(scene)
    parts = {tag: np.c_[xy, z] for tag, xy, z, _ in pieces if tag}
    for name, xyz, observed in loose_controls(scene, staff):
        for cam in cameras(xyz, observed):
            errors = []
            for tag, col in (("guard", 0), ("forkTail", 1)):
                uv = cam(parts[tag])
                # Compare outermost x for the guard and y for the tail.
                # Use the middle of the terminal strip transversely.
                edge = uv[uv[:, col] >= uv[:, col].max() - 0.5]
                end = (edge.min(0) + edge.max(0)) / 2
                end[col] = uv[:, col].max()
                errors.append(np.linalg.norm(end - LOOSE[tag]))
            dot = np.linalg.norm(cam([0, 0, staff[2]]) - DOT)
            print(
                "DTK 27",
                name,
                "tilt°, RMS, dot, guard, tail px",
                np.round([cam.tilt, cam.rms, dot, *errors], 2),
            )


def endpoint(cam, origin, v, angle):
    # As in fork_service, take the most advanced point. Use a direction
    # through the working level to avoid steering it with staff height.
    p = v @ rz(angle) @ cam.matrix
    direction = v[:, :2].mean(0) @ rz(angle)[:2, :2] @ cam.matrix[:2]
    return p[np.argmax(p @ direction)] + cam(origin)


def installed_check(scene, mounted, pins):
    origin = scene.graph["fork"][0][:3, 3]
    parts = {tag: v for tag, v, _ in fork_meshes(scene) if tag}
    direction = mounted[-1, :2] - origin[:2]
    axis = np.r_[direction / np.linalg.norm(direction), 0.0]
    extensions = {}
    for i in (25, 344, 346):
        marks = INSTALLED if i == 25 else np.array(pts[i])
        targets = (
            ENDS
            if i == 25
            else {key: PICKS[i][key] for key in ("guard", "hornRight", "hornLeft")}
        )
        # A small four-control residual can hide a wrong inclination.
        # Hold out the lower balance jewel and report its miss.
        trial = cameras(mounted[:4], marks[:4])[0]
        balance = np.linalg.norm(trial(mounted[4]) - marks[4])
        cam = cameras(mounted, marks[:5])[0]
        pin_errors = np.linalg.norm(cam(pins) - marks[-2:], axis=1)
        print(
            i, "4 controls, RMS and balance error px", np.round([trial.rms, balance], 2)
        )
        print(
            i,
            "5 controls, tilt°, RMS, stop errors px",
            np.round([cam.tilt, cam.rms, *pin_errors], 2),
        )

        def misses(camera, a, targets=targets):
            return np.array(
                [
                    np.linalg.norm(endpoint(camera, origin, parts[tag], a) - target)
                    for tag, target in targets.items()
                ]
            )

        # Compare a single pose for all ends, with no re-registration.
        errors = np.array([misses(cam, a) for a in ANGLES])
        print("  ", ANGLES, *targets, "px", np.round(errors, 2))
        angle = ANGLES[np.argmin(np.linalg.norm(errors, axis=1))]
        assert angle == (0.13 if i == 25 else -0.13)

        def extension(camera, targets=targets, angle=angle):
            # Least-squares increment along the projected bar only.
            # A transverse residual cannot be fixed by extending it.
            delta = targets["guard"] - endpoint(camera, origin, parts["guard"], angle)
            d = axis @ rz(angle) @ camera.matrix
            return delta @ d / (d @ d)

        extensions[i] = extension(cam)
        # Move each of the five control coordinates ±1 px, one at a
        # time. The picks at the tips and the trial pose stay fixed.
        trials = [
            cameras(mounted, marks[:5] + change * sign)[0]
            for change in np.eye(10).reshape(-1, 5, 2)
            for sign in (-1, 1)
        ]
        ds = [extension(c) for c in trials]
        print(
            "  guard trial mm, nominal and range",
            np.round([extensions[i], min(ds), max(ds)], 4),
        )
        if i == 25:
            # Regress both installed ends, not just their relative span.
            # Translate each feature separately back toward the staff.
            limits = [6, 4]
            worst = np.max([misses(c, angle) for c in [cam, *trials]], axis=0)
            assert np.all(worst < limits), worst
            for (tag, target), limit in zip(targets.items(), limits, strict=True):
                v = parts[tag]
                d = v[:, :2].mean(0)
                moved = v - np.r_[0.30 * d / np.linalg.norm(d), 0]
                bad = endpoint(cam, origin, moved, angle)
                assert np.linalg.norm(bad - target) > limit, tag
    return axis, extensions


def extend(vertices, axis, delta):
    # Keep the post and near end of the bar fixed. Move the semicircular
    # cap with its bevel, stretching the two straight sides.
    along = vertices @ axis
    trial = vertices.copy()
    trial[along > (along.min() + along.max()) / 2] += delta * axis
    return trial


def guard_sweep(scene, axis, extensions):
    # Independent of the installed cameras. The web projection gives
    # the change in guard lead for each mm of bar extension.
    lead = profile(project(scene))[2]
    e = scene.graph["escape"][0][:2, 3] - scene.graph["fork"][0][:2, 3]
    e /= np.linalg.norm(e)
    scale = np.linalg.norm(axis[:2] @ np.array([e, [-e[1], e[0]]]).T @ WEB)
    samples = json.loads(subprocess.check_output(["node", POSES]))["clearance"]
    assert len(samples) == 721
    (guard,) = solids(scene, "fork", contact="guard")
    (safety,) = solids(scene, "roller", contact="safety")
    fork = scene.graph["fork"][0][:3, 3]
    roller = scene.graph["roller"][0][:3, 3]
    stop = fcl.CollisionObject(shape(safety.vertices - roller, safety.faces))
    stop.setTranslation(roller)
    # Test the current shape, two nearby trials bracketing interference
    # and the three estimated changes. These are temporary meshes only.
    for name, delta in [
        ("current", 0),
        ("short", 0.09),
        ("long", 0.10),
        *extensions.items(),
    ]:
        v = extend(guard.vertices - fork, axis, delta)
        obj = fcl.CollisionObject(shape(v, guard.faces))
        obj.setTranslation(fork)
        gaps = []
        for sample in samples:
            obj.setRotation(rz(sample["fork"]).T)
            stop.setRotation(rz(sample["roller"]).T)
            gaps.append(fcl.distance(obj, stop))
        hits = np.count_nonzero(np.array(gaps) <= 0)
        print(
            name,
            "extension mm",
            round(delta, 4),
            "DTK 27 lead px",
            round(lead + delta * scale, 2),
            "min mm",
            round(min(gaps), 6),
            "hits",
            hits,
        )
        if name == "current":
            assert min(gaps) > 0.07
        elif name == "short":
            assert 0 < min(gaps) < 0.01
        else:
            assert hits, name


def bare_check(bare, pins):
    # Repeat the proposed joint arm-and-stops turn on the bare plate.
    pivot = bare[0]
    trial = (pins - pivot) @ rz(-0.14) + pivot
    errors = []
    for i in (28, 31, 34, 36, 46):
        for n in (4, 5):
            cam = cameras(bare[:n], np.array(pts[i][:n]))[0]
            errors.append(
                np.linalg.norm(cam(np.array([pins, trial])) - pts[i][-2:], axis=2)
            )
    measured, turned = np.mean(errors, axis=0)
    print(
        "Bare DTK, mean stop errors px, original and turned",
        np.round([measured, turned], 2),
    )
    assert np.all(measured < 3) and np.all(turned > 5)


def photos(base):
    grey = np.asarray(Image.open(base / "img-041.jpg").convert("L"))
    assert grey.shape == (640, 800)
    for light, dark in ((115, 100), (130, 110), (145, 130)):
        y, x = np.nonzero(grey[462:471, 457:462] > light)
        guard = [457 + x[y == y.min()].mean(), 462 + y.min()]
        y, x = np.nonzero(grey[548:559, 447:453] < dark)
        tail = [447 + x[y == y.max()].mean(), 548 + y.max()]
        print("DTK 25", light, dark, "guard, tail", np.round([guard, tail], 2))
        if light == 130:
            np.testing.assert_allclose([guard, tail], list(ENDS.values()))
    grey = np.asarray(Image.open(base / "img-044.jpg").convert("L"))
    assert grey.shape == OFFLINE
    for threshold in (175, 195, 215):
        y, x = np.nonzero(measure(grey <= threshold))
        guard = [x.max(), y[x == x.max()].mean()]
        tail = [x[y == y.max()].mean(), y.max()]
        print("DTK 27", threshold, "guard, tail", np.round([guard, tail], 2))
        if threshold == 195:
            np.testing.assert_allclose([guard, tail], list(LOOSE.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos", type=Path, nargs="?")
    parser.add_argument("--model", default=MODEL, type=Path)
    args = parser.parse_args()
    if args.photos:
        photos(args.photos)
    scene = trimesh.load_scene(args.model, process=False)
    mounted, bare, pins = landmarks(scene, controls(args.model))
    loose_check(scene, mounted[0])
    axis, trials = installed_check(scene, mounted, pins)
    bare_check(bare, pins)
    guard_sweep(scene, axis, trials)
