"""Compare the 3861 runner friction spring to the exported train bridge.

Use --stills DIR --frames DIR for the original DTK jpegs and second service pngs.
The angles are observations in image space. The rigid turn is a fit test.
No pose in this sweep is a model of flexure or a service instruction.
"""

import argparse
import csv
import json
import sys
from hashlib import sha256
from math import radians
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape

# Centre of bushing, screw, inside fork, third and transfer. The tip is
# foreshortened in 29. No tip is assigned in the second service.
PICKS = {
    21: ((538, 396), (598, 265), (453, 246), (402, 422), (656, 376)),
    23: ((528, 383), (580, 253), (442, 282), (394, 417), (647, 357)),
    25: ((543, 388), (604, 260), (466, 291), (407, 411), (663, 368)),
    28: ((543, 387), (600, 257), (463, 286), (406, 416), (663, 365)),
    29: ((544, 296), (592, 201), (510, 120), (431, 312), (642, 283)),
    340: ((219, 450), (315, 310), None, None, (363, 451)),
    376: ((551, 403), (690, 303), None, None, None),
    378: ((559, 387), (697, 286), None, None, None),
    380: ((550, 374), (690, 272), None, None, None),
}


def samples(args):
    from PIL import Image
    from scipy.ndimage import map_coordinates

    proof = json.loads(Path(__file__).with_name("verified-sources.json").read_text())
    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "source",
            "sha256",
            "feature",
            "x",
            "y",
            "inner_px",
            "outer_px",
            "red",
            "green",
            "blue",
            "min_width_px",
            "max_width_px",
            "midline_offset_px",
        ]
    )
    for i, (center, base, end, third, transfer) in PICKS.items():
        path = args.stills / f"{i}.jpg" if i < 100 else args.frames / f"frame-{i}.png"
        digest = sha256(path.read_bytes()).hexdigest()
        if i < 100:
            assert digest == proof[str(i)]["sha256"], i
        img = np.asarray(Image.open(path).convert("RGB"), float)

        def at(x, y, img=img):
            return np.stack(
                [
                    map_coordinates(ch, [y, x], order=1, mode="nearest")
                    for ch in img.transpose(2, 0, 1)
                ],
                axis=-1,
            )

        u = np.subtract(center, base)
        scale = np.linalg.norm(u) / np.hypot(4.16, 2.17)
        for name, xy in zip(
            ["bushing", "third", "transfer"], [center, third, transfer], strict=True
        ):
            if xy is None:
                continue
            x, y = xy
            a = np.deg2rad(np.arange(360))
            r = np.arange(
                int(0.4 * scale) + 1,
                int((0.72 if name == "bushing" else 0.51) * scale) + 1,
            )
            rgb = at(x + np.outer(np.cos(a), r), y + np.outer(np.sin(a), r))
            out.writerow(
                [
                    i,
                    digest,
                    name,
                    x,
                    y,
                    r.min(),
                    r.max(),
                    *np.median(rgb.reshape(-1, 3), axis=0).astype(int),
                    "",
                    "",
                    "",
                ]
            )
        if i not in [340, 380]:
            continue
        # Work only in the exposed dark part of the blade. Exclude the bright
        # heel, overlying lever, transition to the fork and the fork itself.
        along = u / np.linalg.norm(u)
        across = np.array([along[1], -along[0]])
        lo, hi = (68, 98) if i == 340 else (92, 114)
        for j in range(lo, hi + 1, 2):
            x, y = (base + along * j + np.arange(-16, 17)[:, None] * across).T
            gray = at(x, y).mean(axis=1)
            # A range of thresholds bounds the visible dark band. Reflections
            # make the edges imperfect estimates of the steel silhouette.
            pairs = []
            for value in [105, 115, 125] if i == 340 else [68, 78, 88]:
                above = np.where(gray >= value)[0] - 16
                if any(above < 0) and any(above > 0) and gray[16] < value:
                    pairs.append(
                        [max(above[above < 0]) + 0.5, min(above[above > 0]) - 0.5]
                    )
            if not pairs:
                continue
            w = np.diff(pairs, axis=1)
            out.writerow(
                [
                    i,
                    digest,
                    "visible dark band",
                    round(x[16], 2),
                    round(y[16], 2),
                    "",
                    "",
                    "",
                    "",
                    "",
                    w.min(),
                    w.max(),
                    np.median(np.mean(pairs, axis=1)),
                ]
            )


