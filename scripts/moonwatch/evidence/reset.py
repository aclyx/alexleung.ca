"""Measure the dial-side reset on the exported mesh, including return.

The strokes are synthesized by the actual player. Camera fits and nominal
contact timing are independently documented in the engineering notes.
"""

import csv
import json
import subprocess
import sys

import fcl
import numpy as np
import trimesh

from assembly import MODEL, shape, slide_face

program = """
import { initialClock, pose, resetStroke, slideContact, hourLink } from "./src/features/moonwatch/mechanism.ts";
const samples = [];
for (const elapsed of [0,1,59,900,1799, 21600,43199,...Array.from({length:12},(_,i)=>3600*i+498)]) {
  for(let i=0; i<=200; i++) {
    const progress=i/200, stroke=resetStroke(progress);
    const {rotation,translation}=pose({...initialClock(), hammer:1-progress, stroke:1-progress, pusher:"lower",beforeReset:elapsed});
    samples.push({elapsed,progress,stroke,gap:hourLink.gap,rodGap:slideContact(stroke).rodGap,rotation,translation});
  }
}
console.log(JSON.stringify(samples));
"""
samples = json.loads(
    subprocess.check_output(["node", "--input-type=module", "-e", program])
)
scene = trimesh.load_scene(MODEL, process=False)
pairs = [
    ("lowerPusherRod", "hourSlide"),
    ("hourSlide", "hourHammer"),
    ("hourHammer", "hourLock"),
    ("hourLock", "hourRecorder"),
    ("hourHammer", "hourRecorder"),
    ("hammerFeet", "heart"),
    ("hammerFeet", "minuteHeart"),
]
parts = {k for pair in pairs for k in pair}
objects = {}
centers = {}
for name in parts:
    meshes = []
    for key in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[key] == name:
            transform, geom = scene.graph[key]
            meshes.append(scene.geometry[geom].copy().apply_transform(transform))
    mesh = trimesh.util.concatenate(meshes)
    centers[name] = scene.graph[name][0][:3, 3]
    if name == "hourSlide":
        face = slide_face(mesh, centers[name])
    objects[name] = fcl.CollisionObject(
        shape(mesh.vertices - centers[name], mesh.faces)
    )

out = csv.writer(sys.stdout)
out.writerow(
    [
        "initial_s",
        "phase",
        "stroke",
        "predicted_gap",
        "recorder_rad",
        "lock_rad",
        *[a + "_" + b for a, b in pairs],
        "drive_face_gap",
        "predicted_rod_gap",
    ]
)
failed = []
previous = None
moving = 0
for sample in samples:
    rotation = sample["rotation"]
    for k, body in objects.items():
        a = rotation.get(k, 0)
        c, s = np.cos(a), np.sin(a)
        body.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))
        body.setTranslation(
            np.array([*sample["translation"].get(k, centers[k][:2]), centers[k][2]])
        )
    gaps = [
        fcl.distance(
            objects[a], objects[b], fcl.DistanceRequest(), fcl.DistanceResult()
        )
        for a, b in pairs
    ]
    face.setTranslation(objects["hourSlide"].getTranslation())
    drive = fcl.distance(face, objects["hourHammer"], fcl.DistanceRequest(), fcl.DistanceResult())
    t = sample["progress"]
    out.writerow(
        [
            sample["elapsed"],
            t,
            sample["stroke"],
            sample["gap"],
            rotation["hourRecorder"],
            rotation["hourLock"],
            *gaps,
            drive,
            sample["rodGap"],
        ]
    )
    # Check the actual tooth clearance at both ends of every moving
    # segment, including extremely short returns near the zero mark.
    if (
        previous is not None
        and t > 0
        and abs(rotation["hourRecorder"] - previous[0]) > 1e-6
    ):
        assert min(previous[1], gaps[3]) > 0.15, (sample["elapsed"], t, previous, gaps)
        moving += 1
    previous = rotation["hourRecorder"], gaps[3]
    if (
        min(gaps[:4]) <= 0
        # The pin mesh adds about 0.00111 of chord clearance.
        or abs(gaps[0] - sample["rodGap"]) > 0.0012
        or abs(drive - sample["gap"]) > 0.001
        or (sample["gap"] < 0.015 and abs(gaps[1] - drive) > 0.001)
        or (0.8 <= t <= 0.84 and (gaps[3] < 0.15 or gaps[4] > 0.001))
        or (t >= 0.8 and abs(rotation["hourRecorder"]) > 1e-7)
        or (t >= 0.61 and max(gaps[-2:]) > 0.001)
        or (t == 1 and gaps[3] > 0.04)
    ):
        failed.append((sample["elapsed"], t, gaps))
assert not failed, (len(failed), failed[:2])
assert len(samples) == 3819 and moving > 100, (len(samples), moving)
