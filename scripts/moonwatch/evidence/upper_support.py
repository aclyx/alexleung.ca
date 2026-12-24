"""Test the working height of the 3861 drive rim against nearby observations.

Run upper_support.py DTK_DIRECTORY VIDEO_DIRECTORY REFERENCE_PNG.
S and I are withheld from both registrations. D and P determine scale and roll.
The second fit uses rim ellipticity to test sensitivity to foreshortening.
"""

import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chronograph_rims import fit, polar, project
from PIL import Image
from well_registration import SEATS, read_seats

# Rim seed x,y,mean radius,ellipticity terms. Then coupling pivot,
# intermediate ruby and small bridge screw. Video times are player seconds.
MARKS = {
    0: ([243, 416, 86, 1, 0], 169 + 517j, 240 + 520j, 154 + 600j),
    21: ([366, 524, 99, 2, 0], 367 + 673j, 435 + 618j, 418 + 756j),
    23: ([362, 517, 99, 2, 0], 371 + 670j, 437 + 612j, 427 + 751j),
    25: ([364, 509, 98, 2, 0], 363 + 658j, None, None),
    346: ([214, 49, 119, 6, 0], 171 + 222j, 268 + 190j, 201 + 329j),
    348: ([244, 75, 111, 7, 0], 201 + 239j, 291 + 208j, 230 + 340j),
    354: ([204, 95, 118, 7, 0], 172 + 270j, 264 + 229j, 211 + 380j),
}
SOURCES = {
    0: "da7ee4ca5e28b3043207214bef94c61041559dcfce5bbdebf81e2f686cf48136",
    346: "fcb3c296bf5197184cc125f355e7969e4d57a4911a2f9d8470ea1e1bd8b04880",
    348: "6a0ff851a14c4b7eca72e0bc3e3825a51ee54e92fc870e0f20a682be55d9c9e9",
    354: "f6fd8fddb40ba1bfb58b2acb88b6785d21dcccec92a264dde81aaa00ee5c81b4",
}
# Keep the camera controls frozen to v41 and read the test jewel from the build. Rim and ruby lie at z 2.56–2.656 and
# 2.39–2.51. The pivot datum is the upper mouth, not the lower hole.
DRIVE = 6.777
PIVOT = 9.72255362608827 + 3.487540513863352j

# Keep the v42 proposal for comparison with both v41 and the live model.
CANDIDATE = 10.19 + 6.5991778426j
SCREW = 10.0173148688 + 6.5991778426j
TIP = 3.03968


def rim(image, initial, threshold):
    t = np.arange(3600) * np.pi / 1800
    pts = project(t, initial)
    r = np.arange(-9, 12, 0.2)
    z = pts[:, None] + np.exp(1j * t)[:, None] * r
    red, green, blue = polar(image, z)
    gold = (red - blue > threshold) & (red > 120) & (green - blue > 10)
    inside = (z.imag.min(axis=1) > 2) & (z.real.min(axis=1) > 2)
    # Sample the first sustained break. The last gold pixel can come
    # from another wheel visible under the rim, especially in the still.
    stop = (~gold[:, :-4]) & (~gold[:, 2:-2]) & (~gold[:, 4:])
    m = inside & gold[:, :5].all(axis=1) & stop.any(axis=1)
    tips = r[stop.argmax(axis=1)]
    picked = []
    for k in range(0, len(t), 90):
        ix = k + np.flatnonzero(m[k : k + 90])
        if len(ix) > 21:
            j = ix[np.argsort(tips[ix])[int(0.93 * len(ix))]]
            picked.append(pts[j] + tips[j] * np.exp(1j * t[j]))
    if len(picked) < 14:
        raise ValueError("Rim coverage too small")
    return fit(np.array(picked), initial), len(picked)


def test(i, im, jewel, actual):
    initial, pivot, ruby, screw = MARKS[i]
    for threshold in [22, 30, 38, 46]:
        (x, y, r, h, b), n = rim(im, initial, threshold)
        for method in ["flat", "ellipse"]:
            e = complex(h, b) / r if method == "ellipse" else 0

            def unwarp(z, e=e):
                return (z - e * z.conjugate()) / (1 - abs(e) ** 2)

            d = complex(x, y)
            ratio = unwarp(pivot - d) / (PIVOT - DRIVE).conjugate()

            def check(val, m, ratio=ratio, d=d, e=e):
                if val is None:
                    return [""] * 5
                z = ratio * (m - DRIVE).conjugate()
                delta = d + z + e * z.conjugate() - val
                q = DRIVE + (unwarp(val - d) / ratio).conjugate()
                return [delta.real, delta.imag, abs(delta), q.real, q.imag]

            row = [
                i,
                method,
                threshold,
                n,
                x,
                y,
                r,
                h,
                b,
                r / abs(ratio),
                100 * (TIP * abs(ratio) / r - 1),
                *check(screw, SCREW),
                *check(ruby, jewel),
                check(screw, CANDIDATE)[2],
                check(screw, actual)[2],
            ]
            yield [
                round(z, 4) if isinstance(z, (float, np.floating)) else z for z in row
            ]


def main(dtk, video, reference):
    index = json.loads(Path(__file__).with_name("verified-sources.json").read_text())
    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "source",
            "method",
            "threshold",
            "sectors",
            "x",
            "y",
            "mean_r",
            "ellipse_h",
            "ellipse_b",
            "radius_estimate",
            "radius_error_pct",
            *[
                k + "_" + s
                for k in ["screw", "ruby"]
                for s in ["dx_px", "dy_px", "miss_px", "x", "y"]
            ],
            "proposed_screw_miss_px",
            "current_screw_miss_px",
        ]
    )
    model = Path("public/assets/moonwatch/movement.glb")
    scene = trimesh.load_scene(model, process=False)
    actual = complex(*read_seats(model)[SEATS["small_support"]])
    jewel = complex(*scene.graph["intermediate"][0][:2, 3])
    for i in MARKS:
        f = (
            reference
            if i == 0
            else dtk / f"{i}.jpg"
            if i < 100
            else video / f"frame-{i}.png"
        )
        digest = SOURCES[i] if i in SOURCES else index[str(i)]["sha256"]
        if sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(f.name)
        out.writerows(
            test(i, np.asarray(Image.open(f).convert("RGB"), float), jewel, actual)
        )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
