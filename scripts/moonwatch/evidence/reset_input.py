"""Direct lower input, bridge slot and release timing in the exported 3861.

Run at the repository root. Small positive distances stand for contact.
The 501 positions include a deliberately blocked bolt as a negative control.
"""

import json
import subprocess

import numpy as np
import trimesh
from shapely.geometry import LineString, MultiLineString
from chrono_bridge import MODEL, axis, body, distance, solids

DRIVER = """
import {advance,initialClock,pose,push,resetTime} from './src/features/moonwatch/mechanism.ts';
const c = initialClock(36);
push(c,"toggle",0); advance(c,62000); push(c,"toggle",62000); advance(c,63000);
push(c,"reset",63000);
console.log(JSON.stringify(Array.from({length:501}, (_,i)=>{
  advance(c,63000+1000*resetTime(i/500));
  const {translation:t,rotation:r}=pose(c);
  return [t.lowerPusherRod,t.lowerLever,t.hammerBolt,t.hourSlide,r.hammer]
})));
"""


def move(mesh, xy, pivot, angle=0):
    c, s = np.cos(angle), np.sin(angle)
    rot = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    mesh.setRotation(rot)
    mesh.setTranslation(np.r_[xy, 0] - rot @ np.r_[pivot, 0])


def section(deck, height, center, normal):
    lines = trimesh.intersections.mesh_plane(deck, [0, 0, 1], [0, 0, height])
    ray = LineString([center - normal, center + normal])
    hits = MultiLineString(lines[:, :, :2].tolist()).intersection(ray)
    points = [(np.asarray(p.coords[0]) - center) @ normal for p in hits.geoms]
    return min(x for x in points if x > 0) - max(x for x in points if x < 0)


def check():
    scene = trimesh.load_scene(MODEL, process=False)
    states = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", DRIVER])
    )
    assert len(states) == 501
    rod0, end0, bolt0, slide0, _ = states[0]

    assert np.allclose(
        [rod0, end0, bolt0],
        [axis(scene, k) for k in ("lowerPusherRod", "lowerLever", "hammerBolt")],
    )
    (end,) = solids(scene, "lowerLever")
    (head,) = solids(scene, "lowerPusherRod", "polish")
    (shaft,) = solids(scene, "hammerBolt", "steel")
    (shoulder,) = solids(scene, "hammerBolt", "chrome")
    assert end.bounds[0, 2] > 0.2 and end.bounds[1, 2] < 0.5
    n = np.array(rod0) / np.linalg.norm(rod0)
    radial = end.vertices[:, :2] @ n
    # Check the actual bearing area on the broad end, not just one point.
    seat = end.vertices[radial > radial.max() - 1e-5]
    assert len(seat) >= 4 and np.ptp(seat[:, 2]) > 0.17
    assert np.ptp(seat[:, :2] @ [n[1], -n[0]]) > 0.40
    for p in seat:
        assert np.hypot(p[:2] @ [n[1], -n[0]], p[2] - head.bounds[:, 2].mean()) < 0.89
    assert 0.0049 < (head.vertices[:, :2] @ n).min() - radial.max() < 0.0051
    assert shaft.bounds[0, 2] < end.bounds[0, 2] and shaft.bounds[1, 2] > 3.19
    # DTK 15 candidate. The broad shoulder spans 61–63 of about 329 px.
    assert 0.175 < shoulder.extents[2] / shaft.extents[2] < 0.205
    assert len(list(solids(scene, "boltGuide"))) == 3, "unexpected slot insert"
    assert max(m.bounds[1, 2] for m in solids(scene, "lowerPusherRod")) < 0.6

    def group(k):
        return trimesh.util.concatenate(list(solids(scene, k)))

    deck = group("bridge")
    direction = np.array(states[250][2]) - bolt0
    direction /= np.linalg.norm(direction)
    normal = np.array([-direction[1], direction[0]])
    mid = bolt0 + direction * 0.39
    bore = section(deck, 1.26, mid, normal)
    mouth = section(deck, 1.332, mid, normal)
    print(f"Slot section {bore:.5f}, mouth {mouth:.5f}")
    assert 0.199 < bore < 0.206 and 0.85 < mouth < 0.93
    b, guide, ramp, stop, button, slide = map(
        body,
        (group("hammerBolt"), deck, end, group("hammer"), head, group("hourSlide")),
    )
    frozen = body(group("hammerBolt"))
    pin = body(next(iter(solids(scene, "lowerPusherRod", "chrome"))))
    gaps = []
    for rod, tip, bolt, fold, angle in states:
        assert np.allclose(np.subtract(rod, rod0), tip, rtol=0, atol=1e-10)
        move(b, bolt, bolt0)
        move(ramp, tip, end0)
        move(button, rod, rod0)
        move(pin, rod, rod0)
        move(slide, fold, axis(scene, "hourSlide"))
        move(stop, axis(scene, "hammer"), axis(scene, "hammer"), angle)
        gaps.append(
            [
                distance(b, ramp),
                distance(b, guide),
                distance(ramp, button),
                distance(stop, b),
                distance(stop, frozen),
                distance(pin, slide),
                distance(ramp, frozen),
            ]
        )
    low, high = np.min(gaps, axis=0), np.max(gaps, axis=0)
    for label, x, y in zip(
        ("ramp", "slot", "seat", "hook", "blocked hook", "slide", "blocked ramp"),
        low,
        high,
    ):
        print(f"{label} {x:.7f}–{y:.7f}")
    assert low[0] > 0.0049 and high[0] < 0.0052
    # Use the full-stroke limit from assembly.py. Facets vary the radial gap.
    assert low[1] > 0.006 and high[1] < 0.009
    assert low[2] > 0.0048 and high[2] < 0.0052
    assert low[3] > 0 and low[4] <= 0 and low[6] <= 0
    assert 0.006 < low[5] < 0.009 and high[5] > 0.55
    blocked = np.flatnonzero(np.asarray(gaps)[:, 4] <= 0)
    first_slide = next(
        i
        for i, s in enumerate(states)
        if np.linalg.norm(np.subtract(s[3], slide0)) > 1e-6
    )
    assert 0 < blocked[0] < first_slide
    print(
        f"Blocked bolt clips hammer in {len(blocked)} samples, first {blocked[0]}, slide starts {first_slide}"
    )


if __name__ == "__main__":
    check()
