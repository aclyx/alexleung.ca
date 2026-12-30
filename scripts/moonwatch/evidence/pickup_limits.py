"""Can radial travel or one fixed angular correction rescue the seated drive?

Run from the repo root with the pickup_drive.py dependencies. Work directly
on exported triangles. No restriction or force from this trial enters pose().
"""

import argparse
import json
import subprocess
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from scipy.optimize import brentq

from chrono_bridge import MODEL, axis, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_drive import operating_angles


def check(scene):
    (bar,) = solids(scene, "finger", "chrome")
    (shaft,) = solids(scene, "runner", "steel", "runnerStaff")
    (collar,) = solids(scene, "finger", "silver")
    (wheel,) = solids(scene, "transfer", "brass")
    web = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    center = np.r_[axis(scene, "transfer"), 0]
    tooth = body(wheel.apply_translation(-center))
    tooth.setTranslation(center)
    nose, staff, rim, sleeve = map(body, (bar, shaft, web, collar))
    radial = bar.vertices[:, :2].mean(0)
    radial /= np.linalg.norm(radial)

    # Independent of the vertex-plane root calculation in pickup_drive.
    # Turn the two actual pierced meshes about the stationary staff.
    def seat(part, direction):
        def gap(a):
            part.setRotation(rotation(direction * a, False))
            return distance(staff, part)

        assert gap(0) > 0 and gap(np.deg2rad(3)) <= 0
        return brentq(lambda a: gap(a) - 1e-8, 0, np.deg2rad(3))

    lead = seat(rim, 1)
    lag = seat(sleeve, -1)
    print("Web and collar take-up (degrees)", np.rad2deg([lead, lag]))
    assert 2.418 < np.rad2deg(lead) < 2.422
    assert 0.0950 < np.rad2deg(lag) < 0.0953

    # Ignore the drive flats and treat the slot as a circular opening
    # containing all its vertices. Project the staff onto the slot axis.
    # Each staff extremity must remain inside this circle. This
    # overestimates the travel and avoids sensitivity to Float32
    # slopes on nearly parallel flats.
    xy = collar.vertices[:, :2]
    radii = np.linalg.norm(xy, axis=1)
    extent = radii[radii < 0.35].max()
    points = shaft.vertices[:, :2] @ rotation(lag, False)[:2, :2].T
    projection = points @ radial
    limits = [extent - projection.max(), extent + projection.min()]
    for sign, bound in zip((-1, 1), limits, strict=True):
        slide = np.r_[sign * (bound + 0.0001) * radial, 0]
        sleeve.setTranslation(rotation(-lag, False) @ slide)
        assert distance(staff, sleeve) <= 0
    print("Inward and outward travel bounds (model mm)", *limits)

    def gap(a):
        nose.setRotation(rotation(a, False))
        return distance(nose, tooth)

    # Before pickup the transfer stays fixed. Bound the motion of any
    # point on the bar from the midpoint to either end of each interval.
    # Subdivide only intervals the midpoint distance cannot certify.
    radius = np.linalg.norm(bar.vertices[:, :2], axis=1).max()
    pending = [(0, np.deg2rad(352))]
    margins = []
    while pending:
        a, b = pending.pop()
        mid = (a + b) / 2
        margin = gap(mid) - 2 * radius * np.sin((b - a) / 4)
        if margin > 0:
            margins.append(margin)
        else:
            assert b - a > 1e-8, ("early interference", np.rad2deg(mid))
            pending.extend([(a, mid), (mid, b)])
    assert gap(np.deg2rad(353)) <= 0, "held transfer missed the first push"
    print("0–352° clear intervals and minimum bound", len(margins), min(margins))

    _, loaded = operating_angles()
    misses, intervals = [], []
    for web_angle, finger, transfer in loaded.reshape(-1, 3):
        tooth.setRotation(rotation(transfer, False))
        passive = web_angle - lead - lag
        # Translation by d can reduce separation by at most |d|. This
        # bound doesn't assume which tip or tooth vertex is closest.
        misses.append(gap(passive) - max(limits))
        assert gap(finger - 0.002) > 0.0006 > gap(finger) > 0
        assert gap(finger + 0.002) <= 0
        # Bracket the near-contact window on this incoming flank. The
        # 0.0006 guard is the existing loaded-pose acceptance criterion.
        lo = brentq(lambda a: gap(a) - 0.0006, finger - 0.002, finger)
        hi = brentq(lambda a: gap(a) - 1e-7, finger, finger + 0.002)
        intervals.append([lo - passive, hi - passive])

    assert len(misses) == 63 and min(misses) > 0
    print("63 seated gaps after slide allowance, lower bound", min(misses))
    lower, upper = np.rad2deg(intervals).T
    print(
        "Largest lower and smallest upper angular limits (degrees)",
        lower.max(), upper.min(),
    )
    assert lower.max() > upper.min(), "common local registration now possible"


