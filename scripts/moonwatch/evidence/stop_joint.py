"""Re-register the stop on the plate, then separately on the local stem.

Run at the repository root with the dependencies of keyless_registration.py.
The 800 px DTK marks are from KEYLESS-AUDIT.md. Frame picks and the bend
are independent readings of the native images embedded in the 2026 audit.
The hinge and the two DTK axial spacings informed the model. The Bilibili
controls never set a model dimension. See KEYLESS-REVIEW.md.
"""

import argparse
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from bridge_service import homography, project
from keyless_contact import groove_surfaces, pieces
from keyless_registration import fit
from plate_candidates import pts31, pts46
from plate_registration import CONTROLS
from shapely.geometry import MultiPoint, Polygon
from support_service import FIXINGS, PLATE
from well_registration import read_seats

# Stem line, bearing and tooth picks along it, groove pick and stop post.
STEM = {
    31: ((596, 135), (698, 55), -97.28, -0.15, -28.23, (615, 206)),
    34: ((606, 148), (714, 69), -96.76, 1.20, -27.50, (621, 218)),
}
# DTK 34 original at 1080 px. Two points either side of the stem,
# two holes above, two below and three more below when unobstructed.
CHANNEL = np.array(
    [
        [712, 276],
        [880, 222],
        [728, 169],
        [759, 118],
        [790, 390],
        [844, 356],
        [904, 374],
        [861, 397],
        [818, 437],
    ]
)
# Service seconds, channel controls in order, then two held-out points.
# 146 installed post/neck, 172 possible bore/neck, 332 post/free horn.
FRAMES = {
    146: (
        [(520, 359), (625, 398), (575, 316), (613, 305), (509, 439), (548, 445)],
        [(571, 415), (579, 360)],
    ),
    172: (
        [(390, 311), (597, 396), (503, 226), (581, 208), (362, 475), (438, 485)],
        [(486, 429), (507, 315)],
    ),
    332: (
        [
            (353, 226),
            (531, 183),
            (380, 124),
            (420, 75),
            (423, 339),
            (478, 309),
            (541, 330),
            (494, 349),
            (448, 371),
        ],
        [(477.5, 250.5), (435, 202)],
    ),
}
SCALE = 800 / 1080
# The bright line at the bend and the rounded shadow below it.
OUTLINE = Polygon(
    [(625, 388), (643, 396), (633, 409), (627, 412), (619, 408), (616, 401)]
)


def cameras(source, target, sign):
    yield "similarity", fit(source, target, sign)
    mat = np.linalg.lstsq(np.c_[source, np.ones(len(source))], target, rcond=None)[0]
    yield "affine", lambda xy: np.c_[xy[:, :2], np.ones(len(xy))] @ mat
    if sign == 1:
        yield "projective", lambda xy: project(homography(source, target), xy)


def check_frames(along, predicted, failures):
    for sec, (marks, check_points) in FRAMES.items():
        source = np.array(marks)
        target = CHANNEL[: len(source)]
        picks = np.array(check_points)
        if sec != 332:
            # A second estimate directly on the player frame. The far end
            # of the stem and the exposed bearing define the shaft line.
            far = [793, 370] if sec == 146 else [881, 345]
            raw = far - source[0]
            print(
                sec, "raw separation", (picks[1] - picks[0]) @ raw / np.linalg.norm(raw)
            )

        def transfer(camera, picks=picks, sec=sec):
            a, b = camera(picks)
            return (np.linalg.norm(b - a) if sec == 332 else (b - a) @ along) * SCALE

        # Omit each fixed landmark in turn. Six controls alone allow a
        # projective camera to extrapolate well outside the local scale.
        sensitivity = {}
        for i in range(len(source)):
            keep = np.arange(len(source)) != i
            for kind, camera in cameras(source[keep], target[keep], 1):
                sensitivity.setdefault(kind, []).append(transfer(camera))
        for kind, camera in cameras(source, target, 1):
            rms = np.sqrt(np.mean(np.sum((camera(source) - target) ** 2, axis=1)))
            distance = transfer(camera)
            values = sensitivity[kind]
            print(
                sec,
                kind,
                "RMS (1080 px), held distance and omission range (800 px)",
                np.round([rms, distance, min(values), max(values)], 3),
            )
            if sec != 332 and abs(distance - predicted) >= 1.5:
                failures.append(f"{sec}s {kind} transfer")


def current_controls(scene, path):
    fixed = CONTROLS.copy()
    axes = ["center", "third", "fourth", "intermediate", "escape", "fork", "balance"]
    fixed[:7] = [scene.graph[name][0][:2, 3] for name in axes]
    seats = read_seats(path)
    fixed[7:10] = [
        seats[name]
        for name in (
            "Train bridge screw",
            "Lower escapement bridge screw",
            "Upper escapement bridge screw",
        )
    ]
    return fixed


