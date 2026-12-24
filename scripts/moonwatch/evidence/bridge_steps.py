"""Register the stepped underside in DTK 30. Pass the photo folder and output directory.

Pick the visible curved step, not the through-hole below it. Measure
deviations in the image plane by scanning the actual exported mesh
normal to each nominal ray. This checks a fit to one face, not depth.
"""

import csv
import sys
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from balance_layers import sample
from barrel_edge import read, verts
from bridge_service import AXES, project
from bridge_under import CENTRES

# Leave breaks where the spring, holes or the neighbouring recess obscure the edge.
MARKS = {
    "arbor wall": [
        (269, 215),
        (278, 176),
        (305, 130),
        (342, 107),
        (375, 96),
        (405, 99),
    ],
    "arbor seat": [(356, 201), (380, 176), (405, 201), (380, 224)],
    "fourth wall": [
        (493, 174),
        (518, 155),
        (544, 148),
        (570, 148),
        (619, 156),
        (648, 155),
        (674, 161),
        (697, 174),
        (717, 199),
        (738, 231),
        (754, 256),
    ],
    "fourth seat": [(615, 234), (636, 212), (660, 233), (638, 256)],
}


def main(folder, out):
    read(30, folder)
    design = np.c_[[AXES[k] for k in CENTRES], np.ones(5)]
    fit = np.linalg.lstsq(design, list(CENTRES.values()), rcond=None)[0]
    inv = np.linalg.inv(np.c_[fit, [0, 0, 1]])
    scene = trimesh.load_scene(MODEL, process=False)
    triangles = np.concatenate([m.triangles for m in verts(scene, "bridge")])
    with (out / "bridge-steps.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            ["step", "x", "y", "photo_r", "mesh_r", "signed_px", "before_z", "after_z"]
        )
        for label, picks in MARKS.items():
            axis = np.array(AXES[label.split()[0]])
            xy = project(inv, picks) - axis
            radii = np.linalg.norm(xy, axis=1)
            unit = xy / radii[:, None]
            # Project through both sides of each boundary. Pixels without
            # a land on both sides (e.g. a drilled hole) remain unscored.
            offsets = np.arange(-0.95, 0.951, 0.005)
            points = axis + unit[:, None, :] * (
                radii[:, None, None] + offsets[None, :, None]
            )
            z = sample(triangles, points.reshape(-1, 2))[0].reshape(len(xy), -1)
            floor, step = (1.238, 1.046) if label.endswith("wall") else (1.298, 1.238)
            for pt, r, d, heights in zip(picks, radii, unit, z, strict=True):
                ok = np.flatnonzero(
                    np.isclose(heights[:-10], floor, atol=0.001)
                    & np.isclose(heights[10:], step, atol=0.001)
                )
                row = [label, *pt, round(r, 4)]
                if len(ok):
                    j = ok[len(ok) // 2]
                    delta = offsets[j + 5]
                    row.extend(
                        np.round(
                            [
                                r + delta,
                                delta * np.linalg.norm(d @ fit[:2]),
                                heights[j],
                                heights[j + 10],
                            ],
                            4,
                        )
                    )
                else:
                    row.extend([""] * 4)
                w.writerow(row)


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