def check_returns(scene):
    # Bracket the finite-corner contact on both sides of each high point.
    # Samples include the free approach and the join to the coarser facets.
    program = """
    import {initialClock, advance, push, pose, resetTime}
      from "./src/features/moonwatch/mechanism.ts";
    const strokes=[];
    for (const beat of [145, 146, 5756, 5757]) {
      const c=initialClock(36), stop=beat*1000/6, seconds=beat<360;
      push(c,"toggle",0);
      push(c,"toggle",stop);
      push(c,"reset",stop+350);
      const path=[];
      for (let i=0;i<=256;i++){
        const phase=seconds ? .2599+.0012*i/256 : .3045+.0012*i/256;
        advance(c,stop+350+1000*resetTime(phase));
        const {hammerFeet,heart,minuteHeart}=pose(c).rotation;
        path.push({rotation:{hammerFeet,heart,minuteHeart},translation:{}});
      }
      strokes.push(path);
    }
    console.log(JSON.stringify(strokes));
    """
    paths = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", program])
    )
    hammer = Surface(scene, "hammerFeet", "brushed")
    for i, path in enumerate(paths):
        name = "heart" if i < 2 else "minuteHeart"
        cam = Surface(scene, name, "brushed")
        theta = np.array([p["rotation"][name] for p in path])
        sign = -1 if i % 2 == 0 else 1
        assert np.all(sign * np.diff(theta) >= -1e-7)
        gaps = []
        for p in path:
            if p["rotation"][name] == theta[0]:
                continue
            cam.place(p)
            hammer.place(p)
            gaps.append(distance(hammer.mesh, cam.mesh))
            # Float32 contact can round either way. Retreat by a small
            # angle to exclude penetration, then press and require a hit.
            hammer.place(p, 1e-6)
            assert distance(hammer.mesh, cam.mesh) > 0
            hammer.place(p, -1e-6)
            assert distance(hammer.mesh, cam.mesh) <= 0
        print(name, "return direction", sign, len(gaps), "moving gaps, max", max(gaps))
        assert len(gaps) > 200 and max(gaps) < 0.000003


def audit_photo(scene, path):
    from PIL import Image
    from pickup_shoulder import compare

    # The audit embeds a different JPEG from the 800 px service print.
    # Keep the original hash check in pickup_shoulder untouched. Sample
    # the same field at that script's coordinate scale for sensitivity.
    expected = "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940"
    assert sha256(path.read_bytes()).hexdigest() == expected
    with Image.open(path) as photo:
        assert photo.size == (1080, 607)
        gray = photo.convert("L").resize((800, 450), Image.Resampling.LANCZOS)
    compare(scene, np.asarray(gray, float))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--photo", type=Path, help="DTK 19 JPEG embedded on page 13")
    args = parser.parse_args()
    scene = trimesh.load_scene(args.model, process=False)
    check(scene)
    check_returns(scene)
    if args.photo:
        audit_photo(scene, args.photo)
