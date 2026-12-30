"""Bound two possible radii for the extra edge of the loose runner in DTK 19.

Run at the repo root with a directory containing the embedded img-035.jpg.
Alternatively pass the audit ref-042.jpg. The optional second argument is a GLB.
"""

import itertools
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, solids
from pickup_drive import operating_angles
from PIL import Image
from recorder_comparison import image
from recorder_faces import section
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares


def radius(mesh):
    return np.linalg.norm(mesh.vertices[:, :2], axis=1).max()


def azimuth(p):
    return np.arctan2(p[..., 1], p[..., 0])


def sample(im, x, y, phi):
    # Positive x along the long staff. Pixel coordinates refer to corners.
    c, s = np.cos(phi), np.sin(phi)
    p = np.stack(np.broadcast_arrays(x, y), axis=-1) @ [[c, s], [-s, c]]
    return map_coordinates(im, [p[..., 1] + 133.5, p[..., 0] + 377.5], order=1)


def rim_fit(im, phi, threshold, thickness):
    x, y = np.meshgrid(np.arange(-70, 75, 0.1), np.arange(-124, 125))
    dark = sample(im, x, y, phi) < threshold
    left = np.where(dark, x, 100).min(axis=1)
    right = np.where(dark, x, -100).max(axis=1)
    y = y[:, 0]
    # Fit on the outer strips. Neither the staff nor the shoulder is here.
    m = (abs(y) > 75) & (abs(y) < 116) & (right > left)
    assert m.sum() > 60

    def error(params):
        a, b, q, cy, r = params
        dx = q * np.sqrt(np.maximum(r**2 - (y[m] - cy) ** 2, 0))
        return np.r_[a - dx - left[m], b + dx - right[m]]

    def fixed(v):
        u, q, cy, r = v
        w = r * thickness * np.sqrt(1 - q * q)
        return u - w / 2, u + w / 2, q, cy, r

    if thickness:
        fit = least_squares(
            lambda v: error(fixed(v)), [0, 0.25, 1, 120], loss="soft_l1",
            bounds=([-10, 0.12, -8, 115], [10, 0.45, 9, 127]),
        )
        params = fixed(fit.x)
    else:
        fit = least_squares(error, [-5, 5, 0.24, 0, 120], loss="soft_l1")
        params = fit.x
    observe = (y >= 20) & (y <= 48)
    return params, y[observe], right[observe], np.percentile(abs(fit.fun), 90)


def landmarks(web, rib):
    # Read both openings and the rib from the GLB. The central bore
    # is smaller than the port. The long opening is the broadest.
    _, holes = section(web, [0, 0], web.bounds.mean(0)[2])
    _, port, arc = sorted(holes, key=lambda p: p.bounds[2] - p.bounds[0])
    h = np.array(port.bounds).reshape(2, 2).mean(axis=0)
    port_angle = azimuth(h)
    near = np.min((port_angle - azimuth(np.asarray(arc.exterior.coords))) % (2 * np.pi))
    rib_mid = rib.bounds.mean(axis=0)[:2]

    size = np.linalg.norm(np.asarray(port.exterior.coords) - h, axis=1).max()
    return port_angle, np.linalg.norm(h), size, near, rib_mid


def registration(im, phi, low, rim, scale, marks):
    # Candidate opening and wall, then a brighter strip at the rib.
    picks = []
    for x0, x1, y0, y1, cutoff in (
        (-22.5, -16, -78, -51, low), (-9, -4, -97, -69, low + 16)
    ):
        x, y = np.meshgrid(np.arange(x0, x1, 0.05), np.arange(y0, y1, 2))
        edge = np.where(sample(im, x, y, phi) < cutoff, x, np.inf).min(axis=1)
        valid = np.isfinite(edge)
        assert valid.sum() > 7
        picks.append(np.column_stack((edge[valid], y[valid, 0])))
    left, wall = picks
    x, y = np.meshgrid(np.arange(10.0, 15.1), np.arange(-34, -16, 0.05))
    bright = sample(im, x, y, phi) > low + 53
    y0 = np.where(bright, y, 0).min(axis=0)
    y1 = np.where(bright, y, -100).max(axis=0)
    strip = np.median((y0 + y1) / 2)

    a, _, q, cy, _ = rim
    port_angle, length, size, near, rib_mid = marks
    length *= scale
    size *= scale
    trial = np.radians(np.arange(-179.5, 0, 0.5))[:, None]
    dy = left[:, 1] - cy - length * np.sin(trial)
    dx = np.sqrt(np.maximum(size**2 - dy**2, 0))
    predicted = a + q * (length * np.cos(trial) - dx)
    dp = np.hypot(predicted - left[:, 0], np.maximum(0, abs(dy) - size))
    dw = (wall[:, 0] - a) * np.sin(trial + near)
    dw -= (wall[:, 1] - cy) * q * np.cos(trial + near)
    dr = np.linalg.norm(rib_mid) * scale * np.sin(trial.ravel() + port_angle - azimuth(rib_mid))
    # Give the broad strip three pixels of tolerance.
    error = np.mean(dp**2, axis=1) + np.mean(dw**2, axis=1) + ((cy + dr - strip) / 3)**2
    return trial.ravel()[error.argmin()], port_angle


