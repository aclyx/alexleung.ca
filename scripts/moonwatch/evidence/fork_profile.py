"""Compare the detached 3861 fork with the held-out ends in DTK 27.

Run from the repo root. The offline camera maps the fork-pivot-to-escape
frame to pixels in the 800 x 553 PDF image. Fit on six arcs of the web,
excluding the guard, horns, staff and jewels. See FORK-AUDIT.md.
"""

import argparse
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from fork_projection import geometry
from fork_service import section

WEB = np.array([[21.38060, -60.91093], [-51.29604, -18.06117]])
ENDS = ("hornRight", "hornLeft", "guard")


def project(scene):
    _, pieces = geometry(scene)
    u = scene.graph["balance"][0][:2, 3] - scene.graph["fork"][0][:2, 3]
    e = scene.graph["escape"][0][:2, 3] - scene.graph["fork"][0][:2, 3]
    d = u @ np.array([e, [-e[1], e[0]]]).T @ WEB
    d /= np.linalg.norm(d)
    local = np.array([d, [-d[1], d[0]]]).T
    return {
        name: (x @ WEB @ local)[faces] for name, x, _, faces in pieces if name in ENDS
    }


def profile(meshes):
    r, l, g = [meshes[name] for name in ENDS]
    assert all(len(t) > 0 for t in (r, l, g))

    def tip(t):
        x = t[:, :, 0].max()
        v = section(t, 0, x - 0.5)
        return x, (v.min() + v.max()) / 2

    a, b = tip(r), tip(l)
    mid = (a[0] + b[0]) / 2
    width = section(l, 0, mid - 5).max() - section(r, 0, mid - 5).min()
    return np.array([b[1] - a[1], width, tip(g)[0] - mid, a[0] - b[0]])


def check(values):
    separation, width, lead, asymmetry = values
    # Native raster bands with one to two pixels for edge choice, the
    # rolled edge and foreshortening. This fixes one camera for regression.
    assert 34.5 < separation < 39.5 and 39.0 < width < 46, values
    # Foreshortening skews otherwise symmetric tips in this camera.
    # The fitted transform gives a 4.6 px offset at this span.
    assert 17.1 < lead < 21.6 and 3.5 < asymmetry < 5.5, values


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--model", type=Path, default=MODEL)
    meshes = project(trimesh.load_scene(args.parse_args().model, process=False))
    result = profile(meshes)
    print("Tip spacing, width 5 px behind, guard lead, axial difference (px)", result)
    check(result)
    for key in ENDS:
        broken = meshes[key].copy()
        broken[:, :, 0] -= 4
        try:
            check(profile({**meshes, key: broken}))
        except AssertionError:
            print("Rejected displaced", key)
        else:
            raise AssertionError(key)
