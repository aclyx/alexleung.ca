"""Pallet bridge registration and leave-one-out test of the underside cuts.

Run with the DTK directory, service frame directory and an output directory.
Use the loose and installed photos for the two pivot directions. Reserve
the three frames of the other watch for checking the directions.
"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from arch_service import TARGET
from assembly import MODEL
from barrel_edge import read
from bridge_photos import source
from bridge_under import ARCS, CENTRES, bridge_axes
from PIL import Image
from scipy.optimize import least_squares
from well_registration import SEATS, live_axes, read_seats

# The two screws, two round apertures and slot set each camera.
# The last two picks are the escape jewel and lever jewel.
PICKS = {
    23: [
        [581, 546],
        [679, 741],
        [559, 691],
        [576, 658],
        [617, 731],
        [551, 639],
        [600, 689],
    ],
    24: [
        [742, 232],
        [245, 386],
        [404, 149],
        [477, 189],
        [301, 252],
        [533, 147],
        [400, 234],
    ],
    350: [
        [426, 133],
        [477, 375],
        [353, 285],
        [382, 254],
        [406, 341],
        [360, 224],
        [400, 293],
    ],
    352: [
        [450, 68],
        [503, 319],
        [379, 227],
        [410, 194],
        [435, 283],
        [384, 164],
        [426, 235],
    ],
    354: [TARGET[i] for i in [0, 1, 4, 5, 6, 2, 3]],
}
FRAMES = {
    350: "6b5840c0653cdb122d7ec23b39a84a9920e0cc014ec0100c145a25edf8ebf1fe",
    352: "1533ea3c66e4203bcb66fbea1edbfbe0dc902f095ce1b6fb4412878ccf45ff3e",
}
PRIOR = np.array([[4.76750628, 6.33791194], [4.82381983, 8.65785764]])


def jewels(out):
    seats = read_seats(MODEL)
    axes = live_axes(MODEL)
    keys = ["escape", "fork"]
    # Fit in the original local bridge frame. Remove only the common
    # mounting rotation of the entire bridge about the balance. Keep the
    # earlier independent jewel targets and angle rounding unchanged.
    origin = np.array(axes["balance"])
    a = np.deg2rad(5)
    c, s = np.cos(a), np.sin(a)

    def unmount(xy):
        return origin + (np.asarray(xy) - origin) @ [[c, s], [-s, c]]

    controls = np.array(
        [
            unmount(seats[SEATS["inner"]]),
            unmount(seats[SEATS["outer"]]),
            [5.751101, 8.055648],
            [4.710022, 7.574785],
            [5.2342435, 9.954747],
        ]
    )
    design = np.c_[controls, np.ones(5)]
    live = unmount([axes[k] for k in keys])
    span = np.linalg.norm(live[0] - live[1])
    fitted = []
    with (out / "pallet-fit51.csv").open("w") as f:
        log = csv.writer(f)
        log.writerow(
            [
                "source",
                "role",
                "pivot",
                "photo_x",
                "photo_y",
                "v50_x",
                "v50_y",
                "v51_x",
                "v51_y",
                "v50_error",
                "v51_error",
                "control_rms",
                "observed_span",
                "exported_span",
                "major_scale",
                "minor_scale",
            ]
        )
        for i, points in PICKS.items():
            xy = np.asarray(points, float)
            mat = np.linalg.lstsq(design, xy[:5], rcond=None)[0]
            scale = np.linalg.svd(mat[:2], compute_uv=False)
            image = (xy[5:] - mat[2]) @ np.linalg.inv(mat[:2])
            if i < 100:
                fitted.append(image)
            rms = np.sqrt(np.mean(np.sum((design @ mat - xy[:5]) ** 2, axis=1)))
            for j, key in enumerate(keys):
                old = PRIOR[j] @ mat[:2] + mat[2]
                new = live[j] @ mat[:2] + mat[2]
                obs = xy[5 + j]
                values = [
                    *obs,
                    *old,
                    *new,
                    np.linalg.norm(old - obs),
                    np.linalg.norm(new - obs),
                    rms,
                    np.linalg.norm(image[0] - image[1]),
                    span,
                    *scale,
                ]
                log.writerow(
                    [i, "fit" if i < 100 else "check", key, *np.round(values, 5)]
                )
    raw = np.array([[4.8527471, 6.540376], [4.7281236, 8.8576557]]) - origin
    delta = np.mean(fitted, axis=0) - origin
    rotation = np.arctan2(*delta.T[::-1]) - np.arctan2(*raw.T[::-1])
    c, s = np.cos(rotation.round(3)), np.sin(rotation.round(3))
    expected = (
        origin
        + np.array([c * raw[:, 0] - s * raw[:, 1], s * raw[:, 0] + c * raw[:, 1]]).T
    )
    np.testing.assert_allclose(live, expected, atol=1e-6)
    print("Pivot corrections from revision 49, radians", rotation)


def pockets(out):
    scene = trimesh.load_scene(MODEL, process=False)
    centers = bridge_axes(scene)
    design = np.c_[list(centers.values()), np.ones(5)]
    camera = np.linalg.lstsq(design, np.array(list(CENTRES.values())), rcond=None)[0]
    with (out / "pocket-fit51.csv").open("w") as f:
        log = csv.writer(f)
        log.writerow(
            [
                "pocket",
                "photo_x",
                "photo_y",
                "fitted_x",
                "fitted_y",
                "radius",
                "fit_error",
                "held_out_error",
                "limit",
            ]
        )
        for key, picks in ARCS.items():
            pts = (np.array(picks) - camera[2]) @ np.linalg.inv(camera[:2])
            guess = [*centers[key], 4.37 if key == "center" else 1.54]
            limit = 0.07 if key == "center" else 0.13

            def residual(x, pts=pts):
                return np.linalg.norm(pts - x[:2], axis=1) - x[2]

            all_pts = least_squares(residual, guess)
            held = []
            for j, pt in enumerate(picks):
                other = least_squares(
                    residual, guess, args=(np.delete(pts, j, axis=0),)
                )
                held.append(residual(other.x)[j])
                log.writerow(
                    [
                        key,
                        *pt,
                        *np.round([*all_pts.x, all_pts.fun[j], held[-1], limit], 6),
                    ]
                )
            print(
                key,
                "fit",
                all_pts.x,
                "max absolute held-out error",
                max(map(abs, held)),
            )


def colour_check(photos, out):
    """Check the hand-picked pivots against the visible ruby colour."""
    with (out / "pallet-colour51.csv").open("w") as f:
        log = csv.writer(f)
        log.writerow(
            [
                "source",
                "pivot",
                "threshold",
                "pixels",
                "centroid_x",
                "centroid_y",
                "pick_x",
                "pick_y",
                "offset_px",
            ]
        )
        for i, radius in [(23, 16), (24, 36)]:
            rgb = np.asarray(Image.open(photos / f"{i}.jpg").convert("RGB"), float)
            y, x = np.indices(rgb.shape[:2])
            for key, (a, b) in zip(["escape", "fork"], PICKS[i][-2:], strict=True):
                disk = np.hypot(x - a, y - b) < radius
                for threshold in [8, 16, 24, 32]:
                    take = disk & (rgb[:, :, 0] - rgb[:, :, 1] > threshold)
                    u, v = x[take].mean(), y[take].mean()
                    log.writerow(
                        [
                            i,
                            key,
                            threshold,
                            take.sum(),
                            *np.round([u, v, a, b, np.hypot(u - a, v - b)], 5),
                        ]
                    )


if __name__ == "__main__":
    photos, frames, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True)
    for i in (23, 24, 30):
        read(i, photos)
    source(frames, 354)
    for i, digest in FRAMES.items():
        if sha256((frames / f"frame-{i}.png").read_bytes()).hexdigest() != digest:
            raise ValueError(f"Expected frame {i}")
    colour_check(photos, out)
    jewels(out)
    pockets(out)
