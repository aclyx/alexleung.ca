"""Compare both stop horns against the loose lever in DTK 35.

Run from the repository root. Supply ref-009.jpg from pdfimages -j on
the entire audit, followed optionally by the full movement GLB.
"""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from keyless_contact import groove_surfaces, pieces
from PIL import Image
from scipy.ndimage import label
from scipy.spatial import ConvexHull
from stop_blade import face_scales


def read(path):
    digest = "811cbfe8fc4c547f1142ddc1b95ea7beb6c256916e74b5e7a10cae9aaaa8c7ad"
    assert sha256(path.read_bytes()).hexdigest() == digest
    with Image.open(path) as src:
        return np.asarray(src.convert("L"))


def ellipses(photo):
    # As in stop_diameter.py. Under scaled orthography the circular
    # cap's minor axis is parallel to the projected post. The lower
    # boss emerges below the blade, fixing the downward sign.
    crop = photo[140:190, 590:655]
    for level, x0, y0, major in face_scales(photo):
        regions, _ = label(crop > level)
        y, x = np.where(regions == regions[24, 31])
        eig, axes = np.linalg.eigh(np.cov([x, y], bias=True))
        d = axes[:, 0] * np.sign(axes[1, 0])
        yield level, np.array([x0, y0]), d, np.sqrt(eig[0] / eig[1]), major


def landmarks(photo):
    # Take all dark pixels around the narrow flare. Allow four more
    # pixels on every side, then use a convex hull to bound the norm.
    y, x = np.where(photo[85:172, 490:565] < 215)
    tips = np.column_stack((x + 490, y + 85))
    pixels = np.vstack([tips + [a, b] for a in (-4, 4) for b in (-4, 4)])
    marker = np.array([701, 81])
    assert photo[79:84, 699:704].max() < 155
    return pixels[ConvexHull(pixels).vertices], marker


def limit(tips, marker, center, d, cosine, extra):
    # Deproject the minor axis, then multiply both axes by cosine.
    # Scale cancels. Choose e in the direction of the broad horn.
    e = d[::-1] * [1, -1]
    x = cosine * ((tips - center) @ e)
    y = -((tips - center) @ d) + extra
    # Lower-bound the broad reach. Allow the entire +/-2 px marker
    # square, even granting its two best projections independently.
    margin = 2 * np.abs(d).sum()
    u = cosine * ((marker - center) @ e - margin)
    v = -((marker - center) @ d) - margin
    assert y.min() > 0 and u > 0 and v > 0

    # For any projected drop s >= 0 from the cap to this marker,
    # the squared ratio is at most [x²+(s+y)²]/[u²+(s+v)²].
    # Test all depths analytically. For a claimed squared limit k>1,
    # denominator*k - numerator is convex with a known minimum.
    def passes(k):
        s = np.maximum(0, (y - k * v) / (k - 1))
        return np.all(k * (u * u + (s + v) ** 2) >= x * x + (s + y) ** 2)

    return bisect_limit(passes)


def bisect_limit(passes):
    lo, hi = 1.0, 4.0
    assert passes(hi)
    for _ in range(45):
        k = (lo + hi) / 2
        if passes(k):
            hi = k
        else:
            lo = k
    return np.sqrt(hi)


def perspective(center, d, cosine, major, focal):
    # Sensitivity only. Use centered principal point, square pixels,
    # no distortion, and rays whose camera Z coordinate is one.
    pp = np.array([539.5, 303.0])
    e = d[::-1] * [1, -1]
    m = np.diag([float(focal), float(focal), 1.0])
    m[:2, 2] = pp - center
    cone = np.zeros((3, 3))
    cone[:2, :2] = np.outer(e, e) + np.outer(d, d) / cosine**2
    cone[2, 2] = -((major / 2) ** 2)
    cone = m.T @ cone @ m

    # Circular section of X' cone X = 0. In its plane the restricted
    # quadratic form must have both eigenvalues equal to the middle
    # eigenvalue. Choose the branch that projects the foot downward.
    eig, vec = np.linalg.eigh(cone)
    low, mid, high = eig
    assert high >= mid > 0 > low
    candidates = []
    for sign in (-1, 1):
        n = vec[:, 2] * np.sqrt((high - mid) / (high - low)) * sign + vec[
            :, 0
        ] * np.sqrt((mid - low) / (high - low))
        n *= np.sign(n[2])
        # Choose n.X=1 as datum. The cone gradient at the circle
        # center must point along n, the post axis.
        z = np.linalg.solve(cone, n)
        origin = z / (z @ n)
        if (n[:2] - n[2] * origin[:2] / origin[2]) @ d > 0:
            candidates.append((n, origin))
    ((n, origin),) = candidates
    radius = np.sqrt(-origin @ cone @ origin / mid)
    length = np.linalg.norm(origin - n)
    up = (origin - n) / length
    across = np.cross(n, up)
    # Check by reprojecting a complete circle onto the fitted ellipse.
    angle = np.linspace(0, 2 * np.pi, 51)[:, None]
    edge = origin + radius * (np.cos(angle) * across + np.sin(angle) * up)
    q = edge[:, :2] / edge[:, 2, None] * focal + pp - center
    np.testing.assert_allclose(
        (q @ e) ** 2 + ((q @ d) / cosine) ** 2, (major / 2) ** 2, rtol=1e-6
    )

    def coordinates(points):
        rays = np.column_stack(((points - pp) / focal, np.ones(len(points))))
        assert (rays @ n).min() > 0
        local = rays / (rays @ n)[:, None] - origin
        return local @ across, local @ up

    return coordinates, length, radius


