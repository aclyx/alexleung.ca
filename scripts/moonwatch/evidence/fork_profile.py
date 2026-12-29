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
from chrono_bridge import axis, solids
from fork_projection import geometry
from fork_service import section

WEB = np.array([[21.38060, -60.91093], [-51.29604, -18.06117]])
ENDS = ("hornRight", "hornLeft", "guard")


def project(scene, *, complete=False):
    _, pieces = geometry(scene)
    u = axis(scene, "balance") - axis(scene, "fork")
    e = axis(scene, "escape") - axis(scene, "fork")
    d = u @ np.array([e, [-e[1], e[0]]]).T @ WEB
    d /= np.linalg.norm(d)
    local = np.array([d, [-d[1], d[0]]]).T
    triangles = [(name, (x @ WEB @ local)[faces]) for name, x, _, faces in pieces]
    ends = {name: t for name, t in triangles if name in ENDS}
    if complete:
        return ends, np.concatenate([t for _, t in triangles])
    return ends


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


def check_opening(meshes, full):
    """Measure the negative space as well as the four external landmarks."""
    right, left, guard = [meshes[k] for k in ENDS]
    tip = guard[:, :, 0].max()
    # At gray 175 both limbs are resolved on DTK 27. Their common
    # offset (~2 px) varies with depth. Compare spans in the guard frame.
    # Follow the two inclined lips separately. The affine camera
    # staggers the ends, so reference each cut to its own tip.
    for sign, arm in [(-1, right), (1, left)]:
        front = arm[:, :, 0].max()
        cuts = [sign * section(arm, 0, front - d) for d in (1, 2, 3, 4)]
        inner = np.array([c.min() for c in cuts])
        # In the photo the mean slope is ~1.5 px/px. The rounded
        # corners and shear change the slope near the two extremities.
        print("Inner lip", sign, np.round(inner, 2))
        assert np.all(np.diff(inner) < -0.45), inner
        assert 2.6 < inner[0] - inner[-1] < 8, inner
    widths = []
    for back in range(27, 33):
        r, l, g = [section(t, 0, tip - back) for t in (right, left, guard)]
        assert all(len(cut) for cut in (r, l, g)), back
        assert r.max() < g.min() and l.min() > g.max(), back
        widths.append([r.max(), l.min(), np.ptp(g)])
    walls = np.array(widths)
    np.testing.assert_allclose(walls[:, 1] - walls[:, 0], 18.2, atol=2)
    np.testing.assert_allclose(walls[:, 2], 12.2, atol=1.5)
    # Both inner edges are nearly parallel over these six stations.
    assert np.ptp(walls[:, :2], axis=0).max() < 0.8, walls
    # Follow two lines between steel and gold all the way in. Include
    # the untagged shoulder and support. A bridge across the slot must fail.
    for across in (-7, 7):
        cut = section(full, 1, across)
        assert len(cut)
        depth = tip - cut.max()
        print("Clear slot at", across, "px extends", round(depth, 3), "px")
        assert 33.5 < depth < 38.5, (across, depth)
    print(
        "Opening and guard widths",
        np.round(walls[:, 1] - walls[:, 0], 3),
        np.round(walls[:, 2], 3),
    )


def check_pin(scene):
    # In the fitted plane the DTK 22 outer gradients are 8.55–8.60 px
    # apart. Pin height and the choice of edges limit this inference.
    origin = axis(scene, "roller")
    direction = axis(scene, "fork") - origin
    direction /= np.linalg.norm(direction)
    (pin,) = solids(scene, "roller", "ruby", "pin")
    basis = np.array([direction, [-direction[1], direction[0]]]).T
    uv = (pin.vertices[:, :2] - origin) @ basis
    # Sample the projecting blade clear of its circular mounting post.
    for pos in (0.78, 0.84, 0.90):
        edges = section(uv[pin.faces], 0, pos)
        np.testing.assert_allclose(
            [edges.min(), edges.max()], [-0.125, 0.125], atol=0.005
        )
    # Model regression. The tessellated cap moved less than 0.00005 mm.
    reach = uv[:, 0].max()
    assert abs(reach - 1.02093) < 0.0002, reach
    print("Roller pin width and reach", np.ptp(uv[:, 1]), reach)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--model", type=Path, default=MODEL)
    scene = trimesh.load_scene(args.parse_args().model, process=False)
    meshes, full = project(scene, complete=True)
    result = profile(meshes)
    print("Tip spacing, width 5 px behind, guard lead, axial difference (px)", result)
    check(result)
    check_opening(meshes, full)
    check_pin(scene)
    # A little extra steel on either side can close the U and still
    # pass every test of the tip positions, spread and outer width.
    end = meshes["guard"][:, :, 0].max()
    for sign in (-1, 1):
        fill = [[end - 29, sign * 6], [end - 25, sign * 10], [end - 33, sign * 10]]
        try:
            check_opening(meshes, np.concatenate([full, [fill]]))
        except AssertionError:
            print("Rejected blocked slot on side", sign)
        else:
            raise AssertionError(sign)
    for key in ENDS:
        broken = meshes[key].copy()
        broken[:, :, 0] -= 4
        try:
            check(profile({**meshes, key: broken}))
        except AssertionError:
            print("Rejected displaced", key)
        else:
            raise AssertionError(key)
