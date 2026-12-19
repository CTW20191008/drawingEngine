import unittest

from asset_gen.geom.cell import Cell
from asset_gen.parts import sticker, sticker_shadow, wheel, window_rect


class _Draw:
    def __init__(self):
        self.ellipses = []
        self.polygons = []

    def ellipse(self, bbox, fill=None, outline=None, width=1):
        self.ellipses.append((tuple(bbox), fill, outline, width))

    def polygon(self, xy, fill=None, outline=None, width=1):
        self.polygons.append((list(xy), fill, outline, width))


class PartTests(unittest.TestCase):
    def test_wheel_draws_tire_and_hub(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        wheel(draw, cell, (0.0, 0.4), radius=0.12)
        self.assertEqual(len(draw.ellipses), 2)

    def test_window_rect_is_a_hard_quad(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        window_rect(draw, cell, 0.0, 0.1, (140, 196, 220))
        self.assertEqual(len(draw.polygons[0][0]), 4)

    def test_sticker_shadow_sits_under_the_sticker_bottom(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        sticker_shadow(draw, cell, (0.0, 0.0), 0.5)
        (left, top, right, bottom), fill, outline, _ = draw.ellipses[0]
        cx, cy = cell.map_point(0.0, 0.0)
        r = cell.map_radius(0.5)
        self.assertEqual(fill, cell.tokens.SHADOW_FILL)
        self.assertIsNone(outline)
        self.assertAlmostEqual((top + bottom) / 2, cy + r * 0.835)
        self.assertAlmostEqual(right - left, r * 0.72 * 2)
        self.assertAlmostEqual(bottom - top, r * 0.115 * 2)

    def test_sticker_draws_shadow_disk_and_highlight(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        sticker(draw, cell, (0.0, 0.0), 0.5, (200, 60, 60))
        self.assertEqual(len(draw.ellipses), 3)
        self.assertEqual(draw.ellipses[0][1], cell.tokens.SHADOW_FILL)
        self.assertEqual(draw.ellipses[1][1], (200, 60, 60))
        self.assertIsNotNone(draw.ellipses[1][2])

    def test_sticker_without_shadow_skips_the_oval(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        sticker(draw, cell, (0.0, 0.0), 0.5, (200, 60, 60), shadow=False)
        self.assertEqual(len(draw.ellipses), 2)
        self.assertEqual(draw.ellipses[0][1], (200, 60, 60))
