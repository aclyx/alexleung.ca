"""Check axial insertion and diametral clearance through the crown stroke.
The socket and stud represent the outside and inside envelopes of an
inferred buried joint. There are no thread flanks or estimated loads.
"""

import csv
import json
import subprocess
import sys

import numpy as np
import trimesh
from assembly import MODEL, POSES
from selector import local_points


def run():
    scene = trimesh.load_scene(MODEL, process=False)
    cap = local_points(scene, "crown")
    stud = local_points(scene, "stem")
    # Recover both surfaces from the actual meshes, independently of
    # their source radii. Exclude the decorative crown and stem journal.
    cap = cap[cap[:, 0] > 3.8]
    stud = stud[stud[:, 0] < 8.03]
    cap_r = np.linalg.norm(cap[:, 1:], axis=1)
    stud_r = np.linalg.norm(stud[:, 1:], axis=1)
    cavity = cap[(cap_r < 0.38) & (cap_r > 0.20)]
    assert len(cavity) > 24, "No crown socket"
    a = stud[:, 0].min()
    b = cap[:, 0].max()
    assert b > a, f"Stem misses the crown by {a - b:.6f}"
    assert np.any(cap_r > 0.40) and np.any(stud_r > 0.40), "Missing sleeve shoulder"
    floor = cap[(cap[:, 0] < a) & (cap_r > 0.4), 0].max()
    shoulder = stud[stud_r > 0.40, 0].min()
    shaft_r = stud_r.max()
    spigot = stud[stud[:, 0] < b]
    pin_r = stud_r[stud[:, 0] < b].max()
    assert 0.410 < shaft_r < 0.460, "Recheck the exposed stem in DTK 31, 34, 36"
    assert len(spigot) > 24 and len(stud[stud[:, 0] > b]) > 24
    assert (
        0.49 < b - a < 0.53
        and 0.005 < a - floor < 0.015
        and 0.004 < shoulder - b < 0.016
    )
    # Minimum inscribed radius across the steel socket. Chord sag is
    # significant at this scale. Retain the facet correction.
    points = cavity[
        np.abs(
            np.linalg.norm(cavity[:, 1:], axis=1)
            - np.linalg.norm(cavity[:, 1:], axis=1).min()
        )
        < 1e-5
    ]
    angles = np.sort(np.arctan2(points[:, 1], points[:, 2]))
    gap = (
        np.linalg.norm(cavity[:, 1:], axis=1).min()
        * np.cos(np.diff(np.r_[angles, angles[0] + 2 * np.pi]).max() / 2)
        - pin_r
    )
    assert 0.005 < gap < 0.012, (gap, pin_r)
    controls = json.loads(subprocess.check_output(["node", POSES]))["controls"]
    assert len(controls) == 360
    w = csv.writer(sys.stdout)
    w.writerow(
        [
            "pose",
            "axial_insertion",
            "end_gap",
            "shoulder_gap",
            "min_radial_gap",
            "shank_radius",
        ]
    )
    for name, state in controls.items():
        assert state["axial"]["crown"] == state["axial"]["stem"]
        assert state["translation"]["crown"] == state["translation"]["stem"]
        w.writerow([name, *np.round([b - a, a - floor, shoulder - b, gap, shaft_r], 6)])


if __name__ == "__main__":
    run()
