"""Check chronograph handoffs on working surfaces of the raw export.

Run at the repo root using the environment for chrono_bridge.py. These are sampled
kinematic and triangle tests, not tooth counts or force data from a watch.
"""

import json
import subprocess
from collections import defaultdict
from math import cos, sin, tau

import numpy as np
import trimesh

from chrono_bridge import MODEL, POSES, axis, body, distance, solids


def counter_crests(vertices, center, levels):
    # The counter alone has rounded tops. Require one crest and both
    # shoulders, independently on each face. The leading and trailing
    # shoulder must straddle each crest, not just sum to 60 vertices.
    points = np.unique(vertices, axis=0) - center
    for z in levels:
        xy = points[points[:, 2] == z, :2]
        radii = np.linalg.norm(xy, axis=1)
        angles = np.arctan2(xy[:, 1], xy[:, 0])
        crests = np.sort(angles[abs(radii - 2.41500715) < 1e-5])
        shoulders = angles[abs(radii - 2.37546594) < 1e-5]
        assert len(crests) == 30 and len(shoulders) == 60
        assert np.all(abs(np.diff(crests) - tau / 30) < 1e-5)
        for crest in crests:
            delta = np.angle(np.exp(1j * (shoulders - crest)))
            for side in (-1, 1):
                assert np.count_nonzero(abs(delta - side * 0.02949373) < 1e-5) == 1


class Surface:
    def __init__(self, scene, name, material, teeth=None, contact=None):
        self.name = name
        self.center = np.r_[axis(scene, name), 0]
        pieces = list(solids(scene, name, material, contact))
        assert pieces, (name, material, contact)
        if teeth:
            # Require a complete tip array on both faces. Only the
            # counter has one apex in place of the two corner vertices.
            corners = teeth if name == "counter" else 2 * teeth
            matches = []
            for part in pieces:
                xy = part.vertices[:, :2] - self.center[:2]
                radii = np.linalg.norm(xy, axis=1)
                tips = np.unique(part.vertices[radii > radii.max() - 1e-5], axis=0)
                levels, counts = np.unique(tips[:, 2], return_counts=True)
                if counts.tolist() == [corners, corners]:
                    matches.append((part, radii.max(), levels))
            ((rim, self.radius, self.z),) = matches
            if name == "counter":
                counter_crests(rim.vertices, self.center, self.z)
            self.pitch = tau / teeth
            pieces = [rim]
        self.mesh = body(
            trimesh.util.concatenate(pieces).apply_translation(-self.center)
        )

    def place(self, p, phase=0):
        t = p["rotation"][self.name] + phase
        c, s = cos(t), sin(t)
        xy = (
            p["coupling"]
            if self.name == "coupling"
            else p["translation"].get(self.name, self.center[:2])
        )
        self.mesh.setTranslation(np.r_[xy, 0])
        self.mesh.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))


def mesh_control(driver, driven, pose, engaged):
    # Hold the driver still and try rotating the other wheel through a
    # tooth. Some phases must hit when in mesh. None should hit in release.
    driver.place(pose)
    driven.place(pose)
    axial = min(driver.z[1], driven.z[1]) - max(driver.z[0], driven.z[0])
    centers = np.linalg.norm(
        driver.mesh.getTranslation() - driven.mesh.getTranslation()
    )
    radial = driver.radius + driven.radius - centers
    gap = distance(driver.mesh, driven.mesh)
    hits = 0
    for phase in np.arange(1, 32) * driven.pitch / 32:
        driven.place(pose, phase)
        hits += distance(driver.mesh, driven.mesh) <= 0
    print(
        f"{driver.name}/{driven.name} axial {axial:.4f}, radial {radial:.4f}, "
        f"gap {gap:.6f}, phase clashes {hits}/31"
    )
    assert axial > 0.08 and gap > 0
    if engaged:
        assert radial > 0.03 and hits and gap < 0.01
    else:
        assert radial < -0.1 and not hits and gap > 0.1


def brake_clear(coupling, runner, shoe_gap):
    centers = np.linalg.norm(
        coupling.mesh.getTranslation() - runner.mesh.getTranslation()
    )
    return centers >= coupling.radius + runner.radius or shoe_gap > 0.06


