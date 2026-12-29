"""Revisit the fourth/intermediate fit on the loaded model, with three axes held out.

Run from root. Optional argument is the directory from pdfimages -j PRINT.pdf DIR/img.
The four plate stages and the additional wheel images all show ONE service.
Reuses annotated points at source scale, reads the PDF's 800 px rims separately.
"""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image

from assembly import MODEL
from bank_registration import affine
from bridge_service import homography, project
from power_path import axis, radii, teeth
from support_service import FIXINGS, PLATE
from train_stack import loose, pinion
from train_wheels import EXTRA, RIMS, profile, rectify, unit, widths
from well_registration import movement_nodes

AXES = ("center", "third", "fourth", "intermediate", "escape", "fork", "balance")
SCREWS = (
    "Train bridge screw",
    "Lower escapement bridge screw",
    "Upper escapement bridge screw",
    "Train bridge rim screw",
    "Inner bridge screw",
    "Outer ledge fixing",
)
PRINT = {
    25: (41, "e53f36279768a7d4b53393bff5465b8363edade6a9abf653e7fb65efaf302151"),
    27: (44, "2985136a3364ed38aec0b7a23b4b38be27f67094202516ce101a2e97374efcea"),
    31: (48, "f30b5972ed975b0cbf0b003cbde6705141ea3b857772b43069032799fafbc3f3"),
}
# Historical optical bands, model scale only. Do not interpret as tolerances.
LOW, HIGH = np.array([2.67, 2.83]), np.array([2.73, 2.92])


def norm(x):
    return np.linalg.norm(x, axis=-1)


def plate_fit(scene):
    marks = {
        f["title"]: [f["x"], f["y"]]
        for node in movement_nodes(MODEL)
        for f in node.get("extras", {}).get("fittings", [])
    }
    xy = np.array([axis(scene, n) for n in AXES] + [marks[k] for k in SCREWS])
    spans = norm(np.diff(xy[2:5], axis=0))
    tips = np.array(
        [
            radii(teeth(scene, n, count), np.zeros(2)).max()
            for n, count in [("fourth", 60), ("intermediate", 78)]
        ]
    )
    mates = np.array(
        [
            radii(teeth(scene, n, count), np.zeros(2)).max()
            for n, count in [("intermediate", 16), ("escape", 13)]
        ]
    )
    scale = tips / spans
    limit = (HIGH / scale).sum()
    print("wheel tips", tips, "driven tips", mates, "spans", spans)
    print("rim-only minimum disconnect", spans - HIGH - mates)
    print("fixed endpoints", norm(xy[2] - xy[4]), "maximum joined reach", limit)
    keep = np.r_[0:2, 5:13]
    results = []
    for view in (34, 36, 45, 46):
        px = np.array(PLATE[view][:7] + FIXINGS[view]) * (800 / 1080)
        for omit in (-1, *keep):
            k = keep[keep != omit]
            cameras = [
                np.column_stack((affine(xy[k], px[k]), [0, 0, 1])),
                homography(xy[k], px[k]),
            ]
            for name, cam in zip(("affine", "projective"), cameras):
                error = norm(project(cam, xy[2:5]) - px[2:5])
                held = project(np.linalg.inv(cam), px[2:5])
                # Scale matched wheel AND pinion on each new span. Keep
                # count ratios and relative tooth profiles unchanged.
                inferred = norm(np.diff(held, axis=0)) * scale
                results.append(inferred)
                if omit == -1:
                    print(
                        view,
                        name,
                        "miss px",
                        error.round(2),
                        "joint tips",
                        inferred.round(4),
                    )
    assert len(results) == 88 and np.isfinite(results).all()
    hits = np.all((results >= LOW) & (results <= HIGH), axis=1)
    print("both inside historical bands", hits.sum(), "of", len(results))
    print("joint 10th/50th/90th", np.percentile(results, [10, 50, 90], axis=0))


def native_rims(directory):
    s = 800 / 1080
    for name, spec in {**RIMS, "detached": EXTRA["detached"]}.items():
        view, count, x, y, a, b, arcs = spec
        number, digest = PRINT[view]
        path = directory / f"img-{number:03}.jpg"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Different print object at {path}")
        image = Image.open(path).convert("RGB")
        gray = np.asarray(image.convert("L"), dtype=float)
        spec = (view, count, x * s, y * s, a * s, b * s, arcs)
        tips, fractions = [], []
        for threshold in (13, 18, 23):
            center, basis, rays, gaps, inner = profile(image, spec, threshold)
            assert rays > 100 and gaps > 20, (name, rays, gaps)
            fractions.append([inner[1], *widths(image, center, basis)])
            if view == 27:
                if threshold == 18:
                    # Match revision 54's rim definition. At contrast
                    # threshold 0 the PDF merges two points (9 of 10).
                    rim = np.linalg.svd(basis, compute_uv=False)[0]
                    for level in range(1, 6):
                        _, marks = loose(image, level)
                        _, axes, error = pinion((marks + 0.5) * s - 0.5, 16)
                        print(
                            "DTK 27 steel threshold, major radii px, ratio, held-out RMS px",
                            level,
                            np.round([axes[0], rim, axes[0] / rim, error], 5),
                        )
                continue  # detached scale unknown
            origin = np.array([547, 381] if view == 31 else [543, 388]) * s
            for edge in (175, 205, 225):
                cam, n = rectify(gray, origin, edge, scale=s)
                assert n > 150, (view, n)
                projected = cam(center + unit(np.arange(360)) @ basis)
                tips.append(np.median(norm(projected - projected.mean(0))) * 13.48)
        print(
            name,
            "inner rim, half spoke, hub",
            np.median(fractions, axis=0).round(3),
            "conditional tip range",
            np.round([min(tips), max(tips)], 4) if tips else "unscaled",
        )


if __name__ == "__main__":
    plate_fit(trimesh.load_scene(MODEL, process=False))
    if len(sys.argv) > 1:
        native_rims(Path(sys.argv[1]))
