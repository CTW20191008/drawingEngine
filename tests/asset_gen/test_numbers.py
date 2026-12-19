import unittest

from PIL import Image, ImageDraw

from asset_gen.colors import FILLS
from asset_gen.draw_common import center_of
from asset_gen.recipes.numbers import _glyph, recipe_number


def _glyph_box(item_id):
    img = Image.new("RGB", (420, 420), (239, 230, 217))
    draw = ImageDraw.Draw(img)
    box = (30, 30, 360, 360)
    recipe_number(draw, box, item_id)
    ink = _glyph(FILLS[item_id])
    px = img.load()
    hits = [
        (x, y)
        for y in range(img.height)
        for x in range(img.width)
        if px[x, y] == ink
    ]
    xs = [p[0] for p in hits]
    ys = [p[1] for p in hits]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, center_of(box, 0.7)


class NumberGlyphCenteringTests(unittest.TestCase):
    def test_twenty_stays_centered(self):
        gx, gy, (cx, cy, _radius) = _glyph_box("item_twenty")
        self.assertAlmostEqual(gx, cx, delta=3)
        self.assertAlmostEqual(gy, cy, delta=4)

    def test_teens_are_centered_in_the_circle(self):
        for value in range(10, 20):
            item_id = {
                10: "item_ten",
                11: "item_eleven",
                12: "item_twelve",
                13: "item_thirteen",
                14: "item_fourteen",
                15: "item_fifteen",
                16: "item_sixteen",
                17: "item_seventeen",
                18: "item_eighteen",
                19: "item_nineteen",
            }[value]
            gx, _gy, (cx, _cy, _radius) = _glyph_box(item_id)
            self.assertAlmostEqual(gx, cx, delta=4, msg=item_id)
