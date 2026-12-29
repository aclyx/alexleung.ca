"""Test the two nested pusher joints on the exported mesh, across five strokes.

Positive axial insertion is independent of triangle clearance. The stud
and socket are modeled envelopes. These tests cannot measure the hidden
fastener, friction or the spring returning the button.
"""

import csv
import json
import subprocess
import sys

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape

DRIVER = """
import {initialClock,advance,push,pose} from './src/features/moonwatch/mechanism.ts';
const c=initialClock(), out=[];
for (const [label,t] of [["Start",0],["Stop",1200],["Restart",2400],["Stop again",3600],["Reset",4800]]) {
  advance(c,t);
  push(c,label==="Reset"?"reset":"toggle",t);
  for(let i=0;i<=256;i++) {
    advance(c,t+600*i/256);
    const {translation,rotation}=pose(c);
    const state=[label,i];
    for (const name of ['upperPusher','lowerPusher']) {
      const rod=name+'Rod';
      if (translation[name].some((x,i)=>x!==translation[rod][i]) || rotation[name] || rotation[rod]) {
        throw Error("Rod and cap lost common motion");
      }
      state.push(translation[name]);
    }
    out.push(state);
  }
}
console.log(JSON.stringify(out));
"""


def load(scene, tag):
    meshes = []
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] == tag:
            transform, key = scene.graph[node]
            meshes.append(scene.geometry[key].copy().apply_transform(transform))
    mesh = trimesh.util.concatenate(meshes)
    return fcl.CollisionObject(shape(mesh.vertices, mesh.faces)), mesh.vertices


def independent_offsets(name, cap, rod, origin, face, n, t):
    # Their relative transform is constant throughout the five strokes.
    # Break that constraint deliberately and test only the two mating
    # surfaces. A collision with the case cannot satisfy these controls.
    outward = np.r_[n, 0.0]
    zero = np.zeros(3)

    def witnesses():
        request = fcl.CollisionRequest(num_max_contacts=2048, enable_contact=True)
        result = fcl.CollisionResult()
        count = fcl.collide(cap, rod, request, result)
        assert count, (name, "missed overrun")
        return np.array([hit.pos for hit in result.contacts])

    # Drive the cap inward, then repeat by moving only the rod outward.
    # A blocked shoulder could mask a missing floor or vice versa.
    for moving, direction in [(cap, -outward), (rod, outward)]:
        moving.setTranslation(0.008 * direction)
        assert abs(fcl.distance(cap, rod) - 0.001) < 2e-6, (name, "early contact")
        moving.setTranslation(0.010 * direction)
        depth = face + (0.010 if moving is rod else 0) - witnesses() @ outward
        assert np.any(abs(depth) < 0.002), (name, "missed shoulder")
        assert np.any(abs(depth - 0.379) < 0.002), (name, "missed socket floor")
        # Reverse the perturbation. The two groups alone contain no
        # modeled catch preventing withdrawal beyond the insertion.
        for travel in (0.010, 0.10, 0.20, 0.30, 0.38):
            moving.setTranslation(-travel * direction)
            assert fcl.distance(cap, rod) > 0, (name, "blocked withdrawal", travel)
        moving.setTranslation(zero)

    # Independently displace the cap across the watch and through its
    # thickness. Require a hit on the loaded side, inside the bore.
    for direction in (np.r_[t, 0.0], np.array([0.0, 0.0, 1.0])):
        for sign in (-1, 1):
            offset = sign * direction
            cap.setTranslation(0.014 * offset)
            assert 0 < fcl.distance(cap, rod) < 0.0011, (name, "tight bore", offset)
            cap.setTranslation(0.020 * offset)
            points = witnesses()
            depth = face - points @ outward
            loaded = (points - origin) @ offset > 0.35
            assert np.any(loaded & (depth > 0.01) & (depth < 0.367)), (
                name,
                "missed bore wall",
                offset,
            )
    cap.setTranslation(zero)


