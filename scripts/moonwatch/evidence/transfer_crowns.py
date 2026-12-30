"""Could the transfer use the minute counter's tangent crown construction?

This is a trial profile. The transfer, counter and finger are unmodified.
Run from the repo root with an optional audit page 13 DTK 19 JPEG.
"""

import itertools
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from pickup_drive import operating_angles
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.signal import find_peaks

ANGLE = 0.025  # Inside the existing flat tip and the trial crown.


def trace(channel, center, matrix, angle, cutoff):
    # First outward crossing of the yellow silhouette on each radial ray.
    direction = np.stack((np.cos(angle), np.sin(angle)), axis=-1) @ matrix.T
    steps = np.linspace(0.70, 1.16, 130)
    points = center + direction[..., None, :] * steps[:, None]
    values = map_coordinates(channel, np.moveaxis(points[..., ::-1], -1, 0), order=1)
    pos = np.argmax(values < cutoff, axis=-1)
    assert pos.min() > 0
    a = np.take_along_axis(values, (pos - 1)[..., None], axis=-1)[..., 0]
    b = np.take_along_axis(values, pos[..., None], axis=-1)[..., 0]
    r = steps[pos - 1] + (steps[1] - steps[0]) * (a - cutoff) / (a - b)
    return r, center + direction * r[..., None]


def measure(channel, cutoff, band):
    # Rough bounding box of the isolated wheel, independent of its staff.
    theta = np.arange(3600) * np.pi / 1800
    r, points = trace(channel, [768, 499], 90 * np.eye(2), theta, cutoff)
    peaks, _ = find_peaks(np.tile(r, 3), distance=120, prominence=0.06)
    peaks = peaks[(peaks >= r.size) & (peaks < 2 * r.size)] - r.size
    assert len(peaks) == 20
    angles = np.arange(20) * np.pi / 10
    basis = np.column_stack((np.cos(angles), np.sin(angles), np.ones(20)))
    sags = []
    for offset in (0, 1):
        # Fit an affine projection on alternate teeth, withhold the rest.
        fit = np.arange(offset, 20, 2)
        matrix = np.linalg.lstsq(basis[fit], points[peaks[fit]], rcond=None)[0].T
        check = angles[1 - offset::2, None] + np.linspace(-0.1, 0.1, 201)
        heights, _ = trace(channel, matrix[:, 2], matrix[:, :2], check, cutoff)
        for a, h in zip(check, heights):
            mid = a[h > h.max() - band].mean()
            assert a[0] < mid - ANGLE < mid + ANGLE < a[-1]
            lo, peak, hi = np.interp(mid + np.array([-ANGLE, 0, ANGLE]), a, h)
            sags.append(1 - (lo + hi) * np.cos(ANGLE) / (2 * peak))
    return np.asarray(sags)


def photograph(path, outer, crown):
    expected = "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940"
    assert sha256(path.read_bytes()).hexdigest() == expected
    with Image.open(path) as image:
        rgb = np.asarray(image.convert("RGB"), float)
    channel = rgb[:, :, 0] - rgb[:, :, 2]
    cases = np.array([
        measure(channel, cutoff, band)
        for cutoff, band in itertools.product((25, 35, 45, 55), (0.01, 0.02, 0.03))
    ])
    # Intersection of a radial ray with the trial circle.
    base = outer - crown
    height = base * np.cos(ANGLE) + np.sqrt(crown**2 - (base * np.sin(ANGLE))**2)
    sag = 1 - height * np.cos(ANGLE) / outer
    old, new = abs(cases), abs(cases - sag)
    medians = np.median(cases, axis=1)
    print("Trial sag, photo medians", sag, medians.min(), medians.max())
    print("Closer teeth out of 20", (new < old).sum(axis=1))
    print("Median of mean errors, chord and crown",
          np.median(old.mean(axis=1)), np.median(new.mean(axis=1)))
    assert np.all(new.mean(axis=1) < old.mean(axis=1))


