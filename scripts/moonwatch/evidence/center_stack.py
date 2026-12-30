"""Check receiving bores, overtravel and operating angles in the centre stack.

Run from the repository root with the dependencies of assembly.py and rtree. Call
center_profile.py separately to compare the dimensions against the photos.
"""

import json
import subprocess
import sys
from pathlib import Path

import fcl
import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from dial_journals import through_radius
from gears import rotation
from power_path import overlap, radii, teeth


def check(scene):
    xy = axis(scene, "motion")

    # Chord bounds hold for all relative angles and insertion heights.
    # Check both the hour pipe and the complete hand, including the blade.
    def group(name):
        return trimesh.util.concatenate(list(solids(scene, name)))

    bands = [m for m in solids(scene, "cannon") if 1.2 < m.extents[0] < 1.4]
    front, rear = sorted(bands, key=lambda m: m.bounds[0, 2])
    cannon = body(group("cannon"))
    for name, band, minimum in (("hourWheel", rear, 0.008), ("hour", front, 0.019)):
        receiver = group(name)
        reach = radii(band, np.zeros(2)).max()
        play = through_radius(receiver, np.zeros(2)) - reach
        gap = distance(cannon, body(receiver))
        assert minimum < play <= gap + 1e-6, (name, play, gap)
        print("058 inside", name, "guaranteed radial gap and rest gap", play, gap)
        # The wider band now ends below the hour hub. At rest the
        # closest surfaces meet diagonally. Test the radial limit on
        # the lip and repeat on the wider band with the hub centred
        # over it. Keep the two-sided 0.002 overtravel in each case.
        tests = [(receiver, play)]
        if name == "hour":
            (lip,) = [
                m for m in solids(scene, "cannon") if abs(m.extents[0] - 1.07) < 2e-6
            ]
            hole = through_radius(receiver, np.zeros(2))
            offset = front.bounds[:, 2].mean() - receiver.bounds[:, 2].mean()
            tests = [
                (receiver, hole - radii(lip, np.zeros(2)).max()),
                (receiver.copy().apply_translation([0, 0, offset]), play),
            ]
            assert 0.090 < gap < 0.091
        for part, limit in tests:
            for sign in (-1, 1):
                for delta in (-0.002, 0.002):
                    shifted = part.copy().apply_translation(
                        [sign * (limit + delta), 0, 0]
                    )
                    assert (distance(cannon, body(shifted)) <= 0) == (delta > 0), name

    # Pipe and cap. The small 0.0005 hand clearance is radial. Measure
    # the axial ceiling independently on a ray through the end annulus.
    cap = group("minute")
    lip = min(m.bounds[0, 2] for m in solids(scene, "cannon"))
    hit, _, _ = cap.ray.intersects_location([[0.45, 0, -4]], [[0, 0, -1]])
    margin = lip - hit[:, 2].max()
    assert abs(margin - 0.007) < 2e-6
    print(
        "058 to 091, radial seat and axial ceiling", distance(cannon, body(cap)), margin
    )

    # Measure the true support length at 059, not the bore of the bright
    # annulus alone. Include both gear blanks and the post root in 007.
    journal = group("motion")
    (pin,) = [
        m
        for m in solids(scene, "dialPlate", "polish")
        if abs(radii(m, xy).max() - 0.312) < 2e-6
    ]
    wall = through_radius(journal, xy)
    gap = wall - radii(pin, xy).max()
    assert overlap(pin, journal) > 0.369 and 0.011 < gap < 0.012
    skin = trimesh.util.concatenate(list(solids(scene, "dialPlate", "silver")))
    assert distance(body(pin), body(skin)) <= 0
    print(
        "059 journal overlap and all-angle radial allowance", overlap(pin, journal), gap
    )
    for sign in (-1, 1):
        displaced = pin.copy().apply_translation([0, sign * 0.02, 0])
        assert distance(body(journal), body(displaced)) <= 0

    # Probe axial overtravel independently. A face collision between
    # gears is an interference limit, not evidence of an intended stop.
    moving = body(journal.copy().apply_translation(np.r_[-xy, 0]))
    wheel = body(group("hourWheel"))
    plate = body(group("dialPlate"))
    for phase in np.arange(16) * (2 * np.pi / (12 * 16)):
        moving.setRotation(rotation(phase, False))
        wheel.setRotation(rotation(-phase / 4, False))
        for fixed, end in ((plate, 0.050), (wheel, -0.060)):
            for delta in (-0.001, 0.001):
                moving.setTranslation(np.r_[xy, end + np.sign(end) * delta])
                assert (distance(moving, fixed) <= 0) == (delta > 0)
    print("059 axial limits against 007 and 060 at 16 phases, +0.050 and -0.060")

    # Use actual unwrapped viewer poses including reversals, hacking,
    # release and resets. Test each seat in motion and force the trailing
    # and leading flanks separately at every 16th sample.
    states = np.array(
        json.loads(
            subprocess.check_output(
                ["node", Path(__file__).with_name("center_motion.mjs")]
            )
        )
    )
    for i, (left, right, a, b, width) in enumerate(
        (
            ("cannon", "motion", 12, 36, 0.107),
            ("motion", "hourWheel", 12, 48, 0.160),
        )
    ):
        drive, mate = teeth(scene, left, a), teeth(scene, right, b)
        assert abs(overlap(drive, mate) - width) < 2e-6
        drive, mate = body(drive), body(mate)
        mate.setTranslation(np.r_[axis(scene, right) - axis(scene, left), 0])
        gaps = []
        for j, (x, y) in enumerate(states[:, i : i + 2]):
            drive.setRotation(rotation(x, False))
            mate.setRotation(rotation(y, False))
            gaps.append(distance(drive, mate))
            if j % 16 == 0:
                for sign in (-1, 1):
                    mate.setRotation(rotation(y + sign * 0.06 * 2 * np.pi / b, False))
                    assert fcl.collide(
                        drive, mate, fcl.CollisionRequest(), fcl.CollisionResult()
                    ), (left, j, sign)
        print(
            left,
            right,
            len(gaps),
            "poses, overlap, min/max gap",
            width,
            min(gaps),
            max(gaps),
        )
        assert 0 < min(gaps) <= max(gaps) < 0.012


if __name__ == "__main__":
    check(
        trimesh.load_scene(sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False)
    )
