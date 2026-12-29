"""Probe the loose chronograph fixing as installed in the exported 3861.

Run with the chrono_bridge.py environment. Optional photo comparison takes
a folder made by pdfimages -j on the DTK print with output prefix img.
All axial dimensions are regression targets in model mm.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image
from scipy.ndimage import label, map_coordinates
from scipy.signal import detrend

from chrono_bridge import MODEL, body, distance, solids

CENTER = np.array([-4.914, 5.103])
ANGLES = (np.arange(48) + 0.35) / 48
DIRECTIONS = np.c_[np.cos(np.pi * 2 * ANGLES), np.sin(np.pi * 2 * ANGLES)]


def levels(mesh, points, sign=1):
    """Z intersections of vertical rays with upward or downward faces."""
    a, b, c = mesh.triangles.transpose(1, 0, 2)
    u, v = b - a, c - a
    d = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    keep = d * sign > 1e-12
    a, u, v, d = (t[keep] for t in (a, u, v, d))
    for x, y in points + CENTER:
        dx, dy = x - a[:, 0], y - a[:, 1]
        i = (dx * v[:, 1] - dy * v[:, 0]) / d
        j = (u[:, 0] * dy - u[:, 1] * dx) / d
        hit = (i >= 0) & (j >= 0) & (i + j <= 1)
        yield np.unique((a[:, 2] + i * u[:, 2] + j * v[:, 2])[hit].round(6))


def check(scene, screw):
    (deck,) = solids(scene, "works", "stripes")
    # Sample outside the core and inside the crests. Advancing one
    # revolution must gain one pitch. Stacked plain rings fail this.
    for angle, z in zip(ANGLES, levels(screw, 0.432 * DIRECTIONS)):
        hits = z[z < 3.30]
        assert len(hits) == (8 if angle < 0.5 else 7), (angle, hits)
        expected = 1.336 + 0.248 * (np.arange(len(hits)) + angle)
        # Includes chord error on the 32-sided thread.
        assert np.max(abs(hits - expected)) < 0.004, (angle, hits)
    # Check the entire bearing annulus on the head and on its shoulder.
    # An undersized through hole or an invisible solid lid fails the third ring.
    for r in (0.61, 0.70, 0.77):
        down = [max(z) for z in levels(deck, r * DIRECTIONS)]
        up = [min(z) for z in levels(screw, r * DIRECTIONS, -1)]
        assert np.max(np.abs(np.array([down, up]) - 3.398)) < 1e-5
    assert all(len(z) == 0 for z in levels(deck, 0.55 * DIRECTIONS))
    # Slot orientation in DTK 14 registered by three jewels and the port.
    tangent = np.array([np.cos(-1.17), np.sin(-1.17)])
    normal = np.array([-tangent[1], tangent[0]])
    for width in (-0.14, -0.08, 0, 0.08, 0.14):
        points = np.linspace(-0.56, 0.56, 9)[:, None] * tangent + width * normal
        z = [max(hits) for hits in levels(screw, points)]
        target = 3.913 if abs(width) < 0.09 else 4.0
        assert np.max(abs(np.array(z) - target)) < 1e-5, (width, z)

    def whole(group):
        return body(trimesh.util.concatenate(list(solids(scene, group))))

    bolt = body(screw)
    glass = distance(bolt, whole("rearGlass"))
    assert abs(glass - 0.27) < 1e-5, glass
    print(f"48 helix sections, 144 seat pairs, 45 slot points. Rear glass {glass:.6f}")
    for name in ("bridge", "centerBridge"):
        receiving = whole(name)
        gap = distance(bolt, receiving)
        assert 0.015 < gap < 0.031, (name, gap)
        # In the thin facing a shift toward -Y can still miss the crest.
        forced = 0
        for dx, dy in np.vstack((np.eye(2), -np.eye(2))) * 0.045:
            shifted = screw.copy().apply_translation([dx, dy, 0])
            forced += distance(body(shifted), receiving) <= 0
        assert forced >= 3, (name, forced)
        print(f"{name} clearance {gap:.6f}, {forced} forced contacts")



# Same centered width comparison as loose_screws.py with the PDF crops.
# Use both sides of the *same* service. No absolute scale or axial calibration.
STATIONS = np.arange(0.005, 2.2, 0.01)


def profile(triangles, tilt):
    c, s = np.cos(np.deg2rad(tilt)), np.sin(np.deg2rad(tilt))
    a = triangles[:, :, 0] * s - triangles[:, :, 2] * c
    b = triangles[:, :, 1]
    x, y = (a - a.min()) / np.ptp(b), b / np.ptp(b)
    u, v = np.roll(x, 1, axis=1), np.roll(y, 1, axis=1)
    widths = np.zeros_like(STATIONS)
    for i, station in enumerate(STATIONS):
        cross = (x < station) != (u < station)
        t = (station - x[cross]) / (u[cross] - x[cross])
        section = y[cross] + (v[cross] - y[cross]) * t
        if len(section):
            widths[i] = np.ptp(section)
    return widths


def observed(im, head, tip, cutoff):
    labels = label(im < cutoff, np.ones((3, 3)))[0]
    component = labels[int(head.imag), int(head.real)]
    assert component != 0
    y, x = np.where(labels == component)
    shape = (x + 1j * y - head) * abs(tip - head) / (tip - head)
    diameter = np.ptp(shape.imag) + 1
    j = np.rint(shape.real - shape.real.min()).astype(int)
    hi = np.full(j.max() + 1, -np.inf)
    lo = -hi
    np.maximum.at(hi, j, shape.imag)
    np.minimum.at(lo, j, shape.imag)
    width = (hi - lo + 1) / diameter
    stations = (np.arange(len(width)) + 0.5) / diameter
    return diameter, np.interp(STATIONS, stations, width, left=0, right=0)


def pitch(im, tip, head):
    # Check repetition in the grayscale shaft independently of its outline.
    direction = (head - tip) / abs(head - tip)
    x = np.arange(6, 89, 0.1)
    z = tip + direction * (x[:, None] + 1j * np.arange(-15, 16))
    v = map_coordinates(im, [z.imag, z.real], order=1)
    periods = np.arange(6, 17, 0.01)
    spectrum = detrend(v, axis=0).T @ np.exp(-2j * np.pi * x[:, None] / periods)
    return periods[np.abs(spectrum).mean(0).argmax()]


def measure(folder, mesh, *, current):
    profiles = [profile(mesh.triangles, a) for a in (3, 6, 9)]
    for n, head, tip, digest in (
        (31, 634 + 299j, 521 + 276j, "28996b219f617af9e9659188a52c34826b7aafb767a7fb4666a07e8b82468c6c"),
        (32, 686 + 194j, 574 + 175j, "e94c9bcdea5f54ec0e82002f9de2e0f29220ba898219c2511f89d152a603d8b9"),
    ):
        path = folder / f"img-{n:03}.jpg"
        assert sha256(path.read_bytes()).hexdigest() == digest
        im = np.asarray(Image.open(path).convert("L"), float)
        period = pitch(im, tip, head)
        for cutoff in (125, 165, 205):
            diameter, w = observed(im, head, tip, cutoff)
            scores = [
                np.minimum(w, g).sum() / np.maximum(w, g).sum() for g in profiles
            ]
            print(
                f"DTK {n - 15}, cutoff {cutoff}, pitch {period:.2f} px, "
                f"pitch/head {period / diameter:.4f}, profile IoU {np.round(scores, 4)}"
            )
            # Broad discrimination from the smooth, short previous profile.
            if current:
                assert min(scores) > 0.88
                assert abs(period / diameter - 0.248 / np.ptp(mesh.vertices[:, 1])) < 0.01


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--photos", type=Path)
    parser.add_argument("--before", type=Path, help="Previous raw GLB for photo comparison")
    args = parser.parse_args()
    if args.before:
        if not args.photos:
            parser.error("--before requires --photos")
        previous = trimesh.load_scene(args.before, process=False)
        # The earlier export predates the common screw tag. Isolate
        # all seven solids in its radial envelope, including the bezel.
        pieces = [
            m for m in solids(previous, "works")
            if np.linalg.norm(m.vertices[:, :2] - CENTER, axis=1).max() < 1.1
        ]
        assert len(pieces) == 7, "Unexpected baseline screw"
        print(args.before)
        measure(args.photos, trimesh.util.concatenate(pieces), current=False)
    scene = trimesh.load_scene(MODEL, process=False)
    pieces = list(solids(scene, "works", contact="chronographScrew"))
    assert pieces, "Missing tagged works screw"
    bolt = trimesh.util.concatenate(pieces)
    check(scene, bolt)
    if args.photos:
        print(MODEL)
        measure(args.photos, bolt, current=True)
