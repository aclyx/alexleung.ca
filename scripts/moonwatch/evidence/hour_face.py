"""Check the two steps of the 3861 hour wheel on the exported dial side.

Run from the repo root with the assembly.py dependencies. Optional --photos
takes the original JPEGs from the DTK service print and also needs Pillow.
The ray check uses trimesh with rtree.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from pinion_stack import radii


def photo_edges(folder):
    from PIL import Image

    # Native pixels. Read horizontal chords near the widest part of
    # the step, using the local tooth span for each camera separately.
    for view, file, x, y, radius, digest in [
        (2, 13, 396, 296, 66,
         "31eae250323e4335c60fbd5940a365624aa31b6899df037f4e97df4746b26274"),
        (5, 19, 514, 206, 185,
         "e9cfeba48098632b1a40b5859614da84d83d58d7d7aab2ed2bad031b672fa13d"),
    ]:
        path = folder / f"img-{file:03}.jpg"
        assert sha256(path.read_bytes()).hexdigest() == digest
        grey = np.asarray(Image.open(path).convert("L"), float)
        spans = []
        for row in range(y - 6, y + 7):
            for blur in (0, 1, 2):
                line = grey[row - blur:row + blur + 1].mean(axis=0)
                # Broad search inside the thin outer rim. The floor
                # and upper face can swap brightness with reflection.
                r = np.arange(round(0.50 * radius), round(0.71 * radius) + 1)
                width = sum(r[np.argmax(abs(np.diff(line[x + sign * r])))] + 0.5
                            for sign in (-1, 1))
                spans.append(width)
        print(f"DTK {view} face px, face / wheel over {len(spans)} reads",
              np.percentile(spans, [0, 50, 100]),
              np.percentile(spans, [0, 50, 100]) / (2 * radius))


def check(scene):
    wheel = trimesh.util.concatenate(list(solids(scene, "hourWheel")))
    teeth = radii(wheel, -2.44)[1]
    upper = radii(wheel, -2.70)[1]
    ledge = radii(wheel, -2.55)[1]
    print("Face, ledge and tooth radii", upper, ledge, teeth)
    print("Face and ledge / wheel", upper / teeth, ledge / teeth)
    assert 0.65 < upper / teeth < 0.68 and 0.71 < ledge / teeth < 0.74

    # Test the foremost surface, including the old channel at R 1.57–1.91.
    # Use off-seam rays through flat faces only. Allow 2 nm for Float32
    # vertices and the world transform in this uncompressed export.
    angles = np.arange(48) * (2 * np.pi / 48) + 0.009
    unit = np.column_stack([np.cos(angles), np.sin(angles)])
    for start, end, z in [
        (1.135, 1.18, -2.837), (1.23, 2.10, -2.790),
        (2.155, 2.28, -2.590), (2.36, 2.86, -2.510),
    ]:
        xy = (np.linspace(start, end, 13)[:, None, None] * unit).reshape(-1, 2)
        origins = np.column_stack([xy, np.full(len(xy), -4.)])
        faces = wheel.ray.intersects_first(origins, np.tile([0, 0, 1.], (len(xy), 1)))
        assert (faces >= 0).all(), (start, end, "open face")
        np.testing.assert_allclose(wheel.triangles[faces, :, 2], z, atol=2e-6, rtol=0)

    # The complete new shoulder fits inside this larger annulus at every
    # wheel angle in the installed pose. Circumscribe the exterior
    # and inscribe the opening, including the flats of the bore.
    # Preserve the 0.005 radial allowance around the revised 0.680
    # opening and independently bound the narrowest cut of the shoulder.
    assert radii(wheel, -2.55)[0] > 0.679
    envelope = body(trimesh.creation.annulus(
        r_min=0.675, r_max=2.33, height=0.34, sections=96
    ).apply_translation([0, 0, -2.67]))
    for name in ("motion", "cannon", "dialBlade", "dialSupport", "hour"):
        neighbour = trimesh.util.concatenate(list(solids(scene, name)))
        gap = distance(envelope, body(neighbour))
        print("Shoulder envelope to", name, gap)
        assert gap > 0.012, name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--photos", type=Path)
    args = parser.parse_args()
    if args.photos:
        photo_edges(args.photos)
    check(trimesh.load_scene(args.model, process=False))
