"""Check the exported 018 web, stone seats and lower shoulder.

Run from the repository root with the assembly environment and Shapely.
The photo comparison uses native pixels on the 800 × 553 DTK 27 view.
"""

from itertools import combinations

import numpy as np
import trimesh
from assembly import MODEL
from chrono_bridge import axis, body, distance, solids
from fork_profile import WEB
from fork_projection import STONES, geometry
from fork_service import section
from shapely import Polygon, unary_union
from shapely.affinity import translate


def outline(mesh):
    # Project all nonvertical triangles, including bevels. This upper
    # bound also detects a stone completely enclosed by solid metal.
    tris = mesh.triangles[:, :, :2]
    area = abs(np.linalg.det(tris[:, 1:] - tris[:, :1]))
    return unary_union([Polygon(t) for t in tris[area > 1e-12]])


def overlap(a, b):
    return min(a.bounds[1, 2], b.bounds[1, 2]) - max(a.bounds[0, 2], b.bounds[0, 2])


def seats(scene):
    pieces = list(solids(scene, "fork"))
    outlines = [outline(m) for m in pieces]
    # Allow 0.000002 mm for Float32 rounding and the same width along
    # a 1 mm joint. Axial end-face contacts have zero shared thickness.
    checked = []
    for i, j in combinations(range(len(pieces)), 2):
        if overlap(pieces[i], pieces[j]) > 2e-6:
            checked.append(outlines[i].intersection(outlines[j]).area)
    assert checked and max(checked) < 2e-6, max(checked, default=None)
    print(len(pieces), "ranges, greatest shared footprint (mm²)", max(checked))

    web = max(solids(scene, "fork", "silver"), key=lambda m: m.volume)
    (heel,) = [
        m
        for m in solids(scene, "fork", "steel")
        if abs(m.bounds[1, 2] - web.bounds[0, 2]) < 2e-6
    ]
    for metal in [web, heel]:
        metal.merge_vertices()
        assert metal.is_volume
    assert distance(body(web), body(heel)) < 2e-6
    for tag in STONES:
        (stone,) = solids(scene, "fork", "ruby", tag)
        ruby = outline(stone)
        for metal in [web, heel] if tag == "exit" else [web]:
            plate = outline(metal)
            assert distance(body(metal), body(stone)) < 2e-6
            assert overlap(metal, stone) > 0.08
            # Verify a substantial shared boundary, not just a nearby
            # corner. An undersized or absent stone could otherwise pass.
            joint = ruby.boundary.intersection(plate.buffer(2e-6)).length
            print(tag, "web" if metal is web else "heel", "seated length", joint)
            assert joint > 0.38
            # A transverse shift with unchanged outline and height must
            # fail the same interior-overlap check even if still attached.
            assert translate(ruby, xoff=0.02).intersection(plate).area > 2e-6


def shoulder(scene):
    # Frame and camera independent of the new geometry. Use both edges
    # at fixed offsets behind the guard tip, including the bend into
    # the lower root. Upper levels overlap it in projection.
    d = axis(scene, "escape") - axis(scene, "fork")
    e = axis(scene, "balance") - axis(scene, "fork")
    v = e @ np.array([d, [-d[1], d[0]]]).T @ WEB
    v /= np.linalg.norm(v)
    plane = WEB @ np.array([v, [-v[1], v[0]]]).T
    _, parts = geometry(scene)
    tip = next((x @ plane)[:, 0].max() for tag, x, _, _ in parts if tag == "guard")
    lower = np.concatenate([(x @ plane)[f] for _, x, z, f in parts if z.max() < -0.46])
    # DTK 27 gray 195. Offset 37 falls on the steep rise where a pixel
    # of glare moves the outer reading by several pixels. Sample either side.
    for offset, lo, hi in [
        (25, -24, 19),
        (29, -24, 19),
        (33, -24.2, 18.8),
        (35, -24, 19.8),
        (39, -23.2, 30.5),
        (43, -22, 36.2),
        (47, -20, 39.2),
    ]:
        cuts = section(lower, 0, tip - offset)
        edges = [cuts.min(), cuts.max()]
        print("shoulder", offset, np.round(edges, 2))
        # At the start of the bend a one-pixel shift of the guard
        # endpoint can change the reading by more than 4 px.
        np.testing.assert_allclose(
            edges, [lo, hi], rtol=0, atol=4 if offset == 39 else 2.6
        )


if __name__ == "__main__":
    model = trimesh.load_scene(MODEL, process=False)
    seats(model)
    shoulder(model)
