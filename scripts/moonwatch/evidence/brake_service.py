"""Measure the lower link and upper lever in two 3861 service sequences.

Run from the checkout with the DTK survey directory and second service
frame directory. There are two sources. Consecutive frames are repeats.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, binary_fill_holes, gaussian_filter, label
from scipy.spatial import cKDTree

stills, frames = map(Path, sys.argv[1:])
manifest = json.loads(Path(__file__).with_name("verified-sources.json").read_text())


def read(i):
    f = stills / f"{i}.jpg" if i < 100 else frames / f"frame-{i}.png"
    digest = hashlib.sha256(f.read_bytes()).hexdigest()
    if i < 100:
        assert digest == manifest[str(i)]["sha256"]
    return np.array(Image.open(f).convert("RGB"), float).mean(2), digest


def vector(z):
    return np.stack([np.real(z), np.imag(z)], axis=-1)


def outline(photo, n, central, threshold):
    regions, _ = label(photo < threshold)
    mask = binary_fill_holes(
        regions == regions[int(central.imag), int(central.real + 30)]
    )
    assert 13000 < mask.sum() < 18500, (n, threshold, mask.sum())
    y, x = np.where(mask & ~binary_erosion(mask))
    return x + 1j * y


def edge_tree(frame):
    img = gaussian_filter(frame, 1)
    gx, gy = np.gradient(img)
    rows, cols = np.where(np.hypot(gx, gy) > 20)
    return cKDTree(np.c_[cols, rows])


# Use only the two hole centres (or the pivot and stud on the top face)
# to place each silhouette. Score the outline in the original film pixels.
views = [
    ("yoke", 136, 393 + 319j, 498 + 392j),
    ("yoke", 138, 489 + 323j, 596 + 395j),
    ("yoke", 140, 636 + 111j, 738 + 183j),
    ("lever", 11, 443 + 268j, 531 + 236j),
    ("lever", 12, 457 + 251j, 549 + 232j),
    ("lever", 119, 200 + 250j, 294 + 291j),
    ("lever", 122, 396 + 178j, 490 + 219j),
    ("lever", 130, 462 + 211j, 575 + 219j),
    ("lever", 134, 488 + 264j, 562 + 334j),
]
tip = {136: 357 + 225j, 138: 454 + 232j, 140: 601 + 22j}
src, _ = read(13)
out = csv.writer(sys.stdout)
out.writerow(
    [
        "part",
        "frame",
        "threshold",
        "face",
        "pivot_x",
        "pivot_y",
        "stud_x",
        "stud_y",
        "outline_samples",
        "median_px",
        "p90_px",
        "within_4px",
        "hook_x",
        "hook_y",
        "pick_x",
        "pick_y",
        "hook_error_px",
        "sha256",
    ]
)
for part, i, p, q in views:
    img, digest = read(i)
    tree = edge_tree(img)
    a, b, h = (
        (311 + 507.2j, 422.5 + 534.5j, 253 + 435j)
        if part == "yoke"
        else (385 + 390j, 492 + 413j, 515 + 553j)
    )
    for threshold in [185, 205, 220]:
        rel = (outline(src, part, a, threshold) - a) / (b - a)
        for name, f in [("direct", lambda z: z), ("mirror", np.conj)]:
            z = p + f(rel) * (q - p)
            # Exclude any contour outside the frame or under the player overlay.
            valid = (
                (z.real > 1)
                & (z.imag > 1)
                & (z.real < img.shape[1] - 1)
                & (z.imag < img.shape[0] - 1)
            )
            if i >= 100:
                valid &= ~((z.imag >= 400) & (z.imag < 446) & (z.real < 464))
            dst = tree.query(vector(z[valid]))[0]
            hook = p + f((h - a) / (b - a)) * (q - p)
            check = (
                [*vector(tip[i]), round(abs(hook - tip[i]), 3)]
                if i in tip
                else [""] * 3
            )
            out.writerow(
                [
                    part,
                    i,
                    threshold,
                    name,
                    *vector(p),
                    *vector(q),
                    len(dst),
                    *np.round(
                        [
                            np.median(dst),
                            np.percentile(dst, 90),
                            np.mean(dst <= 4),
                            *vector(hook),
                        ],
                        3,
                    ),
                    *check,
                    digest,
                ]
            )