def run():
    scene = trimesh.load_scene(MODEL, process=False)
    samples = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", DRIVER])
    )
    assert len(samples) == 1285
    case, _ = load(scene, "caseBand")
    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "cap",
            "action",
            "step",
            "travel",
            "insertion",
            "end_gap",
            "radial_lower_bound",
            "cap_sleeve",
            "rod_sleeve",
            "cap_case",
        ]
    )
    for index, side in enumerate(("upper", "lower")):
        name = side + "Pusher"
        origin = scene.graph[name][0][:3, 3]
        n = origin[:2] / np.linalg.norm(origin[:2])
        t = np.array([-n[1], n[0]])
        cap, c = load(scene, name)
        rod, r = load(scene, name + "Rod")
        sleeve, _ = load(scene, side + "Sleeve")
        cap_x = c[:, :2] @ n
        rod_x = r[:, :2] @ n
        insertion = rod_x.max() - cap_x.min()
        assert abs(insertion - 0.370) < 1e-5, (name, "missing axial overlap", insertion)
        # Strip off the case. In DTK 0–6 neither bare head has a long
        # projecting pin. Check the extreme against its wide face as
        # well as the original axes, so moving a whole input also fails.
        cr = np.hypot(c[:, :2] @ t, c[:, 2] - origin[2])
        rr = np.hypot(r[:, :2] @ t, r[:, 2] - origin[2])
        face = rod_x[rr > 0.52].max()
        assert abs(face - (14.77 if side == "upper" else 16.08)) < 2e-5
        assert abs(rod_x.max() - face) < 2e-5, (name, "uncased projection")
        assert abs(cap_x[cr > 0.50].min() - face - 0.009) < 1e-5
        end = cap_x.min() - rod_x[rr < 0.03].max()
        assert abs(end - 0.009) < 1e-5, (name, end)
        pin_radius = cr[cap_x < face].max()
        # Locate the cylindrical wall between the two socket chamfers.
        bore = (rod_x < face - 0.006) & (rod_x > face - 0.367) & (rr > 0.3)
        inner = rr[bore].min()
        rim = r[bore & (np.abs(rr - inner) < 1e-5)]
        angles = np.sort(np.arctan2(rim[:, :2] @ t, rim[:, 2] - origin[2]))
        chord = np.max(np.diff(np.r_[angles, angles[0] + 2 * np.pi]))
        radial = inner * np.cos(chord / 2) - pin_radius
        assert 0.014 < radial < 0.015, (name, radial)
        assert abs(fcl.distance(cap, rod) - 0.009) < 2e-6
        independent_offsets(name, cap, rod, origin, face, n, t)
        # The shoulder diameter and its case recess must work together.
        # Include the bevel and guard walls, even on the inboard side.
        assert abs(2 * cr.max() - 4.916) < 2e-5
        peaks = {}
        clearances = {}
        for row in samples:
            label, i = row[:2]
            xy = np.asarray(row[index + 2]) - origin[:2]
            shift = np.r_[xy, 0.0]
            cap.setTranslation(shift)
            rod.setTranslation(shift)
            travel = -xy @ n
            assert abs(xy @ t) < 1e-6 and travel >= -1e-6
            peaks[label] = max(travel, peaks.get(label, 0))
            gaps = [fcl.distance(part, sleeve) for part in (cap, rod)]
            assert min(gaps) > 0.012, (name, label, i, gaps)
            key = tuple(xy)
            if key not in clearances:
                clearances[key] = fcl.distance(cap, case)
            guard = clearances[key]
            assert guard > 0.07, (name, label, i, guard)
            out.writerow(
                [
                    name,
                    label,
                    i,
                    *np.round([travel, insertion, end, radial, *gaps, guard], 7),
                ]
            )
        for label, peak in peaks.items():
            active = (side == "lower") == (label == "Reset")
            expected = (0.90 if side == "upper" else 1.19) if active else 0
            assert abs(expected - peak) < 0.0001, (name, label, peak)


if __name__ == "__main__":
    run()
