"""Can the whole bright strip through the round port be the pickup bar?

Run from the repository root in the assembly environment with SciPy,
Shapely and the ref-040.jpg frame used by pickup_port.py.
"""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, solids
from pickup_crest import collar_bounds
from pickup_lap import extension
from pickup_port import port, runner
from pickup_seat import slide_axis
from pickup_shoulder import landmarks, radius
from PIL import Image


def check(scene, red):
    web, rib = sorted(solids(scene, "runner", "brass"), key=radius, reverse=True)
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    bearing, reach, *_ = landmarks(web, rib)
    play, lag, tilt, *_ = collar_bounds(scene, bar)
    along = slide_axis(collar, bar)
    width = np.ptp(bar.vertices[:, :2] @ [-along[1], along[0]])

    # Rectify only the plane of the runner. For a tilted circle under
    # scaled orthography, the aspect ratio is sec(i). After rectification
    # a unit height projects at most tan(i) times the in-plane scale.
    center, matrix = runner(red)
    ratio = np.linalg.cond(matrix)
    depth = np.sqrt(ratio**2 - 1)
    marks = [port(red, t, matrix) for t in (100, 120, 145, 165)]
    offsets = (marks - center) @ matrix.T
    angles = np.arctan2(offsets[:, 1], offsets[:, 0])
    # Allow the two fitted centers to differ in depth by the entire
    # web thickness. Include the whole angular play of both seats.
    shift = depth * web.extents[2]
    scale = np.max(np.linalg.norm(offsets, axis=1)) / (reach - shift)
    uncertainty = play + tilt + np.arcsin(shift / reach)
    direction = angles + bearing - np.arctan2(along[1], along[0])
    low, high = direction.min() - uncertainty, direction.max() + uncertainty
    assert 0 < low < high < np.pi / 2

    # Pick any point in each bright end patch with a further one
    # pixel on every side. Only a single common width can cover both.
    def window(x0, x1, y0, y1):
        assert np.all(np.max(red[y0 : y1 + 1, x0 : x1 + 1], axis=1) > 160)
        return np.array([[x, y] for x in (x0 - 1, x1 + 1) for y in (y0 - 1, y1 + 1)])

    upper = window(352, 357, 212, 215)
    lower = window(347, 349, 228, 231)
    dx, dy = ((lower[:, None] - upper) @ matrix.T).reshape(-1, 2).T
    assert dx.max() < 0 and dy.min() > 0
    # The minimum of a linear projection on a box occurs at a corner.
    # Bound both terms over the whole interval of projected directions.
    across = min(-dx * np.sin(low) + dy * np.cos(high))
    bar_limit = width + depth * bar.extents[2]
    print("Rectified bar bearing (deg)", np.degrees([low, high]))
    print("Maximum scale (px/mm), depth factor, section (mm)", scale, depth, bar_limit)
    print(
        "Transverse span (px), patches at least, bar at most", across, scale * bar_limit
    )
    print("Scale required for coverage (px/mm)", across / bar_limit)
    assert across > 10 and scale * bar_limit < 7.5
    shift_px = extension(scene, collar, along, lag) * scale
    print("Maximum centered-to-stop displacement (px)", shift_px)
    assert shift_px < 1.01


if __name__ == "__main__":
    path = Path(sys.argv[1])
    digest = "aeaed242fed94636f0589bac3ec7957006ecde25bb78744d9d85ba4589471364"
    assert sha256(path.read_bytes()).hexdigest() == digest
    with Image.open(path) as image:
        channel = np.asarray(image.convert("RGB"), float)[:, :, 0]
    check(trimesh.load_scene(MODEL, process=False), channel)