def check_extrapolation(fixed, plate, markers, point, number):
    """Page 25 counterexample. Omit all screws, then only the nearby screw."""
    # The seven train axes lie to the right of the stop in model space.
    # A sheared camera can fit their cluster while missing the stem side.
    screw = 11  # inner train bridge fixing, (-8.45, 4.695)
    for kind, camera in cameras(fixed[:7], plate[:7], -1):
        post, tip = camera(markers[:2]) * SCALE
        errors = [
            np.linalg.norm(post - point),
            np.linalg.norm((camera(fixed)[screw] - plate[screw]) * SCALE),
        ]
        if number == 34:
            errors.append(np.linalg.norm(tip - [463, 299]))
        print(
            number,
            "seven axes",
            kind,
            "post, screw, available tip",
            np.round(errors, 3),
        )
    for kind in ("similarity", "affine"):
        errors = []
        for i in range(len(fixed)):
            keep = np.arange(len(fixed)) != i
            camera = dict(cameras(fixed[keep], plate[keep], -1))[kind]
            predicted = camera(markers)[0] * SCALE
            errors.append(np.linalg.norm(predicted - point))
            if i == screw:
                delta = (camera(fixed)[screw] - plate[screw]) * SCALE
                print(number, kind, "withheld screw", np.linalg.norm(delta).round(3))
        print(
            number,
            kind,
            "post omitting one control",
            np.round([min(errors), max(errors)], 3),
        )


def check(path):
    scene = trimesh.load_scene(path, process=False)

    def axis(name):
        return scene.graph[name][0][:3, 3]

    post = axis("balanceStop")[:2]
    (tip,) = [m for m in pieces(scene, "balanceStop") if m.bounds[1, 2] > 1]
    tip.merge_vertices()
    assert tip.is_volume and len(tip.split()) == 1
    top = tip.vertices[tip.vertices[:, 2] > 1.65, :2]
    bend = tip.vertices[tip.vertices[:, 2] < -0.9079, :2]
    markers = np.array(
        [
            post,
            tip.bounds.mean(axis=0)[:2],
            (top.min(axis=0) + top.max(axis=0)) / 2,
            (bend.min(axis=0) + bend.max(axis=0)) / 2,
        ]
    )
    fixed = current_controls(scene, path)
    wind, setting, _ = groove_surfaces(pieces(scene, "slidingPinion"))
    groove = (wind.bounds[1, 0] + setting.bounds[0, 0]) / 2
    pinion = np.vstack([m.vertices for m in pieces(scene, "windingPinion")])
    teeth = pinion[
        np.linalg.norm(pinion[:, 1:] - axis("windingPinion")[1:], axis=1) > 1, 0
    ]
    span = axis("settingGear")[0] - (teeth.min() + teeth.max()) / 2
    separation = post[0] - groove
    failures = []
    for n, (start, end, bearing, leaf, neck, point) in STEM.items():
        along = np.subtract(end, start) / np.linalg.norm(np.subtract(end, start))
        scale = (leaf - bearing) / span
        observed = neck - np.subtract(point, start) @ along
        predicted = separation * scale
        print(
            n,
            "spacing observed, model, residual",
            observed,
            predicted,
            predicted - observed,
        )
        if abs(predicted - observed) >= 1:
            failures.append(f"DTK {n} axial spacing")
        if n == 34:
            check_frames(along, predicted, failures)
        plate = (
            np.array(PLATE[34][:7] + FIXINGS[34])
            if n == 34
            else project(homography(pts46[4:], pts31[4:]), PLATE[46][:7] + FIXINGS[46])
        )
        check_extrapolation(fixed, plate, markers, point, n)
        for label, controls in (("frozen", CONTROLS), ("current", fixed)):
            for kind, camera in cameras(controls, plate, -1):
                uv = camera(markers) * SCALE
                post_error = np.linalg.norm(uv[0] - point)
                print(n, label, kind, "post", round(post_error, 3))
                if kind == "similarity" and post_error >= 3:
                    failures.append(f"DTK {n} {label} post")
                if n != 34:
                    continue
                errors = np.linalg.norm(
                    uv[1:] - [[463, 299], [463, 299], np.array([635, 391]) * SCALE],
                    axis=1,
                )
                hull = MultiPoint(camera(tip.vertices)).convex_hull
                overlap = OUTLINE.intersection(hull).area / OUTLINE.union(hull).area
                print(
                    "  bounds centre, high face, bend",
                    errors.round(3),
                    "hull IoU",
                    round(overlap, 3),
                )
                if kind == "similarity" and (
                    errors[0] >= 8 or errors[2] >= 2 or overlap < 0.30
                ):
                    failures.append(f"DTK 34 {label} folded outline")
    assert not failures, failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", type=Path, default=MODEL)
    check(parser.parse_args().model)
