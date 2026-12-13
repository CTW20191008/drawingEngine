import unittest

from asset_gen.kits.face_front import render_face_front
from asset_gen.kits.pig_sculpt import default_pig_spec
from PIL import Image, ImageDraw


class PigSculptTests(unittest.TestCase):
    def test_default_free_ears(self):
        spec = default_pig_spec()
        self.assertEqual(spec["mode"], "sculpt")
        self.assertTrue(spec["ears"][0]["free"])
        self.assertLess(spec["head"]["ry"], 1.0)

    def test_render_default(self):
        spec = default_pig_spec()
        img = Image.new("RGB", (256, 256), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw._image = img
        render_face_front(draw, (20, 20, 216, 216), spec)


if __name__ == "__main__":
    unittest.main()
