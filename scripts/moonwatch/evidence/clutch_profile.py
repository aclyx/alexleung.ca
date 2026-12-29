"""Measure both stem pinions in the exported GLB.

Optional --photo /path/to/img-061.jpg resamples DTK 44 from the service
print. Threshold and viewpoint sensitivity are reported, not used as
factory dimensions. Run gears.py and keyless_contact.py for motion.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh

from assembly import MODEL
from keyless_contact import groove_surfaces, pieces


def radial_profile(mesh, origin):
    """Outermost projected edge in 1120 directions, including the backing."""
    edges = (mesh.vertices[mesh.edges, 1:] - origin[1:]).copy()
    # Discard internal duplicates. Each remaining edge still contributes
    # both of its endpoints, even if it is nearly parallel to the axis.
    edges = np.unique(edges.reshape(-1, 4), axis=0).reshape(-1, 2, 2)
    profile = []
    for angle in np.arange(1120) * np.pi / 560:
        c, s = np.cos(angle), np.sin(angle)
        lo, hi = (edges @ [-s, c]).T
        hit = (lo < 0) != (hi < 0)
        a, b = (edges[hit] @ [c, s]).T
        profile.append(max(a + lo[hit] * (b - a) / (lo[hit] - hi[hit])))
    return np.asarray(profile)


def relief(r):
    return 1 - np.quantile(r, 0.05) / np.quantile(r, 0.95)


def check(path):
    scene = trimesh.load_scene(path, process=False)
    name = "windingPinion"
    mesh = trimesh.util.concatenate(list(pieces(scene, name)))
    origin = scene.graph[name][0][:3, 3]
    r = radial_profile(mesh, origin)
    print("072 axial relief", relief(r))
    assert 0.24 < relief(r) < 0.30
    # Valley count alone cannot reject square tips. Compare widths on
    # two concentric circles and bound every tooth in each revolution.
    for radius, low, high in [(0.83, 0.58, 0.79), (0.97, 0.20, 0.40)]:
        mask = r > radius * max(r)
        starts = np.flatnonzero(mask & ~np.roll(mask, 1))
        assert len(starts) == 14
        pitch = np.diff(np.r_[starts, starts[0] + len(r)])
        assert np.max(abs(pitch - 80)) <= 1
        widths = np.roll(mask, -starts[0]).reshape(14, 80).mean(axis=1)
        print("072 at", radius, "tooth fraction", widths.min(), widths.max())
        assert low < widths.min() <= widths.max() < high

    name = "slidingPinion"
    slider = list(pieces(scene, name))
    wind_face, set_face, _ = groove_surfaces(slider)
    center = scene.graph[name][0][:3, 3]
    left = wind_face.bounds[1, 0] - center[0]
    right = set_face.bounds[0, 0] - center[0]
    groove = (left + right) / 2
    vertices = np.vstack([m.vertices for m in slider])
    x, y, z = (vertices - center).T
    radius = np.hypot(y, z)
    span = np.ptp(x)
    fraction = (groove - x.min()) / span
    print("073 groove width / centre from dog end", right - left, fraction)
    # In DTK 44 the bright band and narrow silhouette differ. Keep the
    # groove physically fixed as the clutch seam moves towards the crown.
    np.testing.assert_allclose([left, right], [-0.929, -0.565], atol=2e-6, rtol=0)
    assert 0.363 < right - left < 0.365
    assert 0.443 < fraction < 0.445
    wind = 2 * radius[x < groove].max()
    setting = 2 * radius[x > groove].max()
    print("073 winding / setting", wind / setting, "span / width", span / setting)
    assert 0.97 < wind / setting < 1.01
    assert 1.204 < span / setting < 1.206
    # The stop-neck relief must be cut on the winding shoulder. At
    # the thrust plane only the narrow land should approach the floor.
    for r0, r1, xmin, xmax in [
        (0.54, 0.59, -0.931, -0.927),
        (0.89, 0.92, -1.053, -1.040),
    ]:
        reach = x[(x < groove) & (radius > r0) & (radius < r1)]
        assert len(reach) >= 32 and xmin < reach.max() < xmax


def photo(path):
    from PIL import Image
    from scipy.ndimage import label, map_coordinates

    assert sha256(path.read_bytes()).hexdigest() == (
        "404eeee215e20756dbeda09adfe129f6ca64d99a686810eed67e09e4869bb907"
    )
    grey = np.asarray(Image.open(path).convert("L"), float)
    assert grey.shape == (450, 800)
    angle = np.arange(1440) * np.pi / 720
    radii = np.arange(39, 64, 0.4)
    limits = []
    neck = []
    waist = []
    for cutoff in (154, 184, 212):
        for flattening in (0.908, 0.928, 0.948):
            for x, y in [(529, 191), (530, 191), (528, 191), (529, 190), (529, 192)]:
                u = x + np.outer(np.cos(angle), radii)
                v = y + flattening * np.outer(np.sin(angle), radii)
                dark = map_coordinates(grey, [v, u], order=1) < cutoff
                r = np.max(dark * radii, axis=1)
                r[r == 0] = np.median(r)
                limits.append(relief(r))
        marks, _ = label(grey < cutoff)
        y, x = np.where(marks == marks[356, 367])
        d = np.array([-57, 125])
        along = x * d[0] + y * d[1]
        across = y * d[0] - x * d[1]
        u = (along - along.min()) / np.ptp(along)
        ratio = np.ptp(across[u < 0.4]) / np.ptp(across[u > 0.6])
        print(
            "DTK 44",
            cutoff,
            "073 end ratio",
            ratio,
            "aspect",
            np.ptp(along) / np.ptp(across),
        )
        # The bright cylinder and the minimum outline width are different
        # landmarks in this oblique view. Report both along the stem axis.
        for error in np.arange(-4, 4.01, 0.5):
            a = np.arctan2(125, -57) + np.deg2rad(error)
            c, s = np.cos(a), np.sin(a)
            u, v = x * c + y * s, y * c - x * s
            at = (u - u.min()) / np.ptp(u)
            stations = np.arange(0.30, 0.701, 0.005)
            widths = np.array([np.ptp(v[abs(at - t) < 0.013]) for t in stations])
            waist.append(stations[widths < widths.min() + 3].mean())
            r = np.arange(0.26, 0.55, 0.001)
            along = u.min() + r * np.ptp(u)
            for offset in (-8, 0, 8):
                across = (v.min() + v.max()) / 2 + offset
                values = map_coordinates(
                    grey, [along * s + across * c, along * c - across * s], order=1
                )
                for threshold in (110, 120, 130):
                    regions, _ = label(values > threshold)
                    mark = regions[np.argmin(abs(r - 0.4))]
                    assert mark != 0
                    neck.append(r[regions == mark].mean())
    print("DTK 44 072 relief, 45 trials", min(limits), max(limits))
    print("DTK 44 073 bright neck fraction", min(neck), max(neck))
    print("DTK 44 073 narrowest silhouette fraction", min(waist), max(waist))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--photo", type=Path)
    args = parser.parse_args()
    if args.photo:
        photo(args.photo)
    check(args.model)
