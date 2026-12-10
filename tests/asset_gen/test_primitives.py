import unittest

from asset_gen.draw_common import mix
from asset_gen.geom.cell import Cell
from asset_gen.primitives import blob, dots, ground_shadow, poly, ridge
from asset_gen.style import tokens


class _Draw:
    def __init__(self):
        self.ellipses = []
        self.polygons = []
        self.lines = []

    def ellipse(self, bbox, fill=None, outline=None, width=1):
        self.ellipses.append((tuple(bbox), fill, outline, width))

    def polygon(self, xy, fill=None, outline=None, width=1):
        self.polygons.append((list(xy), fill, outline, width))

    def line(self, xy, fill=None, width=1):
        self.lines.append((list(xy), fill, width))


class PrimitiveTests(unittest.TestCase):
    def setUp(self):
        self.cell = Cell.from_box((0, 0, 100, 100))
        self.draw = _Draw()

    def test_ground_shadow_uses_cell_bbox_and_token_fill(self):
        ground_shadow(self.draw, self.cell, footprint_width=0.5, y=0.78)
        bbox, fill, outline, _width = self.draw.ellipses[0]
        self.assertEqual(bbox, self.cell.shadow_bbox(footprint_width=0.5, y=0.78))
        self.assertEqual(fill, tokens.SHADOW_FILL)
        self.assertIsNone(outline)

    def test_blob_maps_ellipse_and_mixes_outline(self):
        fill = (240, 180, 40)
        blob(self.draw, self.cell, (0.2, -0.1), (0.5, 0.25), fill, outline=True)
        bbox, got_fill, outline, width = self.draw.ellipses[0]
        cx, cy = self.cell.map_point(0.2, -0.1)
        rx = self.cell.map_radius(0.5)
        ry = self.cell.map_radius(0.25)
        self.assertEqual(bbox, (cx - rx, cy - ry, cx + rx, cy + ry))
        self.assertEqual(got_fill, fill)
        self.assertEqual(outline, mix(fill, tokens.INK, 0.32))
        self.assertEqual(width, self.cell.stroke_width())

    def test_blob_scalar_radius_is_circle_without_outline(self):
        blob(self.draw, self.cell, (0, 0), 0.4, (255, 255, 255), outline=False)
        bbox, _fill, outline, _width = self.draw.ellipses[0]
        cx, cy = self.cell.map_point(0, 0)
        r = self.cell.map_radius(0.4)
        self.assertEqual(bbox, (cx - r, cy - r, cx + r, cy + r))
        self.assertIsNone(outline)

    def test_blob_accepts_explicit_outline_color(self):
        blob(self.draw, self.cell, (0, 0), 0.2, (10, 20, 30), outline=(1, 2, 3))
        _bbox, _fill, outline, width = self.draw.ellipses[0]
        self.assertEqual(outline, (1, 2, 3))
        self.assertEqual(width, self.cell.stroke_width())

    def test_poly_smooths_closed_path(self):
        fill = (1, 2, 3)
        pts = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
        poly(self.draw, self.cell, pts, fill, outline=True, closed=True)
        mapped, got_fill, outline, width = self.draw.polygons[0]
        self.assertGreater(len(mapped), len(pts))
        self.assertEqual(got_fill, fill)
        self.assertEqual(outline, mix(fill, tokens.INK, 0.32))
        self.assertEqual(width, self.cell.stroke_width())
        self.assertEqual(self.draw.lines, [])

    def test_poly_open_strokes_a_line(self):
        pts = [(-0.8, 0.2), (0.0, -0.4), (0.8, 0.2)]
        poly(self.draw, self.cell, pts, (9, 8, 7), outline=False, closed=False)
        mapped, fill, width = self.draw.lines[0]
        self.assertGreater(len(mapped), len(pts))
        self.assertEqual(mapped[0], self.cell.map_point(*pts[0]))
        self.assertEqual(mapped[-1], self.cell.map_point(*pts[-1]))
        self.assertEqual(fill, (9, 8, 7))
        self.assertEqual(width, self.cell.stroke_width())
        self.assertEqual(self.draw.polygons, [])

    def test_ridge_strokes_smoothed_path_at_norm_width(self):
        pts = [(-0.6, -0.2), (0.0, 0.3), (0.6, -0.1)]
        ridge(self.draw, self.cell, pts, (255, 240, 200), width_norm=0.03)
        mapped, fill, width = self.draw.lines[0]
        self.assertGreater(len(mapped), len(pts))
        self.assertEqual(mapped[0], self.cell.map_point(*pts[0]))
        self.assertEqual(mapped[-1], self.cell.map_point(*pts[-1]))
        self.assertEqual(fill, (255, 240, 200))
        self.assertEqual(width, max(1, int(round(self.cell.map_radius(0.03)))))

    def test_dots_without_seed_sit_on_centers(self):
        centers = [(0.1, 0.2), (-0.3, 0.4)]
        dots(self.draw, self.cell, centers, 0.05, (30, 20, 10), seed=None)
        r = self.cell.map_radius(0.05)
        self.assertEqual(len(self.draw.ellipses), 2)
        for (nx, ny), (bbox, fill, outline, _width) in zip(centers, self.draw.ellipses):
            cx, cy = self.cell.map_point(nx, ny)
            self.assertEqual(bbox, (cx - r, cy - r, cx + r, cy + r))
            self.assertEqual(fill, (30, 20, 10))
            self.assertIsNone(outline)

    def test_dots_seed_is_stable_and_shifts_centers(self):
        centers = [(0, 0), (0.2, -0.2), (-0.4, 0.3)]

        def bboxes(seed):
            draw = _Draw()
            dots(draw, self.cell, centers, 0.06, (20, 20, 20), seed=seed)
            return [item[0] for item in draw.ellipses]

        exact = []
        r = self.cell.map_radius(0.06)
        for nx, ny in centers:
            cx, cy = self.cell.map_point(nx, ny)
            exact.append((cx - r, cy - r, cx + r, cy + r))
        self.assertEqual(bboxes(7), bboxes(7))
        self.assertNotEqual(bboxes(7), exact)
