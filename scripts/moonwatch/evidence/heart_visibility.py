"""Can either service see the inferred hub below the seconds heart?

Pass the audit directory containing ref-040.jpg and ref-042.jpg and,
optionally, the full movement GLB. Run from the repository root.
"""

import itertools
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, solids
from pickup_port import port, runner
from pickup_shoulder import landmarks, radius, registration, rim_fit
from PIL import Image
from recorder_faces import section
from shapely.geometry import Point, box


def photo(path, expected):
    assert sha256(path.read_bytes()).hexdigest() == expected
    with Image.open(path) as image:
        return image.convert("RGB")


def loose(im, scene, drop):
    # DTK 19 with the long staff pointing right. As in pickup_shoulder,
    # model azimuth a projects across the staff as sin(angle+bearing-a).
    # The direction toward the camera is therefore angle+bearing.
    web, rib = sorted(solids(scene, "runner", "brass"), key=radius, reverse=True)
    marks = landmarks(web, rib)
    ratios = [
        0,
        (web.bounds[1, 2] - rib.bounds[0, 2]) / radius(web),
        web.extents[2] / radius(web),
    ]
    rows = []
    for roll, cut, ratio in itertools.product(
        (14.75, 15, 15.25, 15.375), (145, 175, 205, 215), ratios
    ):
        phi = np.radians(roll)
        rim, _, _, err = rim_fit(im, phi, cut, ratio)
        _, _, q, _, r = rim
        assert err < 1.1
        displacement = drop * np.sqrt(1 - q * q) / q
        for low in (90, 105, 120):
            angle, bearing = registration(im, phi, low, rim, r / radius(web), marks)
            direction = np.degrees(angle + bearing)
            rows.append([q, direction - 2.42, direction + 2.42, displacement])
    assert len(rows) == 144
    lo, hi = np.min(rows, axis=0), np.max(rows, axis=0)
    print("Loose cosine, azimuth endpoints (deg), projected center travel (mm)", lo, hi)
    # Enclose every ray from the center of each level of the hub,
    # for all angles between the two endpoints and the whole drop.
    assert lo[1] > 0 and hi[2] < 90 and hi[3] < 0.5
    return box(0, 0, 0.5, 0.5)


def check(folder, scene):
    (hub,) = solids(scene, "heart", "steel")
    (heart,) = solids(scene, "heart", "brushed")
    (shaft,) = solids(scene, "runner", "steel", "runnerStaff")
    z = heart.bounds[0, 2] + 0.00001
    outline, (hole,) = section(heart, [0, 0], z)
    core, empty = section(shaft, [0, 0], z)
    err = core.exterior.hausdorff_distance(hole.exterior)
    assert not empty and err < 1e-6 and hub.bounds[1, 2] < z
    drop = z - hub.bounds[0, 2]
    r = radius(hub)
    print("Hub radius, drop, staff-to-seat section error (mm)", r, drop, err)
    video = photo(
        folder / "ref-040.jpg",
        "aeaed242fed94636f0589bac3ec7957006ecde25bb78744d9d85ba4589471364",
    )
    red = np.asarray(video, float)[:, :, 0]
    center, correction = runner(red)
    a, b = np.linalg.svd(correction, compute_uv=False)
    q = b / a
    web, rib = sorted(solids(scene, "runner", "brass"), key=radius, reverse=True)
    separation = landmarks(web, rib)[1]
    scale = [
        np.linalg.norm(correction @ (port(red, level, correction) - center))
        / (separation * b)
        for level in (100, 120, 145, 165)
    ]
    print(
        "07:01 shaft displacement for 0.110 mm (px)",
        np.sqrt(1 - q * q) * 0.110 * np.array(scale),
    )
    # In scaled orthography the ray shifts by dz*tan(tilt) at
    # the section. At this angle even the inscribed disk suffices.
    shift = drop * np.sqrt(1 - q * q) / q
    video_gap = outline.exterior.distance(Point(0, 0)) - shift - r
    assert outline.contains(Point(0, 0)) and video_gap > 0
    print("07:01 cosine, projected travel and coverage (mm)", q, shift, video_gap)
    still = photo(
        folder / "ref-042.jpg",
        "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940",
    )
    im = np.asarray(
        still.convert("L").resize((800, 450), Image.Resampling.LANCZOS), float
    )
    centers = loose(im, scene, drop)
    loose_gap = centers.distance(outline.exterior) - r
    print("DTK 19 minimum coverage at section (mm)", loose_gap)
    assert outline.contains(centers) and loose_gap > 0


if __name__ == "__main__":
    check(
        Path(sys.argv[1]),
        trimesh.load_scene(sys.argv[2] if len(sys.argv) > 2 else MODEL, process=False),
    )
