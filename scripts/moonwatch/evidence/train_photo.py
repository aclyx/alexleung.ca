"""Compare two exports against DTK's 800 px PDF images of the 3861.

Run from the repository root. Arguments are the pdfimages -j directory
(prefix "img"), earlier GLB, optional current GLB and optional destination
for outlines. CSV goes to stdout. Every loose part gets its own scale.
"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.optimize import least_squares

import fork_projection as fork
from assembly import MODEL
from barrel_edge import unit
from chrono_bridge import axis, solids
from pinion_profile import star, tips
from power_path import radii, teeth
from train_fit import AXES, FIXINGS, PLATE, SCREWS, affine

PRINT = {
    19: (35, "2c7b05155adea143ae4999692a68948ef06859579733a63aa34d8fe266b36151"),
    27: (44, "2985136a3364ed38aec0b7a23b4b38be27f67094202516ce101a2e97374efcea"),
    33: (50, "677e7b045b8e4aaf0f9c106ead9018da47da064541873b8b1f1c1e7bc5d9c45e"),
    45: (62, "2a8d594ef1c1803aff022327772bc464d729aa4ef2af85e3cfc9674137c04282"),
}


def sample(gray, xy):
    return ndimage.map_coordinates(
        gray.astype(float), np.moveaxis(xy, -1, 0)[::-1], order=1
    )


def raster(gray, triangles):
    target = Image.new("1", gray.shape[::-1])
    draw = ImageDraw.Draw(target)
    for tri in np.rint(triangles).astype(int).reshape(-1, 6).tolist():
        draw.polygon(tri, fill=1)
    return np.asarray(target)


def staff(scene, gray, emit):
    # The shaft ends establish length. The wheel silhouette normal to
    # that line supplies an independent radial scale. Report widths
    # at interior stations, away from the wheel and hand shoulder.
    for name, heart, start, end, seed, stations in [
        (
            "runner",
            "heart",
            [338, 124],
            [651, 211],
            (382, 145),
            (0.42, 0.53, 0.62, 0.68, 0.75, 0.80, 0.89, 0.93),
        ),
        (
            "counter",
            "minuteHeart",
            [145, 133],
            [347, 349],
            (180, 166),
            (0.44, 0.51, 0.57, 0.63, 0.70, 0.76, 0.86, 0.93),
        ),
    ]:
        labels, _ = ndimage.label(gray < 200)
        which = labels[seed[::-1]]
        assert which
        coords = np.argwhere(labels == which)[:, ::-1]
        u = np.subtract(end, start)
        length = np.linalg.norm(u)
        u = u / length
        v = np.array([u[1], -u[0]])
        parts = list(solids(scene, name)) + list(solids(scene, heart))
        mesh = trimesh.util.concatenate(parts)
        xy = axis(scene, name)
        scale = (np.ptp(coords @ v) + 1) / (2 * radii(mesh, xy).max())
        lo, hi = mesh.bounds[:, 2]
        c = min(1, length / scale / (hi - lo))
        x, y, z = mesh.vertices.T
        at = start + scale * (
            ((hi - z) * c + (x - xy[0]) * np.sqrt(1 - c * c))[:, None] * u
            + (y - xy[1])[:, None] * v
        )
        mask = raster(gray, at[mesh.faces])
        for frac in stations:
            points = (
                start + frac * length * u + np.arange(-39, 39.01, 0.05)[:, None] * v
            )
            pic = sample(gray, points)
            plane = hi - frac * (hi - lo)
            sec = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, plane])
            predicted = np.ptp(sec[:, :, 1]) * scale
            for cut in (115, 150, 180, 210):
                visible = np.flatnonzero(pic < cut)
                width = 0.05 * (np.ptp(visible) + 1)
                emit(name, "width at fraction", frac, cut, width, predicted)
        yield mask


def basis(deg):
    return unit(np.array([deg, deg + 90]))


def rim(gray, guess, cut):
    # Hold out the central strip containing the pinion and projecting
    # shaft. Fit robustly to the rim. Use the 93rd percentile for tips.
    d = unit(np.arange(0, 360, 0.2))
    r = np.arange(0.84, 1.141, 0.002)
    lines = (
        guess[:2] + (d * guess[2:4] @ basis(guess[4]))[:, None, :] * r[None, :, None]
    )
    ink = sample(gray, lines) < cut
    keep = (abs(d[:, 0]) > 0.32) & (ink.mean(1) > 0.10) & ~ink[:, -1]
    points = lines[np.arange(len(lines)), len(r) - 1 - np.argmax(ink[:, ::-1], axis=1)][
        keep
    ]

    def residual(p):
        return np.linalg.norm((points - p[:2]) @ basis(p[4]).T / p[2:4], axis=1) - 1

    p = least_squares(residual, guess, loss="soft_l1", f_scale=0.015).x
    p[2:4] *= 1 + np.percentile(residual(p), 93)
    return p


def train(scene, gray, emit):
    # Freeze roll on the earlier web spokes, outside the shaft corridor.
    for name, count, guess, roll, cuts in (
        (
            "center",
            80,
            [503, 114, 124, 26, 41],
            52,
            [-152, -130, -110, -90, -70, -52, -44, -38],
        ),
        (
            "fourth",
            60,
            [575, 349, 97, 40, 55],
            38,
            [-86, -74, -65, -53, 54, 60, 72, 85, 99, 113],
        ),
    ):
        wheel = teeth(scene, name, count)
        z = wheel.bounds[:, 2].mean()
        radius = radii(wheel, np.zeros(2)).max()
        mesh = trimesh.util.concatenate(list(solids(scene, name)))
        points = mesh.vertices - np.r_[axis(scene, name), z]
        for cut in (150, 185, 220):
            p = rim(gray, guess, cut)
            scale = p[2] / radius
            q = p[3] / p[2]
            q -= 0.5 * wheel.extents[2] * np.sqrt(1 - q * q) / radius
            camera = np.vstack(
                [
                    basis(roll).T @ np.diag([scale, q * scale]),
                    [0, -scale * np.sqrt(1 - q * q)],
                ]
            ) @ basis(p[4])
            mask = raster(gray, (points @ camera + p[:2])[mesh.faces])
            observed = gray < cut
            widths = []
            for image in (observed, mask):
                t = np.arange(-35, 35, 0.1)
                xy = p[:2] + np.column_stack(
                    (np.tile(t, len(cuts)), -np.repeat(cuts, len(t)))
                ) @ basis(p[4])
                sampling = sample(image, xy).reshape(len(cuts), len(t)) > 0.5
                widths.append(
                    [np.ptp(t[row]) + 0.1 if np.any(row) else 0 for row in sampling]
                )
            for place, a, b in zip(cuts, *widths):
                emit(name, "width at pixel", place, cut, a, b)
            if name == "center":
                y, x = np.indices(gray.shape)
                transverse, dist = (
                    (np.dstack([x, y]) - p[:2]) @ basis(p[4]).T
                ).transpose(2, 0, 1)
                shaft = (abs(transverse) < 34) & (dist > 27) & (dist < 182)
                emit(
                    name,
                    "shaft IoU",
                    0,
                    cut,
                    1,
                    fork.score(observed & shaft, mask & shaft),
                )
            if cut == 185:
                yield mask


def escapement(scene, gray, emit):
    # Orthographic camera at the known handedness. Use the eight
    # outermost corners, holding out the pinion face and the arms.
    s = np.array(gray.shape[::-1]) / [1080, 747]
    observed = (star + 0.5) * s - 0.5
    pin = ((tips + 0.5) * s - 0.5).mean(0)
    (long,) = solids(scene, "escape", contact="long")
    (pinion,) = solids(scene, "escape", contact="escapePinion")
    xy = axis(scene, "escape")
    r = radii(long, xy)
    d = long.vertices[r > r.max() - 1e-6, :2] - xy
    a = np.angle(np.exp(8j * np.arctan2(d[:, 1], d[:, 0])).mean()) / 8
    marks = unit(np.rad2deg(a) + np.arange(8) * 45) * r.max()
    cam = affine(marks[::-1], observed)
    _, scale, v = np.linalg.svd(cam[:2])
    shift = v[1] * np.sqrt(scale[0] ** 2 - scale[1] ** 2)
    if shift[1] > 0:
        shift *= -1
    z = long.bounds[:, 2].mean()
    mesh = trimesh.util.concatenate(list(solids(scene, "escape")))
    points = mesh.vertices - np.r_[xy, z]
    y, x = np.indices(gray.shape)
    local = (np.dstack([x, y]) - cam[2]) @ np.linalg.inv(cam[:2])
    r0 = np.linalg.norm(local, axis=2) / r.max()
    arms = (r0 > 0.65) & (r0 < 1.1)
    for sign in (-1, 0, 1):
        projection = points @ np.vstack([cam[:2], sign * shift]) + cam[2]
        mask = raster(gray, projection[mesh.faces])
        center = cam[2] + sign * shift * (pinion.bounds[1, 2] - z)
        emit("escape", "pinion miss", sign, 0, 0, np.linalg.norm(center - pin))
        for level in (150, 185, 220):
            emit(
                "escape",
                "arm IoU",
                sign,
                level,
                1,
                fork.score((gray < level) & arms, mask & arms),
            )
        if sign == 1:
            yield mask

    anchors, pieces = fork.geometry(scene)
    obs = fork.regions(gray.shape)[0]
    camera, offset = fork.camera(anchors, obs)
    for sign in (-1, 0, 1):
        mask, _ = fork.project(pieces, camera, offset, sign, gray.shape)
        for cutoff in (175, 195, 215):
            pic = ndimage.binary_fill_holes(fork.measure(gray <= cutoff))
            emit("fork", "outline IoU", sign, cutoff, 1, fork.score(pic, mask))
            delta = fork.metrics(pic)[0] - fork.metrics(mask)[0]
            emit("fork", "free end miss", sign, cutoff, 0, np.linalg.norm(delta))
        if sign == 0:
            yield mask


def reverse(scene, gray, emit):
    marks = {
        item["title"]: [item["x"], item["y"]]
        for edge in scene.graph.transforms.edge_data.values()
        for item in edge.get("metadata", {}).get("fittings", [])
    }
    controls = np.array([axis(scene, n) for n in AXES] + [marks[k] for k in SCREWS])
    px = np.array(PLATE[45][:7] + FIXINGS[45]) * 800 / 1080
    camera = affine(controls, px)
    scale = np.linalg.svd(camera[:2], compute_uv=False).mean()
    for name, p in zip(AXES[1:6], px[1:6]):
        r = np.arange(2, 21, 0.1)
        rays = p + unit(np.arange(360))[:, None, :] * r[None, :, None]
        trace = np.median(sample(gray, rays), axis=0)
        center = axis(scene, name)
        (part,) = [
            m
            for m in solids(scene, "dialPlate", "ruby")
            if np.linalg.norm(m.bounds.mean(0)[:2] - center) < 0.01
        ]
        radius = radii(part, center).max()
        for cut in (105, 125, 145):
            emit(name, "setting radius", 0, cut, r[trace < cut].max(), radius * scale)
        # Center the projected boundary on the measured setting. Only
        # the local size is tested, independent of pivot registration.
        yield raster(
            gray, ((part.vertices[:, :2] - center) @ camera[:2] + p)[part.faces]
        )


def main():
    source, before = map(Path, sys.argv[1:3])
    files = [before, Path(sys.argv[3]) if len(sys.argv) > 3 else MODEL]
    scenes = [trimesh.load_scene(file, process=False) for file in files]
    writer = csv.writer(sys.stdout)
    writer.writerow(
        [
            "view",
            "group",
            "feature",
            "station_or_sign",
            "gray",
            "photo_or_ideal",
            "before",
            "after",
        ]
    )
    for i, run in ((19, staff), (27, escapement), (33, train), (45, reverse)):
        n, digest = PRINT[i]
        path = source / f"img-{n:03}.jpg"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected print object at {path}")
        photo = Image.open(path).convert("RGB")
        gray = np.asarray(photo.convert("L"))
        result = {}
        for state, scene in zip(("before", "after"), scenes):

            def emit(name, feature, station, cut, observed, predicted):
                key = (name, feature, station, cut)
                row = result.setdefault(key, [observed])
                assert abs(row[0] - observed) < 1e-5
                row.append(predicted)

            rgb = np.array(photo)
            for mask in run(scene, gray, emit):
                rgb[ndimage.binary_dilation(mask) ^ mask] = [231, 38, 12]
            if len(sys.argv) > 4:
                out = Path(sys.argv[4])
                out.mkdir(exist_ok=True, parents=True)
                Image.fromarray(rgb).save(out / f"dtk-{i}-{state}.png")
        for key, row in result.items():
            assert len(row) == 3
            writer.writerow([i, *key, *np.round(row, 5)])


if __name__ == "__main__":
    main()
