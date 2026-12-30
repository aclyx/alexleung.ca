"""Check the exported 3861 springs, switching cam journals and catch-side screw.

Run at repository root. Optional --photos accepts the DTK PDF JPEG directory.
--before adds a second GLB for comparison. No source pictures are required
for the mesh checks. Distances are model mm and native image pixels.
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, POSES, axis, body, distance, solids
from PIL import Image, ImageDraw
from scipy.ndimage import binary_erosion, binary_fill_holes, label
from scipy.spatial import ConvexHull, cKDTree
from scipy.spatial import distance as spatial
from yoke_leaf import REAR_LEAVES, leaf_shapes

# A free leaf has a different bend. Use the mounting eye and approximate
# working end to normalize span. The intervening contours are left out.
# DTK number, PDF JPEG index, center, end, handedness, interior point.
LEAVES = {
    "clutchSpring": (8, 22, (348, 354), (554, 333), 1, (350, 335)),
    "camJumper": (13, 28, (86, 176), (297, 43), -1, (70, 156)),
    "hammerSpring": (10, 24, (204, 346), (399, 78), -1, (210, 300)),
}
# Two operating guides and the screw that stays after the catch lifts.
GUIDES = {
    7: ((469, 132), (598, 136), (541, 75)),
    11: ((456, 127), (591, 125), (524, 67)),
    12: ((474, 130), (607, 144), (550, 78)),
    14: ((470, 126), (603, 132), (545, 67)),
    18: ((449, 118), (581, 109), (514, 50)),
    21: ((449, 124), (580, 118), (517, 56)),
    23: ((432, 115), (567, 103), (495, 45)),
    29: ((445, 95), (549, 98), (498, 53)),
}


def center(mesh):
    return mesh.bounds.mean(axis=0)[:2]


def band(scene, name, z0, z1):
    (item,) = (
        m
        for m in solids(scene, name, "steel")
        if np.allclose(m.bounds[:, 2], [z0, z1], atol=2e-6, rtol=0)
    )
    return item


def close_mesh(mesh, euler):
    # Weld only normal seams. Reject missing hole walls or separated islands.
    m = mesh.copy()
    m.merge_vertices(digits_vertex=5, merge_norm=True)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    assert m.is_volume and m.euler_number == euler and m.body_count == 1


def similarity(a, b, p, q, sign=-1):
    # Complex division gives an oriented uniform scale about the first point.
    v = np.subtract(b, a) * [sign, 1]
    factor = complex(*np.subtract(q, p)) / complex(*v)
    matrix = np.array([[factor.real, factor.imag], [-factor.imag, factor.real]])
    return lambda xy: (xy - a) * [sign, 1] @ matrix + p


def supports(scene, check):
    pivot = axis(scene, "cam")
    assert np.linalg.norm(pivot - axis(scene, "camPivot")) < 1e-6
    shaft = band(scene, "camPivot", 2.321, 3.082)
    bearing = band(scene, "camPivot", 2.301, 2.343)
    assert np.linalg.norm(center(shaft) - pivot) < 2e-5

    def radius(mesh):
        return np.linalg.norm(mesh.vertices[:, :2] - pivot, axis=1)

    for name, z, euler in (("lower", (2.35, 2.81), -4), ("upper", (2.82, 3.06), 0)):
        plate = band(scene, "cam", *z)
        r = radius(plate)
        # Through-wall section, accounting for chordal error between vertices.
        lines = trimesh.intersections.mesh_plane(plate, [0, 0, 1], [0, 0, np.mean(z)])
        wall = lines[:, :, :2].reshape(-1, 2) - pivot
        wall = wall[np.linalg.norm(wall, axis=1) < r.min() + 0.025]
        angles = np.sort(np.arctan2(wall[:, 1], wall[:, 0]))
        gap = distance(body(shaft), body(plate))
        print(f"{name} cam bore diameter {2*r.min():.4f}, journal gap {gap:.5f}")
        if check:
            close_mesh(plate, euler)
            assert len(angles) >= 120
            assert np.diff(angles, append=angles[0] + 2 * np.pi).max() < 0.055
            for face in z:
                assert r[np.abs(plate.vertices[:, 2] - face) < 1e-6].min() > 0.62
            assert 0.581 < r.min() < 0.589 and 0.014 < gap < 0.023
            assert radius(bearing).max() - r.min() > 0.10

    # Locate centers using the slot floors instead of node or batch ordinals.
    guides = sorted(
        (center(m) for m in solids(scene, "startPivot", "black")),
        key=np.linalg.norm,
    )
    (screw,) = solids(scene, "levers", "black", "bridgeStop")
    errors = []
    for view, (p, q, actual) in GUIDES.items():
        projected = similarity(*guides, p, q)(center(screw))
        error = np.linalg.norm(projected - actual)
        print(f"DTK {view} screw by bolt, {error:.2f} px")
        errors.append(error)
    if not check:
        return
    assert max(errors) < 6.1 and np.median(errors) < 3
    (stem,) = (
        m for m in solids(scene, "levers", "steel", "bridgeStop") if m.extents[2] > 0.7
    )
    deck = trimesh.util.concatenate(list(solids(scene, "bridge")))
    assert np.linalg.norm(center(stem) - center(screw)) < 0.004
    gap = distance(body(stem), body(deck))
    assert 0.0049 < gap < 0.0051
    for z in [1.42, 1.67, 1.82, 2.03]:
        lines = trimesh.intersections.mesh_plane(deck, [0, 0, 1], [0, 0, z])
        p = lines.reshape(-1, 3)[:, :2] - center(screw)
        radii = np.linalg.norm(p, axis=1)
        wall = p[radii < 0.36]
        angles = np.sort(np.arctan2(wall[:, 1], wall[:, 0]))
        assert (
            len(wall) > 32
            and np.diff(angles, append=angles[0] + 2 * np.pi).max() < 0.12
        )
        assert 0.298 < radii.min() < 0.304 and radii[radii >= 0.36].min() > 0.60


def leaf(scene, name):
    (foot,) = solids(scene, name, "brushed")
    # Longest free span and the small round end. Exclude the fixed screw.
    pieces = list(solids(scene, name))
    web = max(pieces, key=lambda m: np.ptp(m.vertices[:, 0]))
    tip = max(pieces, key=lambda m: np.linalg.norm(center(m) - axis(scene, name)))
    return foot, web, tip


def position(mesh, xy, angle):
    c, s = np.cos(angle), np.sin(angle)
    matrix = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    mesh.setRotation(matrix)
    mesh.setTranslation(np.r_[xy, 0] - matrix @ np.r_[xy, 0])


def sweep(scene, name, meshes, poses):
    foot, span, tip = meshes
    close_mesh(foot, -2 if name == "clutchSpring" else -4)
    close_mesh(span, 2)
    assert distance(body(span), body(tip)) < 1e-6
    spring = body(trimesh.util.concatenate([span, tip]))
    root = body(foot)
    pad = body(tip)
    levers = body(trimesh.util.concatenate(list(solids(scene, "levers"))))
    target, lower, upper = {
        "clutchSpring": ("arm", 0.006, 0.008),
        "camJumper": ("cam", 0.004, 0.007),
        "hammerSpring": ("hammer", 0.005, 0.007),
    }[name]
    contact = body(trimesh.util.concatenate(list(solids(scene, target))))
    angles = {(p["rotation"][name], p["rotation"][target]) for p in poses}
    gaps = []
    pad_gaps = []
    pivot = np.r_[axis(scene, name), 0]
    if name in REAR_LEAVES:
        bends = leaf_shapes(span, pivot, poses, driver=name)
        toes = leaf_shapes(tip, pivot, poses, driver=name)
    for a, b in angles:
        if name in REAR_LEAVES:
            bar = trimesh.Trimesh(bends[a] + pivot, span.faces, process=False)
            nose = trimesh.Trimesh(toes[a] + pivot, tip.faces, process=False)
            pad = body(nose)
            assert distance(body(bar), pad) < 1e-6
            spring = body(trimesh.util.concatenate([bar, nose]))
        position(spring, axis(scene, name), a)
        position(pad, axis(scene, name), a)
        if name == "clutchSpring":
            position(root, axis(scene, name), a)
        position(contact, axis(scene, target), b)
        assert distance(spring, root) < 1e-6
        assert distance(root, levers) > 0.0049
        assert distance(spring, levers) > 0.0049
        gaps.append(distance(spring, contact))
        pad_gaps.append(distance(pad, contact))
    print(
        f"{name} {len(angles)} angle pairs, gaps {min(gaps):.6f}–{max(gaps):.6f}, "
        f"working end {min(pad_gaps):.6f}–{max(pad_gaps):.6f}"
    )
    assert np.allclose(pad_gaps, gaps, atol=2e-6, rtol=0)
    assert len(angles) > 20 and lower < min(gaps) <= max(gaps) < upper


def raster(meshes, project, size=(800, 450)):
    image = Image.new("1", size)
    draw = ImageDraw.Draw(image)
    for m in meshes:
        xy = project(m.vertices[:, :2])
        for i, j, k in m.faces:
            draw.polygon([tuple(xy[i]), tuple(xy[j]), tuple(xy[k])], 1)
    return np.asarray(image)


def fraction(mask):
    pts = np.argwhere(mask)
    span = spatial.pdist(pts[ConvexHull(pts).vertices]).max()
    return mask.sum() / span**2


def edges(mask):
    filled = binary_fill_holes(mask)
    return np.argwhere(filled & ~binary_erosion(filled))


def compare(scene, name, source, check):
    view, number, eye, end, parity, seed = LEAVES[name]
    meshes = leaf(scene, name)
    xy = axis(scene, name)
    cloud = np.vstack([m.vertices[:, :2] for m in meshes])
    origin = cloud.min(axis=0) - 0.1
    size = np.ceil((cloud.max(axis=0) - origin + 0.1) * 60).astype(int)
    ratio = fraction(raster(meshes, lambda v: (v - origin) * 60, tuple(size)))
    print(f"{name} projected area / squared span {ratio:.4f}")
    if check:
        lo, hi = {
            "clutchSpring": (0.100, 0.112),
            "camJumper": (0.074, 0.085),
            "hammerSpring": (0.051, 0.060),
        }[name]
        assert lo < ratio < hi
    if not source:
        return
    photo = Image.open(source / f"img-{number:03}.jpg").convert("RGB")
    assert photo.size == (800, 450)
    project = similarity(xy, center(meshes[2]), eye, end, parity)
    model = raster(meshes, project)
    tree = cKDTree(edges(model))
    for cutoff in [190, 210, 225]:
        ids, _ = label(np.asarray(photo.convert("L")) < cutoff)
        value = ids[seed[1], seed[0]]
        assert value
        mask = ids == value
        miss = tree.query(edges(mask))[0]
        overlap = (model & mask).sum() / (model | mask).sum()
        if check:
            # Compare identically thresholded crops at native PDF resolution.
            # Allow two extra pixels at p95 for glare and edge ambiguity.
            min_iou, limit_px = {
                "clutchSpring": (0.55, 17),
                "camJumper": (0.50, 18),
                "hammerSpring": (0.39, 32),
            }[name]
            assert overlap > min_iou and np.quantile(miss, 0.95) < limit_px
        print(
            f"DTK {view}, cutoff {cutoff}, photo fraction {fraction(mask):.4f}, "
            f"IoU {overlap:.3f}, mean/p95 {miss.mean():.2f}/{np.quantile(miss, .95):.2f} px"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--photos", type=Path)
    parser.add_argument("--before", type=Path)
    args = parser.parse_args()
    samples = json.loads(subprocess.check_output(["node", POSES, "--mounts"]))
    poses = [
        p for table in ("frames", "controls", "clutch") for p in samples[table].values()
    ]
    for path, check in ((args.before, False), (MODEL, True)):
        if not path:
            continue
        print(path)
        scene = trimesh.load_scene(path, process=False)
        supports(scene, check)
        for name in LEAVES:
            compare(scene, name, args.photos, check)
            if check:
                sweep(scene, name, leaf(scene, name), poses)
