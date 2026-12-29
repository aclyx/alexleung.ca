"""Standalone checks for the detached projection and exported escapement.

Run from the repository root with the assembly.py environment and SciPy
and Pillow. These use archived image controls, without reading a photograph.
"""

import unittest

import fcl
import numpy as np
import trimesh
from assembly import MODEL
from bank_registration import affine, bridge_controls, pts
from banking import PINS, surfaces
from fork_projection import (
    FEATURES,
    OBSERVED,
    OFFLINE,
    STONES,
    camera,
    geometry,
    metrics,
    project,
    regions,
)
from supports import links, pieces


def tip_centres(v, count):
    # The caseback flat gives two corners per tip. Using the outermost
    # bevel instead would bias the angle of the asymmetrical locking face.
    cap = v[v[:, 2] > v[:, 2].max() - 1e-6, :2]
    r = np.linalg.norm(cap, axis=1)
    tips = np.unique(cap[r > r.max() - 1e-6], axis=0)
    if len(tips) != 2 * count:
        raise ValueError(
            f"Expected {count} pairs of tip corners, got {len(tips)} points"
        )
    angles = np.sort(np.degrees(np.arctan2(tips[:, 1], tips[:, 0])) % 360)
    gaps = np.diff(np.r_[angles, angles[0] + 360])
    ends = gaps < 90 / count
    if np.any(ends == np.roll(ends, 1)):
        raise ValueError("Unpaired tip corners")
    centres = (angles[ends] + gaps[ends] / 2) % 360
    # Allow the float32 export error of an angular difference at r >= .56.
    np.testing.assert_allclose(
        np.diff(np.r_[centres, centres[0] + 360]) % 360, 360 / count, atol=0.001
    )
    return centres


def check_phase(long, short):
    a = tip_centres(long, 8)
    b = tip_centres(short, 8)
    advance = ((b[:, None] - a) % 360).min(axis=1)
    # Revision 66, four mounted picks. Regression envelope only.
    if not np.all((5.69 <= advance) & (advance <= 6.53)):
        raise ValueError(f"Unexpected short star advance {advance}")
    return advance


class ForkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene = trimesh.load_scene(MODEL, process=False)
        cls.xy, cls.parts = geometry(cls.scene)
        cls.cam, cls.shift = camera(cls.xy)

    def test_projection(self):
        # Include even the untagged web and the guard support which is
        # merged with the staff. Avoid an arbitrary fixed triangle count.
        total = sum(len(m.faces) for m in self.scene.subscene("fork").geometry.values())
        self.assertEqual(sum(len(faces) for *_, faces in self.parts), total)
        error = np.c_[self.xy, np.ones(4)] @ self.cam - OBSERVED
        rms = np.sqrt(np.mean(np.sum(error**2, axis=1)))
        self.assertLess(rms, 4)
        print("Fork", total, "triangles, fit RMS px", round(rms, 3))
        for sign in (0, -1, 1):
            mask, counts = project(self.parts, self.cam, self.shift, sign)
            point, area = metrics(mask)
            self.assertEqual(set(counts), set(FEATURES))
            # Loose lower bounds well below the smallest raster over the
            # three signs. A line or isolated pixel should not suffice.
            self.assertGreater(min(counts.values()), 100)
            self.assertGreater(area, 500)
            self.assertGreater(mask.sum(), 12000)
            print(
                "sign, area, tail end and area", sign, mask.sum(), point, area, counts
            )

    def test_neck_edges(self):
        # Independent edges of the dark connected fork at gray 195,
        # native DTK 27, above the old free-end crop. The camera still
        # uses only the staff and three jewel tips.
        observed, _, _ = regions(OFFLINE)
        cam, shift = camera(self.xy, observed)
        picks = np.array(
            [
                [585, 612],
                [582, 609],
                [580, 607],
                [578, 604],
                [576, 602],
                [574, 600],
                [574, 597],
                [572, 595],
            ]
        )

        def check(parts):
            mask, _ = project(parts, cam, shift, 0, OFFLINE)
            edges = np.array(
                [np.flatnonzero(mask[y, :620])[[0, -1]] for y in range(382, 406, 3)]
            )
            errors = np.abs(edges - picks)
            print("Neck edge mean, max errors, px", errors.mean(0), errors.max(0))
            # The far bank limits the sweep of the left edge. Test the
            # mean across both sides, with a separate right-edge bound.
            self.assertLess(errors.mean(), 4)
            self.assertLess(errors[:, 1].mean(), 2)
            self.assertLessEqual(errors.max(), 9)

        check(self.parts)
        # Straighten the bend by displacing the middle of the tail.
        # Keep the tip and the controls fixed.
        straight = []
        for tag, xy, z, faces in self.parts:
            if tag == "forkTail":
                radius = np.linalg.norm(xy, axis=1)
                w = np.maximum(0, 1 - abs(radius - 0.79) / 0.31)
                xy = xy + w[:, None] * ([11, 0] @ np.linalg.inv(cam[:2]))
            straight.append((tag, xy, z, faces))
        with self.assertRaises(AssertionError):
            check(straight)

    def test_installed_pin_positions(self):
        # The two pins never enter the camera fit. A loose-only solution
        # that turns the tail by -0.14 rad needs the same turn on both
        # pins to keep the bank angles. Test it on installed views.
        origin, parts = surfaces()
        controls = bridge_controls()
        centers = np.array([parts[tag].bounds.mean(0)[:2] for tag in PINS])

        def misses(angle):
            c, s = np.cos(angle), np.sin(angle)
            trial = (centers - origin[:2]) @ [[c, s], [-s, c]] + origin[:2]
            errors = []
            for i in (28, 31, 34, 36, 46):
                row = pts[i]
                for count in (4, 5):
                    cam = affine(controls[:count], row[:count])
                    delta = np.c_[trial, np.ones(2)] @ cam - row[-2:]
                    errors.append(np.linalg.norm(delta, axis=1))
            return np.mean(errors, 0)

        current, trial = misses(0), misses(-0.14)
        print("Mean pin misses at reference resolution", current, trial)
        self.assertTrue(np.all(current < 2))
        self.assertTrue(np.all(trial > 6))

    def test_free_end(self):
        # Native PDF image 044. Fit only the staff and three stones.
        # The planar distal mask has 411–481 pixels across thresholds
        # 175/195/215, ending near (567.5, 429). Test excess metal and
        # vertical overrun separately from the remaining lateral miss.
        observed, _, _ = regions(OFFLINE)
        cam, shift = camera(self.xy, observed)

        def check(parts):
            mask, _ = project(parts, cam, shift, 0, OFFLINE)
            point, area = metrics(mask)
            self.assertTrue(411 <= area <= 481, f"tail area {area}")
            self.assertLessEqual(abs(point[1] - 429), 7)
            self.assertLess(np.linalg.norm(point - [567.5, 429]), 12)

        check(self.parts)
        # Extend just the distal metal. The fit, staff and working
        # stones stay fixed, so a refit cannot hide the extra length.
        stretched = []
        for tag, xy, z, faces in self.parts:
            if tag == "forkTail":
                radii = np.linalg.norm(xy, axis=1)
                extra = np.clip((radii - 1.30) / 0.08, 0, 1)
                xy = xy * (1 + 0.07 * extra[:, None])
            stretched.append((tag, xy, z, faces))
        with self.assertRaisesRegex(AssertionError, "tail area"):
            check(stretched)

    def test_wrong_tags(self):
        bad = self.scene.copy()
        metadata = [
            data["metadata"]
            for (group, _), data in bad.graph.transforms.edge_data.items()
            if group == "fork"
        ]
        guard = next(m for m in metadata if m.get("contact") == "guard")
        del guard["contact"]
        with self.assertRaisesRegex(ValueError, "guard"):
            geometry(bad)
        guard["contact"] = "middle"
        with self.assertRaisesRegex(ValueError, "middle"):
            geometry(bad)

    def test_lost_feature(self):
        for missing in FEATURES:
            with self.subTest(missing=missing):
                # Leave the tag and all four fitted points intact, but
                # move only the feature under test outside the camera.
                broken = [
                    (tag, xy + 50 if tag == missing else xy, z, faces)
                    for tag, xy, z, faces in self.parts
                ]
                with self.assertRaisesRegex(ValueError, missing):
                    project(broken, self.cam, self.shift, 0)

    def test_rigid_groups(self):
        for group in ("escape", "fork"):
            solids = pieces(self.scene.subscene(group))[group]
            worst = max(link[5] for link in links(solids))
            self.assertLess(worst, 1e-5, group)
            print(group, len(solids), "solid ranges, largest joint gap", worst)

    def test_pivot_engagement(self):
        # verify.mjs checks radial rays at one plane per bearing. Also
        # measure how far the actual polished ends enter the ruby sleeves.
        def ranges(group, material):
            origin = self.scene.graph[group][0][:3, 3]
            for key, _, obj, lo, hi in pieces(self.scene.subscene(group))[group]:
                if self.scene.geometry[key].visual.material.name == material:
                    obj.setTranslation(origin)
                    yield obj, lo + origin, hi + origin

        supports = {
            group: list(ranges(group, "ruby")) for group in ("plate", "escapeBridge")
        }
        for staff in ("escape", "fork"):
            axis = self.scene.graph[staff][0][:2, 3]
            ends = sorted(ranges(staff, "polish"), key=lambda p: p[1][2])
            for holder, (tip, lo, hi) in zip(supports, ends, strict=True):
                # The lower ruby also has a thin decorative rim. Select
                # the closest coaxial surface to the rotating journal.
                matches = []
                for jewel, a, b in supports[holder]:
                    if np.linalg.norm((a[:2] + b[:2]) / 2 - axis) > 0.01:
                        continue
                    gap = fcl.distance(
                        tip, jewel, fcl.DistanceRequest(), fcl.DistanceResult()
                    )
                    overlap = min(hi[2], b[2]) - max(lo[2], a[2])
                    matches.append((gap, overlap))
                self.assertTrue(matches, (staff, holder))
                gap, overlap = min(matches)
                self.assertTrue(0.01 < gap < 0.03, (staff, holder, gap))
                self.assertGreater(overlap, 0.1 if holder == "plate" else 0.02)
                print(staff, holder, "overlap and gap", *np.round([overlap, gap], 6))

    def test_working_levels(self):
        # Read live contact geometry in each staff frame. The axial
        # intervals constrain possible contacts, not their timing.
        v = {}
        for n in self.scene.graph.nodes_geometry:
            group = self.scene.graph.transforms.parents[n]
            if group not in ("escape", "fork", "roller"):
                continue
            meta = self.scene.graph.transforms.edge_data[group, n]["metadata"]
            tag = meta.get("contact")
            if not tag:
                continue
            self.assertNotIn(tag, v)
            t, g = self.scene.graph[n]
            mesh = self.scene.geometry[g].copy().apply_transform(t)
            if tag in STONES:
                self.assertEqual(group, "fork")
                self.assertEqual(mesh.visual.material.name, "ruby")
            if tag in ("long", "short", "escapePinion"):
                self.assertEqual(group, "escape")
            v[tag] = mesh.vertices - np.r_[self.scene.graph[group][0][:2, 3], 0]
        lo = {k: q[:, 2].min() for k, q in v.items()}
        hi = {k: q[:, 2].max() for k, q in v.items()}
        self.assertLess(hi["long"], lo["short"])
        self.assertLess(hi["short"], lo["escapePinion"])
        self.assertLess(hi["long"], lo["middle"])
        for a, b in (
            ("long", "entry"),
            ("long", "exit"),
            ("long", "direct"),
            ("short", "middle"),
            ("guard", "safety"),
            ("hornLeft", "pin"),
            ("hornRight", "pin"),
        ):
            overlap = min(hi[a], hi[b]) - max(lo[a], lo[b])
            self.assertGreater(overlap, 0, (a, b))
            print(a, b, "axial overlap", round(overlap, 5))
        for tag in ("long", "short", "escapePinion"):
            radius = np.linalg.norm(v[tag][:, :2], axis=1).max()
            print(tag, "radius and z", *np.round([radius, lo[tag], hi[tag]], 6))
        tip_centres(v["escapePinion"], 13)
        advance = check_phase(v["long"], v["short"])
        print("short star lead (deg)", np.round(advance, 4))
        # Same radii, levels, and tooth counts but the two stars lose phase.
        tilted = v["short"].copy()
        a = np.deg2rad(3)
        c, s = np.cos(a), np.sin(a)
        tilted[:, :2] = tilted[:, :2] @ np.array([[c, s], [-s, c]])
        with self.assertRaisesRegex(ValueError, "advance"):
            check_phase(v["long"], tilted)


if __name__ == "__main__":
    unittest.main()