def check(scene, samples):
    drive = Surface(scene, "drive", "brass", 80)
    coupling = Surface(scene, "coupling", "gold", 60)
    runner = Surface(scene, "runner", "brass", 160)
    transfer = Surface(scene, "transfer", "brass", 20)
    minutes = Surface(scene, "counter", "gold", 30)
    pinion = Surface(scene, "hourClutch", "brass", 43)
    hours = Surface(scene, "hourRecorder", "steel", 72)
    controls = samples["controls"]
    frames = samples["frames"]
    for a, b in (
        (drive, coupling),
        (coupling, runner),
        (transfer, minutes),
        (pinion, hours),
    ):
        mesh_control(a, b, frames["resume"], True)
        mesh_control(a, b, frames["held"], b is not runner)

    # Match only the dark shoe, not the lower yoke, stud or lever.
    shoe = Surface(scene, "brake", "dark", contact="brakeShoe")
    lock = Surface(scene, "hourLock", "brushed")
    rear = Surface(scene, "hammerFeet", "brushed")
    front = Surface(scene, "hourHammer", "polish")
    # Reapply the stopped brake while the coupling is entering. There
    # is still positive clearance, but the two functions conflict.
    for part in (coupling, runner):
        part.place(controls["start15"])
    shoe.place(frames["held"])
    forced_gap = distance(shoe.mesh, runner.mesh)
    assert forced_gap > 0 and not brake_clear(coupling, runner, forced_gap)
    print(f"Premature brake rejected at {forced_gap:.6f} clearance")

    pairs = {
        "drive": (drive, coupling),
        "clutch": (coupling, runner),
        "brake": (shoe, runner),
        "finger": (Surface(scene, "finger", "chrome"), transfer),
        "minutes": (transfer, minutes),
        "jumper": (Surface(scene, "minuteJumper", "polish"), minutes),
        "hours": (pinion, hours),
        "lock": (lock, hours),
        "seconds face": (rear, Surface(scene, "heart", "brushed")),
        "minutes face": (rear, Surface(scene, "minuteHeart", "brushed")),
        "hours face": (front, Surface(scene, "hourRecorder", "brushed")),
    }
    surfaces = {part for pair in pairs.values() for part in pair}
    data = defaultdict(dict)
    rows = [
        (label, p)
        for label, p in controls.items()
        if label.startswith(("start", "stop", "zero"))
    ]
    rows.extend(
        (label, p)
        for label, p in frames.items()
        if label in ("held", "resume", "lift")
        or label.startswith(("minuteStep", "partialReset"))
    )
    loaded = []
    for label, pose in rows:
        for surface in surfaces:
            surface.place(pose)
        rot = pose["rotation"]
        for hand, staff in (
            ("minutes", "counter"),
            ("hours", "hourRecorder"),
            ("sweep", "heart"),
        ):
            assert rot[hand] == rot[staff], (label, hand)
        for key, (a, b) in pairs.items():
            data[key][label] = distance(a.mesh, b.mesh)
        if label.startswith("minuteStep") and 0 < rot["counter"] <= minutes.pitch / 2:
            loaded.append(data["finger"][label])

        # Use tooth-tip envelopes to identify possible engagement, then
        # test the physical releases on this same pose. This also catches
        # an early brake or hammer even when it doesn't intersect the rim.
        overlap = (
            runner.radius
            + coupling.radius
            - np.linalg.norm(
                coupling.mesh.getTranslation() - runner.mesh.getTranslation()
            )
        )
        assert brake_clear(coupling, runner, data["brake"][label]), label
        if overlap > 0:
            assert data["lock"][label] > 0.15, label
            assert (
                min(data[key][label] for key in ("seconds face", "minutes face")) > 0.35
            ), label
        if label.startswith(("zero", "partialReset")):
            assert data["clutch"][label] > 0.1, label
            if min(data["seconds face"][label], data["minutes face"][label]) < 0.01:
                assert data["brake"][label] > 0.2, label
            if data["hours face"][label] < 0.01:
                assert data["lock"][label] > 0.2, label

    assert len(rows) == 391 and len(loaded) > 20 and max(loaded) < 0.0006, len(loaded)
    for key, trace in data.items():
        print(
            f"{key} over {len(trace)} poses, {min(trace.values()):.7f} to {max(trace.values()):.7f}"
        )
        # Rear and front hammer faces are deliberately seated at zero.
        # all_pairs.py measures any crossing of their working planes.
        if key.endswith("face"):
            assert min(trace.values()) >= 0, (key, min(trace, key=trace.get))
        else:
            assert min(trace.values()) > 0, (key, min(trace, key=trace.get))
        if key in ("drive", "minutes", "hours", "jumper"):
            assert max(trace.values()) < 0.01, (key, max(trace, key=trace.get))

    for label in ("start58", "stop0", "resume", "minuteStep359_64"):
        assert data["clutch"][label] < 0.002 and data["brake"][label] > 0.12, label
        assert data["lock"][label] > 0.2, label
    for label in ("stop58", "held", "lift", "zero0", "partialReset0"):
        assert data["clutch"][label] > 0.1 and data["brake"][label] < 0.002, label
        assert data["lock"][label] < 0.02, label
    for prefix, end in (("zero", 58), ("partialReset", 64)):
        labels = [prefix + str(i) for i in range(end + 1)]
        # The rear hammer stays down after Reset. The hour hammer rises
        # again and the lock takes over. Exercise both directions of return.
        for key in ("seconds face", "minutes face", "hours face"):
            assert data[key][labels[0]] > 0.35, key
            assert min(data[key][k] for k in labels) < 1e-5, key
        last = labels[-1]
        assert max(data[key][last] for key in ("seconds face", "minutes face")) < 1e-5
        assert data["hours face"][last] > 1 and data["lock"][last] < 0.02


if __name__ == "__main__":
    model = trimesh.load_scene(MODEL, process=False)
    poses = json.loads(subprocess.check_output(["node", POSES, "--minute"]))
    check(model, poses)
