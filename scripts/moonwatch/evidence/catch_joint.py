"""Compare the stored catch proxy with the viewer ribbon at each bolt position."""

import json
import subprocess

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape
from catch_leg import catch_shapes, check_join


def check():
    scene = trimesh.load_scene(MODEL, process=False)
    data = json.loads(subprocess.check_output(["node", POSES, "--minute", "--mounts"]))
    states = {
        (p["rotation"]["boltSpring"], *p["translation"]["hammerBolt"])
        for key in ("frames", "controls", "clutch")
        for p in data[key].values()
    }
    angles = {angle for angle, _, _ in states}
    legs, faces = catch_shapes(angles)
    closed, caps = catch_shapes(angles, closed=True)
    assert not np.any(np.all(faces < 4, axis=1))
    assert np.count_nonzero(np.all(faces >= 100, axis=1)) == 2

    def group(name):
        meshes = []
        for node in scene.graph.nodes_geometry:
            if scene.graph.transforms.parents[node] == name:
                transform, key = scene.graph[node]
                meshes.append(scene.geometry[key].copy().apply_transform(transform))
        return trimesh.util.concatenate(meshes)

    def body(mesh):
        return fcl.CollisionObject(shape(mesh.vertices, mesh.faces))

    def gap(x, y):
        return fcl.distance(x, y, fcl.DistanceRequest(), fcl.DistanceResult())

    root = scene.graph["boltSpring"][0][:3, 3]
    bolt = scene.graph["hammerBolt"][0][:3, 3]
    guide = group("boltGuide")
    fixed = body(guide)
    pin = body(group("hammerBolt").apply_translation(-bolt))
    proxy = body(group("boltSpring").apply_translation(-root))
    readings = []
    for angle, x, y in sorted(states):
        xyz = legs[angle]
        assert np.array_equal(closed[angle], xyz)
        assert trimesh.Trimesh(xyz, caps, process=False).is_watertight
        moving = fcl.CollisionObject(shape(xyz, faces))
        c, s = np.cos(angle), np.sin(angle)
        rotation = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        pin.setTranslation(np.array([x, y, bolt[2]]))
        for obj in (moving, proxy):
            obj.setRotation(rotation)
            obj.setTranslation(root)
        error = check_join(fixed, moving, guide, xyz, faces)
        readings.append([gap(proxy, fixed), error, gap(moving, pin)])
        # Break the seam in both directions. A collision count alone
        # cannot distinguish a proper join from overlap into the bend.
        normal = rotation @ np.cross(xyz[2] - xyz[1], xyz[1] - xyz[0])
        normal /= np.linalg.norm(normal)
        for shift in (-0.001, 0.001):
            moving.setTranslation(root + shift * normal)
            assert (gap(moving, fixed) > 0) == (shift > 0)
            try:
                check_join(fixed, moving, guide, xyz, faces)
            except AssertionError as exc:
                assert exc.args[0][0] == "disconnected catch"
            else:
                raise AssertionError("Undetected shift of catch seam")
    old, errors, gaps = np.asarray(readings).T
    print(len(states), "bolt positions,", 2 * len(states), "shift controls rejected")
    print("Proxy to bend", min(old), max(old), "ribbon corner error", max(errors))
    print("Ribbon to pin", min(gaps), max(gaps))
    assert min(old) > 0.004 and max(errors) < 1e-6
    assert min(gaps) >= 0.005 - 1e-6 and max(gaps) <= 0.007


if __name__ == "__main__":
    check()
