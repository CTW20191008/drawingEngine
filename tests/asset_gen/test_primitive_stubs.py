import unittest

from asset_gen.draw_common import mix
from asset_gen.geom.cell import Cell
from asset_gen.primitives import capsule, checker_band, ring
from asset_gen.style import tokens


class _Draw:
    def __init__(self):
        self.ellipses = []
        self.rounded = []
        self.rectangles = []

    def ellipse(self, bbox, fill=None, outline=None, width=1):
        self.ellipses.append((tuple(bbox), fill, outline, width))

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1):
        self.rounded.append((tuple(xy), radius, fill, outline, width))

    def rectangle(self, xy, fill=None, outline=None, width=1):
        self.rectangles.append((tuple(xy), fill, outline, width))


class StubPrimitiveTests(unittest.TestCase):
    def setUp(self):
        self.cell = Cell.from_box((0, 0, 100, 100))
        self.draw = _Draw()

    def test_capsule_is_horizontal_stadium(self):
        fill = (240, 196, 60)
        capsule(self.draw, self.cell, (0.1, -0.2), 1.2, 0.4, fill, outline=True)
        bbox, radius, got_fill, outline, width = self.draw.rounded[0]
        cx, cy = self.cell.map_point(0.1, -0.2)
        half_length = self.cell.map_radius(0.6)
        half_thickness = self.cell.map_radius(0.2)
        self.assertEqual(
            bbox,
            (cx - half_length, cy - half_thickness, cx + half_length, cy + half_thickness),
        )
        self.assertAlmostEqual(radius, half_thickness, places=6)
        self.assertEqual(got_fill, fill)
        self.assertEqual(outline, mix(fill, tokens.INK, 0.32))
        self.assertEqual(width, self.cell.stroke_width())

    def test_capsule_vertical_swaps_axes_and_can_skip_outline(self):
        capsule(self.draw, self.cell, (0, 0), 1.0, 0.3, (10, 20, 30), outline=False, axis="y")
        bbox, radius, _fill, outline, _width = self.draw.rounded[0]
        cx, cy = self.cell.map_point(0, 0)
        half_length = self.cell.map_radius(0.5)
        half_thickness = self.cell.map_radius(0.15)
        self.assertEqual(
            bbox,
            (cx - half_thickness, cy - half_length, cx + half_thickness, cy + half_length),
        )
        self.assertAlmostEqual(radius, half_thickness, places=6)
        self.assertIsNone(outline)

    def test_ring_draws_outer_stroke_and_hub(self):
        fill = (36, 34, 32)
        hub_fill = (210, 202, 186)
        ring(self.draw, self.cell, (0.1, -0.2), 0.5, 0.2, fill, hub_fill, outline=True)
        outer, inner = self.draw.ellipses
        cx, cy = self.cell.map_point(0.1, -0.2)
        radius = self.cell.map_radius(0.5)
        hub = self.cell.map_radius(0.2)
        self.assertEqual(outer[0], (cx - radius, cy - radius, cx + radius, cy + radius))
        self.assertEqual(outer[1], fill)
        self.assertEqual(outer[2], mix(fill, tokens.INK, 0.32))
        self.assertEqual(outer[3], self.cell.stroke_width())
        self.assertEqual(inner[0], (cx - hub, cy - hub, cx + hub, cy + hub))
        self.assertEqual(inner[1], hub_fill)
        self.assertIsNone(inner[2])

    def test_ring_rejects_hub_that_covers_the_tire(self):
        with self.assertRaises(ValueError):
            ring(self.draw, self.cell, (0, 0), 0.4, 0.4, (0, 0, 0), (1, 1, 1))

    def test_checker_band_alternates_from_origin(self):
        fill_a = (36, 34, 32)
        fill_b = (248, 236, 160)
        checker_band(self.draw, self.cell, (-0.8, -0.2), (1.6, 0.4), 4, 2, fill_a, fill_b)
        self.assertEqual(len(self.draw.rectangles), 8)
        x0, y0 = self.cell.map_point(-0.8, -0.2)
        x1, y1 = self.cell.map_point(0.8, 0.2)
        cell_w = (x1 - x0) / 4
        cell_h = (y1 - y0) / 2
        first, second = self.draw.rectangles[0], self.draw.rectangles[1]
        below = self.draw.rectangles[4]
        self.assertEqual(first[0], (x0, y0, x0 + cell_w, y0 + cell_h))
        self.assertEqual(first[1], fill_a)
        self.assertEqual(second[1], fill_b)
        self.assertEqual(below[0], (x0, y0 + cell_h, x0 + cell_w, y0 + 2 * cell_h))
        self.assertEqual(below[1], fill_b)