def compare(scene, im):
    web, rib = sorted(solids(scene, "runner", "brass"), key=radius, reverse=True)
    (bar,) = solids(scene, "finger", "chrome")
    pad = max(solids(scene, "runner", "dark"), key=radius)
    (wheel,) = solids(scene, "transfer", "brass")
    tooth, _ = section(wheel, [0, 0], 2.37)
    # Require the same tooth outline throughout the candidate depth band.
    for z in (2.334, 2.362):
        outer, _ = section(wheel, [0, 0], z)
        assert tooth.symmetric_difference(outer).area < 1e-7
    shapely.prepare(tooth)
    held, _ = operating_angles()
    marks = landmarks(web, rib)
    radii = radius(pad), radius(bar)
    center = axis(scene, "transfer")
    envelope = np.linalg.norm(center) - np.linalg.norm(
        wheel.vertices[:, :2] - center, axis=1
    ).max()
    assert radii[0] < envelope < radii[1]
    print("minimum short-radius clearance", envelope - radii[0])
    tip = bar.vertices[np.linalg.norm(bar.vertices[:, :2], axis=1).argmax(), :2]
    rows = []
    for roll, cutoff, fixed in itertools.product(
        (14.75, 15, 15.25, 15.375), (145, 175, 205, 215), (False, True)
    ):
        phi = np.radians(roll)
        rim, y, edge, error = rim_fit(im, phi, cutoff, fixed * web.extents[2] / radius(web))
        _, b, q, cy, r = rim
        s = r / radius(web)
        u = np.sqrt(1 - q**2)
        for low in (90, 105, 120):
            angle, bearing = registration(im, phi, low, rim, s, marks)
            # Allow the full measured web play between wheel and shaft.
            tip_y = cy + s * radii[1] * np.sin(
                angle + bearing - azimuth(tip) + np.radians([-2.42, 2.42])
            )
            assert tip_y.max() < -50 and y.min() >= 20
            # An arc at a fixed radius and height. Use the near side,
            # fit height on odd rows and score on interleaved even rows.
            # No free recentering or rotation using the shoulder.
            for part, reach in enumerate(radii):
                transverse = (y - cy) / s
                along = np.sqrt(reach**2 - transverse**2)
                depth = ((edge - b) / s - q * along) / u
                height = web.bounds[0, 2] - np.median(depth[1::2])
                residuals = abs(depth[::2] - np.median(depth[1::2])) * u * s
                assert np.median(residuals) < 0.5 and (residuals < 2).sum() >= 14
                far = web.bounds[0, 2] - ((edge - b) / s + q * along) / u
                # Every candidate is a fixed point of the web, independent
                # of height. A collision requires overlap in Z as well.
                theta = bearing + angle - np.arcsin(transverse / reach)
                beta = theta[:, None, None] + held[None, :, :, 0]
                hit = shapely.contains_xy(tooth, reach * np.cos(beta), reach * np.sin(beta))
                if part:
                    assert 2.334 < height < 2.362
                    assert np.all(hit.sum(axis=2) >= 2)
                else:
                    assert not hit.any()
                assert far.max() < wheel.bounds[0, 2]
                beats = np.where(hit)[2] + 134
                rows.append((
                    reach, height, np.median(residuals), (residuals < 2).sum(),
                    np.degrees(angle), error, hit.sum(axis=2).min(),
                    beats.min() if part else -1, beats.max() if part else -1,
                    tip_y.min(), tip_y.max(),
                ))
    assert len(rows) == 192
    for label, data in zip(("short", "long"), (rows[::2], rows[1::2])):
        print(label, "radius, Z, median px, rows < 2 px, port angle, rim p90 px, "
              "minimum intrusions, first and last beat (-1 for none), tip Y range (px)")
        result = np.percentile(data, [0, 50, 100], axis=0)
        print(np.array2string(result, precision=4, suppress_small=True))
    return np.asarray(rows)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    if folder.is_file():
        digest = "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940"
        assert sha256(folder.read_bytes()).hexdigest() == digest
        with Image.open(folder) as source:
            small = source.convert("L").resize((800, 450), Image.Resampling.LANCZOS)
            gray = np.asarray(small, float)
    else:
        rgb = image(folder, 35, "2c7b05155adea143ae4999692a68948ef06859579733a63aa34d8fe266b36151")
        gray = np.asarray(Image.fromarray(rgb.astype(np.uint8)).convert("L"), float)
    compare(trimesh.load_scene(sys.argv[2] if len(sys.argv) > 2 else MODEL, process=False), gray)