def geometry():
    scene = trimesh.load_scene(MODEL, process=False)
    deck = []
    leaves = []
    for node in scene.graph.nodes_geometry:
        group = scene.graph.transforms.parents[node]
        if group not in ("levers", "bridge", "centerBridge"):
            continue
        pose, key = scene.graph[node]
        tag = scene.graph.transforms.edge_data[group, node]["metadata"]
        mesh = scene.geometry[key].copy().apply_transform(pose)
        name = tag.get("contact")
        if group == "levers":
            if name == "runnerSpring" and mesh.visual.material.name == "brushed":
                leaves.append(mesh)
        elif not (tag.get("fixed") and name != "bridgeEccentric") and name not in (
            "trainScrew",
            "bridgeRecess",
            "outerBridgeFastener",
        ):
            deck.append(mesh)
    (leaf,) = leaves
    support = trimesh.util.concatenate(deck)
    root = np.array([-4.16, -2.17, 0])
    # Remove only the contact land. The assembled seat is tested separately
    # in assembly.py. Retain the complete leaf, including the heel and both tips.
    t = support.triangles
    land = (
        (np.linalg.norm(t[:, :, :2] - root[:2], axis=2).max(axis=1) < 0.68)
        & (t[:, :, 2].min(axis=1) > 2.11)
        & (abs(t[:, :, 2].max(axis=1) - 2.141) < 0.00001)
    )
    assert land.any()
    support.update_faces(~land)
    obj = fcl.CollisionObject(shape(leaf.vertices, leaf.faces))
    target = fcl.CollisionObject(shape(support.vertices, support.faces))

    def probe(angle):
        transform = trimesh.transformations.rotation_matrix(
            -radians(angle), [0, 0, 1], root
        )
        obj.setTransform(fcl.Transform(transform[:3, :3], transform[:3, 3]))
        hits = fcl.CollisionResult()
        fcl.collide(
            obj,
            target,
            fcl.CollisionRequest(num_max_contacts=8192, enable_contact=True),
            hits,
        )
        if hits.contacts:
            assert len(hits.contacts) < 8192
            hit = support.triangles[[c.b2 for c in hits.contacts]]
            rho = np.linalg.norm(
                hit[:, :, :2] - scene.graph["brakePivot"][0][:2, 3], axis=2
            )
            assert rho.max() < 0.81 and hit[:, :, 2].max() <= 3.133, (angle, rho.max())
            return "brake post"
        return "clear"

    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "source",
            "centre_x",
            "centre_y",
            "root_x",
            "root_y",
            "end_x",
            "end_y",
            "trial_deg",
            "result",
        ]
    )
    for i, (c, b, e, _, _) in PICKS.items():
        if e is None:
            continue
        a = np.arctan2(*np.subtract(e, b)[::-1]) - np.arctan2(*np.subtract(c, b)[::-1])
        angle = round((np.degrees(a) + 180) % 360 - 180, 2)
        out.writerow([i, *c, *b, *e, angle, probe(angle)])
    for i, a in [("run", 0), ("comparison", 49), ("loose rectified", 113.77)]:
        result = probe(a)
        assert result == "clear", i
        out.writerow([i, *[""] * 6, a, result])
    for a in range(116):
        out.writerow(["scan", *[""] * 6, a, probe(a)])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--stills", type=Path)
    cli.add_argument("--frames", type=Path)
    args = cli.parse_args()
    if args.stills and args.frames:
        samples(args)
    else:
        geometry()
