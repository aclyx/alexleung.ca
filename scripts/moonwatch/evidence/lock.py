"""Run from the app root. Both alternatives use the same tooth meshes and rolling poses."""

import csv
import importlib
import json
import subprocess
import sys
from pathlib import Path

import fcl
import numpy as np
import trimesh
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path("scripts/moonwatch/evidence").resolve()))
reg = importlib.import_module("regulator")
root = Path(__file__).parent
raw = json.loads(subprocess.check_output(["node", str(root / "lock.mjs")]))
scene = trimesh.load_scene(reg.MODEL, process=False)
parts = reg.contacts()
world = {}
exported = {k: parts[k] for k in ["entry", "exit"]}
E, F, R = [scene.graph[p][0][:3, 3] for p in ["escape", "fork", "roller"]]
old = {}
for n in scene.graph.nodes_geometry:
    p = scene.graph.transforms.parents[n]
    if p != "fork":
        continue
    tag = scene.graph.transforms.edge_data[p, n]["metadata"].get("contact")
    if tag in ["entry", "exit"]:
        mat, k = scene.graph[n]
        old[tag] = scene.geometry[k].copy().apply_transform(mat).vertices - F


def rot(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def dist(a, b, full=False):
    A = parts[a][1]
    B = parts[b][1]
    res = fcl.DistanceResult()
    gap = fcl.distance(A, B, fcl.DistanceRequest(enable_nearest_points=full), res)
    if not full:
        return gap
    u, v = res.nearest_points
    assert gap > 0
    n = (v - u) / gap
    return (
        gap,
        np.cross(u - A.getTranslation(), n)[2],
        np.cross(v - B.getTranslation(), n)[2],
        u,
        v,
    )


def setpose(e, f, r):
    for p, obj in parts.values():
        obj.setRotation(rot({"escape": e, "fork": f, "roller": r}[p]))


def load(variant):
    matched = True
    for tag, j in raw["surfaces"][variant].items():
        xyz = np.array(j).reshape(-1, 3)
        world[tag] = xyz
        matched &= cKDTree(old[tag]).query(xyz)[0].max() < 1e-6
        obj = fcl.CollisionObject(reg.shape(xyz, np.arange(len(xyz)).reshape(-1, 3)))
        obj.setTranslation(F)
        parts[tag] = ("fork", obj)
    if matched:
        parts.update(exported)
        world.update(old)
        print("using exported stones", variant, file=sys.stderr)
    if variant == "revised" and "--trial" not in sys.argv:
        assert matched, (
            "Expected the revised GLB. Use --trial only to test the isolated profile on the prior export."
        )
    return matched


def touch(tag, angle, f, advance):
    parts["long"][1].setRotation(rot(angle + advance))
    parts[tag][1].setRotation(rot(f))
    return dist("long", tag)


def intercept(tag, angle, f):
    lo = 0
    hi = np.deg2rad(0.05)
    assert touch(tag, angle, f, hi) <= 0
    for _ in range(24):
        mid = (lo + hi) / 2
        if touch(tag, angle, f, mid) > 0:
            lo = mid
        else:
            hi = mid
    return lo


def nom_safe(n):
    return 0 < n < 0.001


def locks():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        [
            "variant",
            "bank",
            "tooth",
            "seat_gap",
            "forward_deg",
            "opposite_gap",
            "middle_gap",
            "wheel_moment",
            "fork_moment",
            "tooth_radius",
            "tip_offset_deg",
            "contact_z",
            "facet_fraction",
            "no_recoil_gap",
            "old_pitch_min",
        ]
    )
    matches = []
    for version in ["old", "revised"]:
        matches.append(load(version))
        for tag, f, base, other in [
            ("entry", -raw["bank"], 0, "exit"),
            ("exit", raw["bank"], np.pi / 8, "entry"),
        ]:
            for number in range(8):
                angle = base + number * np.pi / 4
                nominal = touch(tag, angle, f, 0)
                assert nominal > 0
                if version == "old":
                    gaps = [
                        touch(tag, angle, f, a)
                        for a in np.deg2rad(np.arange(0, 45, 0.05))
                    ]
                    assert min(gaps) > 1.86 * np.deg2rad(0.025)
                    out.writerow(
                        [
                            version,
                            tag,
                            number + 1,
                            round(nominal, 8),
                            "none",
                            *([""] * 9),
                            round(min(gaps), 8),
                        ]
                    )
                    continue
                la = intercept(tag, angle, f)
                setpose(angle + la - 1e-6, f, 0)
                _g, m1, m2, x, y = dist("long", tag, True)
                assert m1 > 1.84 and f * m2 > 0
                x0 = x - E
                radius = np.linalg.norm(x0[:2])
                offset = (
                    np.arctan2(x0[1], x0[0])
                    - angle
                    - np.arctan2((R - E)[1], (R - E)[0])
                    + np.pi / 16
                    + np.pi / 8
                ) % (np.pi / 4) - np.pi / 8
                assert offset > 0 and radius > 1.856
                # Project the contact into fork coordinates and along the actual flat.
                # Recover the straight wall at full thickness after the rim bevel.
                q = (rot(-f - raw["dir"]) @ (y - F))[:2]
                endpoints = np.array(raw["profiles"]["revised"][tag])
                a, b = endpoints[[0, -1] if tag == "entry" else [1, 2]]
                v = (world[tag] @ rot(-raw["dir"]).T)[:, :2]
                # Select the two thick-wall vertices from their bevel expansion.
                v = v[np.isclose(world[tag][:, 2], -0.435, atol=0.00001)]
                d = np.linalg.norm(v[:, None, :] - np.array([a, b])[None, :, :], axis=2)
                d[d < 0.000001] = np.inf
                a, b = v[d.argmin(axis=0)]
                frac = (q - a) @ (b - a) / np.sum((b - a) ** 2)
                assert 0.01 < frac < 0.99, (tag, frac, a, b)
                assert np.linalg.norm(q - a - frac * (b - a)) < 2e-6
                assert nom_safe(nominal) and 0 < np.degrees(la) < 0.03
                assert dist("long", other) > 0.5 and dist("short", "middle") > 0.005
                # Counterfactual. Keep the seated angle offset while the fork unlocks.
                test = min(
                    touch(tag, e + number * np.pi / 4, fork, la)
                    for beat, t, e, fork, _ in raw["beats"]
                    if beat == (tag == "exit") and 0 < t < 0.05
                )
                setpose(angle + la - 1e-6, f, 0)
                out.writerow(
                    [
                        version,
                        tag,
                        number + 1,
                        *np.round(
                            [
                                nominal,
                                np.degrees(la),
                                dist("long", other),
                                dist("short", "middle"),
                                m1,
                                m2,
                                radius,
                                np.degrees(offset),
                                x[2],
                                frac,
                                test,
                            ],
                            8,
                        ),
                        "",
                    ]
                )
    assert sum(matches) == 1


