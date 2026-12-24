"""Check DTK 271/272 targets in the 584 by 475 crop against physical layers.
Run from the repo root with numbered DTK originals, a verified source manifest
and optionally a directory containing the public player captures ref-271.png
and ref-272.png. The stored transforms keep replay independent of video access.
"""

import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path

import fcl
import numpy as np
import trimesh
from PIL import Image
from scipy.ndimage import binary_erosion, binary_fill_holes, label, map_coordinates
from scipy.optimize import least_squares


def read(path):
    return np.array(Image.open(path).convert("L")).astype(float)


def src(i):
    file = Path(sys.argv[1]) / f"{i}.jpg"
    assert hashlib.sha256(file.read_bytes()).hexdigest() == manifest[str(i)]["sha256"]
    return read(file)


def registration(ref, screen):
    # Fit on a disjoint part of the photograph. Mask the lower right
    # rectangle containing the hammer, slide and broad empty aperture.
    yy, xx = np.mgrid[15:443:2, 173:631:2]
    keep = (yy < 248) | (xx < 318)
    q = screen[yy, xx][keep]
    x = xx[keep]
    y = yy[keep]

    def error(p):
        dx, dy, sx, sy = p
        return map_coordinates(ref, [(y - dy) / sy, (x - dx) / sx], order=1) - q

    res = least_squares(error, [119, -0.3, 0.5243, 0.5243], loss="soft_l1", f_scale=3)
    return res.x


def inverse(pts, t):
    return ((np.array(pts) + [130, 0]) * [805 / 844, 453 / 475] - 0.5 - t[:2]) / t[2:]


def edge(mask, x, y):
    ids, _ = label(mask)
    assert ids[y, x]
    b = binary_fill_holes(ids == ids[y, x])
    yy, xx = np.where(b & (~binary_erosion(b)))
    return np.array([xx, yy]).T


def fit(a, b, t):
    return (
        np.c_[t, np.ones(len(t))]
        @ np.linalg.lstsq(np.c_[a, np.ones(len(a))], b, rcond=None)[0]
    )


def transfer(name, src, dst, pick):
    d = fit(src, dst, pick[None, :])[0]
    rms = np.sqrt(np.mean(np.sum((fit(src, dst, src) - dst) ** 2, axis=1)))
    errors = []
    for keep in combinations(range(len(src)), len(src) - 2):
        q = fit(src[list(keep)], dst[list(keep)], pick[None, :])[0]
        errors.append(np.linalg.norm((q - point) * player))
    gap = np.linalg.norm((d - point) * player)
    print(name, *[f"{n:.3f}" for n in [*d, rms, gap, min(errors), max(errors)]])
    return gap


manifest = json.loads(Path(sys.argv[2]).read_text())
for i in (0, 2, 37, 39, 40, 42):
    src(i)
photo = src(39)
reg = np.array(
    [
        [119.17345642, -0.25644538, 0.52483801, 0.52442477],
        [119.17403909, -0.25614746, 0.52483703, 0.52442393],
    ]
)
if len(sys.argv) > 3:
    frames = [read(Path(sys.argv[3]) / f"ref-{i}.png") for i in [271, 272]]
    for j, image in enumerate(frames):
        assert image.shape == (453, 805)
        np.testing.assert_allclose(registration(photo, image), reg[j], atol=1e-4)
    print(
        "Mean grayscale change between frames",
        round(abs(frames[0] - frames[1]).mean(), 4),
    )
else:
    print("Using the saved player-to-DTK transfer")
player = reg[0, 2:] * [844 / 805, 475 / 453]
point = inverse([[295, 347]], reg[0])[0]
print(
    "Mark 16 in DTK 39",
    point.round(2),
    "brightness",
    photo[round(point[1]), round(point[0])],
)
assert photo[round(point[1]), round(point[0])] > 225

# Nine centers. Columns correspond to DTK 0, 2, 37 and 39 followed
# by Bilibili @520s and @516s, each in a 898 x 505 player image.
anchors = np.array(
    [
        [[445, 582], [457, 583], [446, 581], [426, 569], [345, 149], [350, 219]],
        [[690, 667], [700, 662], [697, 686], [675, 686], [336, 248], [328, 310]],
        [[867, 343], [866, 333], [899, 357], [905, 370], [486, 294], [455, 376]],
        [[777, 583], [781, 575], [790, 602], [778, 609], [377, 276], [359, 343]],
        [[758, 355], [758, 348], [786, 360], [789, 367], [469, 253], [446, 335]],
        [[900, 491], [903, 482], [927, 515], [922, 533], [427, 321], [399, 389]],
        [[623, 353], [625, 346], [644, 350], [645, 349], [457, 198], [444, 283]],
        [[711, 418], [715, 412], [734, 428], [731, 431], [438, 241], [420, 318]],
        [[774, 257], [772, 254], [808, 265], [816, 275], [513, 251], [487, 340]],
    ]
).transpose(1, 0, 2)
print("Target x39 y39 rms39_px player_px drop_two_min drop_two_max")
for num, idx, pt in [
    (0, 0, [539, 609]),
    (2, 1, [550, 607]),
    (37, 2, [543, 614]),
    (520, 4, [344, 186]),
    (516, 5, [344, 254]),
]:
    gap = transfer(f"ruby-{num}", anchors[idx], anchors[3], np.array(pt))
    assert gap > 12

