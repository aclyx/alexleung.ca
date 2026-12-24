"""Project two exported forks with the same camera per service frame.

Usage from repo root: python scripts/moonwatch/evidence/fork_service.py \
    <second service directory> <previous GLB> [current GLB]

Use the plate seats and lower bearings from bank_registration. The loose
fork and the stop positions are not controls here. Compare three poses
instead of treating the recorded position as a known angle. The two
frames share the same service, camera and likely the same bank.
"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from bank_registration import affine, pts
from PIL import Image
from well_registration import SEATS, live_axes, read_seats

# Manual picks at 898 x 505. The dark horns abut the balance seat in
# projection. Treat those picks as approximate. Arm picks are the lower
# edge of the metal at the given x, not the shadow beneath it.
PICKS = {
    344: {
        "guard": (503, 211),
        "hornRight": (486, 212),
        "hornLeft": (500, 226),
        "entryArm": (393, 286),
        "exitArm": (475, 268),
    },
    346: {
        "guard": (502, 297),
        "hornRight": (485, 298),
        "hornLeft": (499, 311),
        "entryArm": (393, 370),
        "exitArm": (475, 351),
    },
}


def controls(model):
    pivots = live_axes(model)
    seats = read_seats(model)
    return np.array(
        [
            pivots["fork"],
            pivots["escape"],
            seats[SEATS["inner"]],
            seats[SEATS["outer"]],
            pivots["balance"],
        ]
    )


def fork(path):
    scene = trimesh.load_scene(path, process=False)
    origin = scene.graph["fork"][0][:3, 3]
    pieces = []
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != "fork":
            continue
        tag = scene.graph.transforms.edge_data["fork", node]["metadata"].get("contact")
        t, g = scene.graph[node]
        m = scene.geometry[g].copy().apply_transform(t)
        # The staff crosses the origin plane. The working web, horns and
        # stones all moved below it when the two escape levels were lowered.
        # A positive-z filter silently discarded the entire current fork.
        if not tag and m.bounds[0, 2] < origin[2] < m.bounds[1, 2]:
            continue
        pieces.append((tag, m.vertices[:, :2] - origin[:2], m.faces))
    required = {"entry", "middle", "exit", "forkTail", "guard", "hornLeft", "hornRight"}
    missing = required.difference(tag for tag, _, _ in pieces)
    if missing:
        raise ValueError(f"Missing fork features in {path}: {sorted(missing)}")
    return pieces


def project(pieces, cam, origin, angle):
    c, s = np.cos(angle), np.sin(angle)
    for tag, v, faces in pieces:
        uv = (origin + v @ np.array([[c, s], [-s, c]])) @ cam[:2] + cam[2]
        yield tag, uv, faces


def section(triangles, col, at):
    # Linear intersections at the scanline, including beveled faces.
    a = triangles.reshape(-1, 2)
    b = np.roll(triangles, 1, axis=1).reshape(-1, 2)
    cut = (a[:, col] > at) != (b[:, col] > at)
    if not np.any(cut):
        return np.array([])
    t = (at - a[cut, col]) / (b[cut, col] - a[cut, col])
    return a[cut, 1 - col] * (1 - t) + b[cut, 1 - col] * t


def samples(i, im, projected, pivot):
    tagged = {tag: xy for tag, xy, _ in projected if tag}
    for name, obs in PICKS[i].items():
        if name.endswith("Arm"):
            x = obs[0]
            ys = np.concatenate([section(v[faces], 0, x) for _, v, faces in projected])
            if len(ys):
                yield name, obs, (x, ys.max())
            else:
                yield name, obs, (x, np.nan)
        else:
            v = tagged[name]
            yield name, obs, v[np.argmax((v - pivot) @ (v.mean(0) - pivot))]
    # The shaft runs across pale plate between the head and stops. At
    # three levels, measure the continuous dark band containing x = 427.
    tail = next(v[faces] for name, v, faces in projected if name == "forkTail")
    for y in [297, 302, 310] if i == 344 else [380, 385, 395]:
        xs = section(tail, 1, y)
        for limit in (90, 110, 130):
            left = right = 427
            assert im[y, 427] < limit
            while left > 418 and im[y, left - 1] < limit:
                left -= 1
            while right < 439 and im[y, right + 1] < limit:
                right += 1
            assert left > 418 and right < 439
            obs = ((left + right) / 2, y)
            yield (
                f"tail{limit}",
                obs,
                ((xs.min() + xs.max()) / 2 if len(xs) else np.nan, y),
            )


def main():
    base = Path(sys.argv[1])
    old = Path(sys.argv[2])
    new = Path(sys.argv[3]) if len(sys.argv) > 3 else MODEL
    axes = controls(old)
    np.testing.assert_allclose(axes, controls(new), atol=1e-6)
    models = [fork(old), fork(new)]
    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "frame",
            "sha256",
            "controls",
            "angle",
            "feature",
            "obs_x",
            "obs_y",
            "prior_x",
            "prior_y",
            "prior_error_px",
            "current_x",
            "current_y",
            "current_error_px",
        ]
    )
    for i in PICKS:
        file = base / f"frame-{i}.png"
        digest = sha256(file.read_bytes()).hexdigest()
        im = np.asarray(Image.open(file).convert("L"))
        assert im.shape == (505, 898)
        for n in [4, 5]:
            cam = affine(axes[:n], pts[i][:n])
            for angle in [-0.13, 0, 0.13]:
                pairs = [
                    samples(
                        i,
                        im,
                        list(project(m, cam, axes[0], angle)),
                        axes[0] @ cam[:2] + cam[2],
                    )
                    for m in models
                ]
                for (name, obs, a), (key, ref, b) in zip(*pairs, strict=True):
                    assert key == name and ref == obs
                    out.writerow(
                        [
                            i,
                            digest,
                            n,
                            angle,
                            name,
                            *obs,
                            *np.round(
                                [
                                    *a,
                                    np.linalg.norm(np.subtract(a, obs)),
                                    *b,
                                    np.linalg.norm(np.subtract(b, obs)),
                                ],
                                3,
                            ),
                        ]
                    )


if __name__ == "__main__":
    main()
