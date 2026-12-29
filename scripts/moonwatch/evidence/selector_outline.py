"""Check loose 081 and 082 profiles. Optional --photo is DTK 43, img-060.jpg.

Run with the dependencies of chrono_bridge.py. Outlines refer to the loose
pieces. The spring's *loaded* shape and motion are checked separately by
keyless_contact.py. The uncalibrated photo does not establish preload.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh

from chrono_bridge import MODEL, axis, solids


def section(mesh, pivot, level):
    """Cut the exported blank on a line parallel to X, including bevels."""
    pieces = trimesh.intersections.mesh_plane(mesh, [0, 1, 0], [0, pivot[1] + level, 0])
    return pieces[:, :, 0].ravel() - pivot[0]


def length(xy):
    return np.linalg.norm(np.diff(xy, axis=0), axis=1).sum()


def ratio(mesh, pivot):
    # Follow each midline from where the two legs become straight.
    # Keep the small round contact pad out of the strip measurement.
    lengths = []
    for side in (1, -1):
        x, y = (mesh.vertices[:, :2] - pivot).T
        end = y[side * x > 0.5].min()
        line = []
        for level in np.linspace(-0.01, end + 0.01, 49):
            hits = section(mesh, pivot, level)
            arm = hits[hits * side > 0]
            line.append([(min(arm) + max(arm)) / 2, level])
            assert 0.132 < np.ptp(arm) < 0.154
        lengths.append(length(line))
    return lengths[0] / lengths[1]


def image_fit(mesh, pivot, path):
    from PIL import Image
    from scipy import ndimage
    from scipy.spatial import cKDTree
    import shapely

    assert sha256(path.read_bytes()).hexdigest() == (
        "d3812c6b6aca53a543669639e550b42decb272bcdfe500d540752fb952ff9207"
    )
    grey = np.asarray(Image.open(path).convert("L"), float)
    # Local coordinates of the eye and rounded tongue. The complete
    # shoulder and both sides of the blade are held out of registration.
    points = np.array([[570, 113], [422, 358]])
    tri = shapely.polygons(mesh.triangles[:, :, :2] - pivot)
    outside = shapely.union_all(tri[shapely.area(tri) > 1e-10], grid_size=1e-5)
    blank = shapely.Polygon(outside.exterior)
    y, x = np.indices(grey.shape)
    values = []
    for flattening in (0.85, 0.90, 0.95):
        photo = points[:, 0] + 1j * points[:, 1] / flattening
        scale = (photo[1] - photo[0]) / (0.58 - 7.42j)
        model = (x + 1j * y / flattening - photo[0]) / scale
        p = shapely.contains_xy(blank, model.real, model.imag)
        edge = np.column_stack(np.where(p ^ ndimage.binary_erosion(p)))
        for cutoff in (206, 219, 229):
            labels, _ = ndimage.label(grey < cutoff)
            t = ndimage.binary_fill_holes(labels == labels[222, 494])
            ref = np.column_stack(np.where(t ^ ndimage.binary_erosion(t)))
            err = np.r_[cKDTree(edge).query(ref)[0], cKDTree(ref).query(edge)[0]]
            overlap = (t & p).sum() / (t | p).sum()
            values.append([overlap, np.quantile(err, 0.90), max(err)])
    values = np.array(values)
    print("081 outside IoU / P90 / maximum px")
    print("Nominal", values[4], "min", values.min(0), "max", values.max(0))
    assert min(values[:, 0]) > 0.88 and max(values[:, 1]) < 4.5
    # Manual tangent, bend and tip marks on the unloaded strip.
    short = length([[447, 26], [377, 53], [312, 60]])
    long = length([[470, 45], [462, 60], [390, 113], [337, 198]])
    print("082 free strip, short / long", short / long)


def check(path, photo=None):
    scene = trimesh.load_scene(path, process=False)
    (blade,) = [m for m in solids(scene, "yoke") if m.extents[1] > 6]
    pivot = axis(scene, "yoke")
    # Return the installed blade to the loose DTK 43 fixture about its eye.
    # Keep the shoulder, flanks and tongue out of this fixed rotation.
    blade.apply_transform(trimesh.transformations.rotation_matrix(
        0.060, [0, 0, 1], [*pivot, 0]
    ))
    if photo:
        image_fit(blade, pivot, photo)
    # Tangential sections in loose-part coordinates, independent of all
    # generator controls. Catch a reflected notch or a shortened toe.
    for y, lo, hi in [
        (-1.6, -0.08, 0.85),
        (-2.4, 0.12, 1.00),
        (-3.2, -0.12, 1.13),
        (-3.85, 0.08, 1.30),
        (-4.9, 0.22, 0.69),
        (-6.18, 0.18, 0.91),
        (-7.45, 0.28, 0.88),
    ]:
        x = section(blade, pivot, y)
        print("081 section", y, min(x), max(x))
        assert abs(min(x) - lo) < 0.065 and abs(max(x) - hi) < 0.065
    assert 7.68 < pivot[1] - blade.bounds[0, 1] < 7.80
    (strip,) = [m for m in solids(scene, "yokeSpring") if m.extents[1] > 3]
    r = ratio(strip, axis(scene, "yokeSpring"))
    print("082 loaded strip, short / long", r)
    assert 0.68 < r < 0.72


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--photo", type=Path)
    args = parser.parse_args()
    check(args.model, args.photo)