def check(scene, *, coarse=False):
    code = """
    import {toothFlanks,minuteIndex,fingerTip,fingerRadius,transferPhase}
      from "./src/features/moonwatch/mechanism.ts";
    const {leaves,pinion}=minuteIndex;
    console.log(JSON.stringify([toothFlanks(leaves),pinion,fingerTip,
      fingerRadius,transferPhase,leaves]));
    """
    rows = subprocess.check_output(["node", "--input-type=module", "-e", code])
    flank, pinion, tip, nose, phase, teeth = json.loads(rows)
    assert teeth == 20
    pitch = 2 * np.pi / teeth
    (wheel,) = solids(scene, "transfer", "brass")
    (bar,) = solids(scene, "finger", "chrome")
    center = axis(scene, "transfer")
    distance = np.linalg.norm(center)
    offset = phase - np.arctan2(-center[1], -center[0])
    # Use the same last flank segment as counterFlanks. A circle
    # tangent to its extension must reach the same tip radius.
    midpoint = len(flank) // 2
    (b, end), (a, shoulder) = flank[midpoint:midpoint + 2]
    outer = pinion * end
    x, y = pinion * shoulder * np.array([np.cos(a), np.sin(a)])
    limit = np.arctan2(outer * np.cos(b) - x, y - outer * np.sin(b))
    crown = ((x - outer) * np.cos(limit) + y * np.sin(limit)) / (1 - np.cos(limit))
    base = outer - crown
    tx, ty = base + crown * np.cos(limit), crown * np.sin(limit)
    assert ANGLE < min(b, np.arctan2(ty, tx))
    # Confirm the registration against the outer vertices of the GLB.
    points = wheel.vertices[:, :2] - center
    radii = np.linalg.norm(points, axis=1)
    assert abs(radii.max() - outer) < 1e-6
    corners = points[radii > outer - 1e-6]
    delta = np.arctan2(corners[:, 1], corners[:, 0]) - phase
    np.testing.assert_allclose(abs((delta + pitch / 2) % pitch - pitch / 2), b, atol=1e-6)

    # Upper bound. Give the finger its entire disk of revolution, plus
    # its numerical guard. The remaining flanks never enter that disk.
    guard = 0.0003
    reach = np.linalg.norm(bar.vertices[:, :2], axis=1).max() + guard
    assert max(r for _, r in flank[midpoint + 1:]) == shoulder
    assert pinion * shoulder < np.hypot(tx, ty) < distance - reach
    # Give each crown a FULL disk. For transfer travel beta the nearest
    # center is displaced by beta - offset, up to the half-pitch crest.
    assert 0 < offset < pitch / 2
    limit = np.arccos((distance**2 + base**2 - (reach + crown)**2) / (2 * distance * base))
    maximum = (offset + limit) / pitch
    if coarse:
        assert 0.461 < maximum < 0.462
    else:
        # The beveled nose used to overrun its nominal radius by
        # 0.000040 mm. Check the new reach against the smooth envelope.
        assert abs(reach - (np.linalg.norm(tip) + nose + guard)) < 1e-6
        assert 0.46079 < maximum < 0.46080
    print("Trial crown radius, maximum advance (pitch)", crown, maximum)
    length = np.linalg.norm(tip)
    bite = length + nose + guard + outer - distance
    beta = pitch / 2 - offset
    required = np.hypot(distance - base * np.cos(beta), base * np.sin(beta))
    print("Analytic bite, minimum at crest (mm)", bite, required - crown + outer - distance)
    assert required > length + nose + guard + crown

    # A different phase for each displayed driving pose. Test the
    # incoming contact of two analytic circles, allowing the complete
    # 0 to 0.0006 gap range instead of requiring the nominal guard.
    _, loaded = operating_angles()
    lead = np.arctan2(tip[1], tip[0]) - np.arctan2(center[1], center[0])
    theta = loaded[:, :, 1] + lead
    x, y = distance - length * np.cos(theta), length * np.sin(theta)
    d = np.hypot(x, y)

    def adjustment(gap):
        corner = np.arccos((d**2 + base**2 - (crown + nose + gap)**2) / (2 * d * base))
        return -loaded[:, :, 2] - np.arctan2(y, x) - corner - offset

    lo, hi = adjustment(0.0006), adjustment(0)
    assert np.all(lo < hi) and lo.max() > hi.min()
    print("Largest lower and smallest upper phase corrections (deg)",
          np.degrees([lo.max(), hi.min()]))
    return outer, crown


if __name__ == "__main__":
    outer, crown = check(trimesh.load_scene(MODEL, process=False))
    if len(sys.argv) > 1:
        photograph(Path(sys.argv[1]), outer, crown)