def sequence():
    load("revised")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        [
            "beat",
            "progress",
            "wheel_deg",
            "fork_deg",
            "roller_deg",
            "entry",
            "exit",
            "middle",
            "direct",
            "pin_left",
            "pin_right",
            "guard",
            "normal_in",
            "normal_out",
        ]
    )
    for beat, t, e, f, r in raw["beats"]:
        setpose(e, f, r)
        row = [dist(a, b) for a, b in reg.PAIRS]
        assert min(row) > 0
        witness = (
            dist("short", "middle", True) if beat else dist("long", "direct", True)
        )
        out.writerow(
            [
                "lever" if beat else "direct",
                t,
                *np.round(
                    [
                        *np.rad2deg([e, f, r]),
                        row[0],
                        row[1],
                        row[3],
                        row[2],
                        row[4],
                        row[5],
                        row[7],
                        *witness[1:3],
                    ],
                    8,
                ),
            ]
        )
    rows = np.array(
        [
            reg.measure(parts, {"escape": e, "fork": f, "roller": r})
            for e, f, r in raw["cycles"]
        ]
    )
    assert rows.min() > 0
    print(rows.min(0), file=sys.stderr)


if __name__ == "__main__":
    if "--beats" in sys.argv:
        sequence()
    else:
        locks()
