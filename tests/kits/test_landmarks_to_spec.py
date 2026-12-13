import unittest

from asset_gen.kits.landmarks import landmarks_to_spec


class LandmarksToSpecTests(unittest.TestCase):
    def _cow_points(self, **overrides):
        points = {
            "head_center": (100, 100),
            "head_right": (200, 100),
            "head_bottom": (100, 210),
            "muzzle_center": (100, 170),
            "muzzle_right": (160, 170),
            "eye_left": (70, 95),
            "eye_right": (130, 95),
            "horn_left_base": (80, 45),
            "horn_left_tip": (75, 20),
            "horn_right_base": (120, 45),
            "horn_right_tip": (125, 20),
            "ear_left": (30, 100),
            "ear_right": (170, 100),
            "patch_center": (145, 90),
            "patch_edge": (180, 90),
        }
        points.update(overrides)
        return points

    def _pig_points(self):
        return {
            "head_center": (100, 100),
            "head_right": (190, 100),
            "head_bottom": (100, 180),
            "muzzle_center": (100, 145),
            "muzzle_right": (155, 145),
            "eye_left": (70, 105),
            "eye_right": (130, 105),
            # Ear base (on head) + tip (hanging), like cow horns.
            "ear_left_base": (55, 70),
            "ear_left_tip": (30, 150),
            "ear_right_base": (145, 70),
            "ear_right_tip": (170, 150),
        }

    def test_cow_horns_and_patch(self):
        spec = landmarks_to_spec(self._cow_points(), (300, 300), species="cow")
        self.assertEqual(spec["species"], "cow")
        self.assertEqual(len(spec["horns"]), 2)
        self.assertIn("patch", spec)
        self.assertEqual(spec["ears"][0]["style"], "oval")

    def test_pig_no_horns_flop_ears_ellipse(self):
        spec = landmarks_to_spec(self._pig_points(), (300, 300), species="pig")
        self.assertEqual(spec["species"], "pig")
        self.assertEqual(spec["horns"], [])
        self.assertNotIn("patch", spec)
        self.assertEqual(spec["ears"][0]["style"], "flop")
        self.assertIn("base", spec["ears"][0])
        self.assertIn("tip", spec["ears"][0])
        self.assertEqual(spec["head"]["fill"][0], 248)  # pinkish
        # Flat wide head (ry < rx=1), wider-than-tall snout.
        self.assertLess(spec["head"]["ry"], 1.0)
        self.assertGreaterEqual(spec["head"]["ry"], 0.62)
        self.assertGreater(spec["muzzle"]["rx"], spec["muzzle"]["ry"])
        # Cute tall eyes.
        self.assertGreater(spec["eyes"][0]["ry"], spec["eyes"][0]["rx"])


if __name__ == "__main__":
    unittest.main()
