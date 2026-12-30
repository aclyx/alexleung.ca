"""Report the native GLB envelope and observed viewer motions of each audit group.

Run from the repository root. Axes and bounds describe the exported rest
geometry, before the clock's initial setting. Spans are over the 1,052
poses in poses.mjs --minute, including discontinuous sampling of long runs.
"""

import csv
import json
import subprocess
import sys

import numpy as np
from assembly import MODEL, POSES
from component_coverage import AUDIT_ORDER, HERE, check_scene, inventory, load_glb


def group_row(scene, node, states):
    name = node["name"]
    matrix = np.array(node.get("matrix", np.eye(4))).reshape(4, 4).T
    assert np.array_equal(matrix[:3, :3], np.eye(3)), name
    origin = matrix[:3, 3]
    materials = set()
    corners = []
    mounts = set()
    for index in node["children"]:
        child = scene["nodes"][index]
        assert not {"matrix", "translation", "rotation", "scale"} & child.keys()
        tags = child.get("extras", {})
        if tags.get("fixed"):
            mounts.add("fixed inserts")
        if tags.get("contact") in {"windingHook", "runnerStaff"}:
            mounts.add(tags["contact"])
        for mesh in scene["meshes"][child["mesh"]]["primitives"]:
            material = scene["materials"][mesh["material"]]["name"]
            materials.add(material)
            box = scene["accessors"][mesh["attributes"]["POSITION"]]
            corners.extend([box["min"], box["max"]])
    lo, hi = np.min(corners, axis=0) + origin, np.max(corners, axis=0) + origin
    assert np.all(hi > lo)
    if name == "resetScale":
        return ["overlay"] + [""] * 14
    modes = []
    if name in {"spring", "coil", "tripSpring", "boltSpring", "minuteLeaf", "yokeSpring", "settingBridge", "lockSpring", "hammerSpring", "camJumper"}:
        modes.append("flex")
    rotation = 0
    for key, axis in (("rotation", "Z"), ("axial", "X")):
        if name in states[0][key]:
            rotation = np.ptp([s[key][name] for s in states])
            if rotation > 1e-10:
                modes.append(axis)
    if name == "coupling":
        points = [p["coupling"] for p in states]
    else:
        points = [p["translation"].get(name, origin[:2]) for p in states]
    dx, dy = np.ptp(points, axis=0)
    if max(dx, dy) > 1e-10:
        modes.append("slide" if name != "coupling" else "orbit")
    values = [*origin, *lo, *hi, dx, dy, rotation]
    return [
        " + ".join(modes or ["fixed"]),
        *[f"{x:.5f}" for x in values],
        " ".join(sorted(materials)),
        " ".join(sorted(mounts)),
    ]


def main():
    scene = load_glb(MODEL)
    catalog = inventory(HERE / "components.csv")
    check_scene(scene, catalog)
    poses = json.loads(subprocess.check_output(["node", POSES, "--minute", "--mounts"]))
    states = [*poses["frames"].values(), *poses["controls"].values()]
    assert len(states) == 1052
    writer = csv.writer(sys.stdout, lineterminator="\n")
    keys = [
        "id",
        "group",
        "motion",
        "originX",
        "originY",
        "originZ",
        "minX",
        "minY",
        "minZ",
        "maxX",
        "maxY",
        "maxZ",
        "travelX",
        "travelY",
        "angleRad",
        "finishes",
        "exceptions",
    ]
    writer.writerow(keys)
    groups = {n["name"]: n for n in scene["nodes"] if "name" in n}
    for name in AUDIT_ORDER:
        row = [catalog[name]["number"], name, *group_row(scene, groups[name], states)]
        assert len(row) == len(keys)
        writer.writerow(row)


if __name__ == "__main__":
    main()