# DTK 42 has no hammer or hour wheel masking the through-opening.
x, y = np.array(
    [
        [[358, 300], [357, 296]],
        [[401, 393], [402, 389]],
        [[293, 410], [292, 407]],
        [[202, 462], [204, 464]],
        [[263, 567], [264, 564]],
        [[430, 758], [440, 758]],
        [[812, 672], [823, 667]],
        [[720, 753], [733, 746]],
        [[673, 781], [686, 778]],
        [[641, 355], [645, 349]],
        [[725, 439], [732, 430]],
        [[724, 505], [732, 494]],
        [[538, 409], [541, 404]],
        [[596, 194], [595, 188]],
        [[814, 281], [816, 275]],
    ]
).transpose(1, 0, 2)
for cutoff in [215, 225, 235]:
    rim = edge(src(42) > cutoff, 539, 630)
    center = rim.mean(axis=0)
    assert transfer(f"aperture-{cutoff}", x, y, center) < 4

picks = np.array([[390, 359], [413, 344], [451, 402], [431, 417]])
features = inverse(picks, reg[1])
axis = features[2:].mean(axis=0) - features[:2].mean(axis=0)
axis /= np.linalg.norm(axis)
print("Mark 17 in DTK 39", features[2].round(2))
for threshold in [60, 66, 72]:
    outline = edge(photo < threshold, 775, 680)
    dist = np.min(np.linalg.norm((outline - features[2]) * player, axis=1))
    extension = ((outline - features[2]) * player) @ axis
    print(
        "dark boundary threshold",
        threshold,
        "edge distance and remaining length in player px",
        round(dist, 3),
        round(extension.max(), 3),
    )
    assert dist < 3.5 and extension.max() > 7
scene = trimesh.load_scene("public/assets/moonwatch/movement.glb", process=False)


def mesh(k):
    return trimesh.util.concatenate(
        [
            scene.geometry[scene.graph[n][1]].copy().apply_transform(scene.graph[n][0])
            for n in scene.graph.nodes_geometry
            if scene.graph.transforms.parents[n] == k
        ]
    )


def obj(m):
    bv = fcl.BVHModel()
    bv.beginModel(len(m.faces), len(m.vertices))
    bv.addSubModel(m.vertices, m.faces)
    bv.endModel()
    return fcl.CollisionObject(bv)


s = mesh("hourSlide")
a = obj(s)
o = scene.graph["hourSlide"][0][:2, 3]
v = o / np.linalg.norm(o)
L = np.array([-v[1], v[0]])
angle = np.arctan2(93, -63) - np.pi / 2
scale = np.hypot(93, 63) / 6.777
t = np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]]) * (-1)
p = s.vertices[:, :2] @ t * scale + [293, 220]
idx = np.argmin(np.linalg.norm(p - [451, 402], axis=1))
diff = (np.array([451, 402]) - p[idx]) @ t.T / scale
print(
    "projection",
    p[idx],
    np.linalg.norm(diff) * scale,
    "shift",
    diff,
    "axial",
    diff @ v,
    "normal",
    diff @ L,
    "mm scale",
    scale,
)
assert abs(np.linalg.norm(diff) * scale - 20.85898) < 1e-4
# The above correction is relative to the authored pin seat. Keep that
# historical projection and test the same proposed shifts at full press.
# Here both the rod and the heel must seat against the folded slide.
rod = obj(mesh("lowerPusherRod"))
plate = obj(mesh("dialPlate"))
cover = obj(mesh("settingBridge"))
hammer = obj(mesh("hourHammer"))
for state, travel in [("bind", 0.0), ("pressed", 1.19)]:
    rod.setTranslation(np.r_[-travel * v, 0.0])
    for trial, shift in [
        ("control", np.zeros(2)),
        ("lateral", L * (diff @ L)),
        ("translated", diff),
    ]:
        a.setTranslation(np.r_[shift - travel * v, 0.0])
        gaps = [
            fcl.distance(a, body, fcl.DistanceRequest(), fcl.DistanceResult())
            for body in (rod, plate, cover, hammer)
        ]
        clearance, plate_gap, cover_gap, heel_gap = gaps
        hits_cover = bool(
            fcl.collide(a, cover, fcl.CollisionRequest(), fcl.CollisionResult())
        )
        print(state, trial, "rod, plate, setting cover, heel", np.round(gaps, 6))
        # The current dial plate clears the shifted slide. The setting
        # cover is the obstructing surface in both negative controls.
        assert plate_gap > 0.048
        if trial == "control":
            assert 0.006 < clearance < 0.008
            assert not hits_cover and 0.011 < cover_gap < 0.013
            if state == "pressed":
                assert 0.0059 < heel_gap < 0.0062
        else:
            assert hits_cover and clearance > 0.7
            if state == "pressed":
                assert heel_gap > 0.22

# In the unlocked service view the arm has already moved. Compare the
# direction from its bearing to the tip of the pin, independent of scale.
body = mesh("hourHammer")
pivot = scene.graph["hourHammer"][0][:2, 3]
pin = body.vertices[(body.vertices[:, 2] < -3.09) & (body.vertices[:, 0] > -4), :2]
vector = (pin.max(axis=0) + pin.min(axis=0)) / 2 - pivot
observed = np.arctan2(532 - 686, 550 - 675)
for label_angle, opening in [("unlocked", 0), ("ready", 0.33)]:
    c, s = np.cos(opening), np.sin(opening)
    direction = vector @ np.array([[c, s], [-s, c]]) @ t
    miss = np.rad2deg(np.arctan2(direction[1], direction[0]) - observed)
    print(label_angle, "pin direction difference in degrees", round(miss, 3))
