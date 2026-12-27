"""Negative controls for the banking exception, run from the repository root."""

import unittest

import trimesh

from assembly import MODEL
from shoulder import load, sweep


class ShoulderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene = trimesh.load_scene(MODEL, process=False)

    def test_other_bridge_surface(self):
        # Add a ledge just under the nose at rest. Even a *positive* gap
        # that would pass for the eccentric must fail for this surface.
        for gap in (0.003, -0.01):
            with self.subTest(gap=gap):
                scene = self.scene.copy()
                ledge = trimesh.creation.box(extents=[0.15, 0.15, 0.4])
                ledge.apply_translation([1.855, -9.64, 2.2 - gap])
                ledge.visual = trimesh.visual.TextureVisuals(
                    material=trimesh.visual.material.PBRMaterial(name="steel")
                )
                scene.add_geometry(
                    ledge, parent_node_name="bridge", metadata={"contact": "ledge"}
                )
                parts = load(scene, True)
                with self.assertRaisesRegex(AssertionError, "nose vs other bridge"):
                    next(sweep(parts, [0.0]))

    def test_banking_tags(self):
        for tag, wrong in [
            ("carrierNose", "bridgeEccentric"),
            ("bridgeEccentric", "carrierNose"),
        ]:
            scene = self.scene.copy()
            meta = next(
                data["metadata"] for data in scene.graph.transforms.edge_data.values()
                if data.get("metadata", {}).get("contact") == tag
            )
            del meta["contact"]
            with self.assertRaisesRegex(AssertionError, tag):
                load(scene, True)
            meta["contact"] = wrong
            with self.assertRaisesRegex(AssertionError, wrong):
                load(scene, True)

    def test_same_finish_wrong_solid(self):
        # Both steel batches cover the reference XY. Only the flank carries
        # the contact, even though the cam body has the same parent and finish.
        scene = self.scene.copy()
        batches = [
            data["metadata"] for (parent, _), data in scene.graph.transforms.edge_data.items()
            if parent == "cam"
        ]
        flank = next(m for m in batches if m.get("contact") == "carrierCam")
        body = next(m for m in batches if "contact" not in m)
        body["contact"] = flank.pop("contact")
        with self.assertRaisesRegex(AssertionError, "carrierCam"):
            load(scene, True)


if __name__ == "__main__":
    unittest.main()