def pinhole_limit(tips, marker, fit, focal, extra_radii):
    coordinates, length, radius = perspective(*fit, focal)
    square = marker + np.array([[-2, -2], [2, -2], [2, 2], [-2, 2]])
    u, v = coordinates(square)
    assert v.min() > 0 and u.min() * u.max() > 0
    u, v = min(abs(u)), min(v)
    x, y = coordinates(tips)
    assert y.min() > 0
    delta = radius * extra_radii
    # At axial depth h behind the cap each ray-plane intersection
    # scales by 1+h. Subtract the displaced post center, divide both
    # reaches by 1+h and use t=h/(1+h) in [0,1]. The flare may sit
    # up to delta farther back, increasing both absolute components.
    # Flare coordinates are a+b*t. Broad lower bounds are u,v+length*t.
    ax, bx = x * (1 + delta), -delta * x
    ay, by = y + delta * (y + length), length - delta * (y + length)

    def passes(k):
        a = k * length**2 - bx**2 - by**2
        b = k * v * length - ax * bx - ay * by
        c = k * (u * u + v * v) - ax**2 - ay**2
        # Minimum of a*t²+2*b*t+c over [0,1], including endpoints.
        t = np.clip(-b / np.maximum(a, 1e-18), 0, 1)
        return (
            min((a * t * t + 2 * b * t + c).min(), c.min(), (a + 2 * b + c).min()) >= 0
        )

    return bisect_limit(passes)


def cap_radius(scene):
    (cap,) = [m for m in pieces(scene, "balanceStop") if m.extents[0] < 0.5]
    p = scene.graph["balanceStop"][0][:2, 3]
    top = cap.vertices[cap.vertices[:, 2] > cap.bounds[1, 2] - 1e-6]
    return np.linalg.norm(top[:, :2] - p, axis=1).max()


def model(scene):
    pivot = scene.graph["balanceStop"][0][:2, 3]
    (blank,) = [m for m in pieces(scene, "balanceStop") if m.extents[0] > 5]
    p = blank.vertices[:, :2] - pivot
    r = np.linalg.norm(p, axis=1)
    narrow = r[(p[:, 1] < -1.1) & (abs(p[:, 0]) < 0.5)].max()
    broad = r[p[:, 0] < -1].max()
    winding, _, _ = groove_surfaces(pieces(scene, "slidingPinion"))
    stem = scene.graph["slidingPinion"][0][:3, 3]
    face = winding.vertices[winding.vertices[:, 0] > winding.bounds[1, 0] - 1e-6]
    radius = np.linalg.norm(face[:, 1:] - stem[1:], axis=1).max()
    return narrow, broad, abs(pivot[1] - stem[1]) - radius, blank.extents[2]


def compare(photo, scene):
    tips, marker = landmarks(photo)
    ell = list(ellipses(photo))
    assert len(ell) == 32
    narrow, broad, reach, thickness = model(scene)
    print("GLB narrow, broad, ratio", narrow, broad, narrow / broad)
    print("Minimum reach to plane land", reach)
    print("Cap minor / major range", np.percentile([a[3] for a in ell], [0, 100]))
    # The second trial allows a shift as large as the entire blank
    # thickness at 100 px/mm, even without a reduction for tilt.
    extra = 11
    assert thickness * 100 < extra + 1e-4
    for shift in (0, extra):
        limits = [limit(tips, marker, c, d, k, shift) for _, c, d, k, _ in ell]
        high = max(limits)
        print("Differential px", shift, "ratio extrema", min(limits), high)
        print("Max narrow if broad unchanged", high * broad)
        print("Min broad if narrow unchanged", narrow / high)
        print(
            "Relative reach error to reconcile (%)", 100 * (narrow / (high * broad) - 1)
        )
        assert high * broad < reach < narrow

    radius = cap_radius(scene)
    print(
        "Pinhole calibration trial, GLB cap diameter and thickness",
        2 * radius,
        thickness,
    )
    for focal in (450, 720, 1080, 1620, 2160):
        bounds = [
            max(
                pinhole_limit(tips, marker, fit, focal, delta / radius)
                for _, *fit in ell
            )
            for delta in (0, thickness)
        ]
        print("Focal px, same height and full gauge bounds", focal, *bounds)
        if focal == 450:
            assert min(bounds) > narrow / broad
        if focal == 1080:
            assert max(bounds) < narrow / broad


if __name__ == "__main__":
    compare(
        read(Path(sys.argv[1])),
        trimesh.load_scene(sys.argv[2] if len(sys.argv) > 2 else MODEL, process=False),
    )
