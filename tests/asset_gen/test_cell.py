import unittest
from asset_gen.geom.cell import Cell
from asset_gen.style import tokens

class CellTests(unittest.TestCase):
    def test_map_center_near_optical_center(self):
        cell = Cell.from_box((100, 100, 200, 200))
        x, y = cell.map_point(0, 0)
        self.assertAlmostEqual(x, 200, delta=1)
        # optical bias pushes content center slightly up (above geometric center) in Pillow Y
        self.assertLess(y, 200)

    def test_unit_square_stays_inside_safe_inset(self):
        cell = Cell.from_box((0, 0, 100, 100))
        minx, miny, maxx, maxy = cell.content_bounds()
        for nx, ny in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            x, y = cell.map_point(nx, ny)
            self.assertGreaterEqual(x, minx - 0.5)
            self.assertLessEqual(x, maxx + 0.5)
            self.assertGreaterEqual(y, miny - 0.5)
            self.assertLessEqual(y, maxy + 0.5)

    def test_shadow_bbox_inside_panel(self):
        cell = Cell.from_box((0, 0, 100, 100))
        bbox = cell.shadow_bbox(footprint_width=0.5, y=0.75)
        self.assertTrue(cell.panel_contains_bbox(bbox))

    def test_box_center_maps_to_min_side_placement(self):
        cases = (
            ((75.0, 75.0, 630.0, 630.0), 0.7),
            ((204.8, 179.2, 870.4, 921.6), 0.64),
        )
        for box, scale in cases:
            cell = Cell.from_box(box)
            nx, ny, nr = cell.box_center(scale)
            x, y, w, h = box
            expected = (x + w / 2.0, y + h / 2.0 + h * 0.02, min(w, h) * scale / 2.0)
            px, py = cell.map_point(nx, ny)
            self.assertAlmostEqual(px, expected[0])
            self.assertAlmostEqual(py, expected[1])
            self.assertAlmostEqual(cell.map_radius(nr), expected[2])

    def test_thinner_stroke_maps_to_old_integer_pixel_formulas(self):
        cases = (
            ((75.0, 75.0, 630.0, 630.0), 0.82, 0.045, 4, 2),
            ((204.8, 179.2, 870.4, 921.6), 0.82, 0.045, 4, 2),
            ((75.0, 75.0, 630.0, 630.0), 0.86, 0.04, 4, 2),
            ((204.8, 179.2, 870.4, 921.6), 0.86, 0.04, 4, 2),
            ((75.0, 75.0, 630.0, 630.0), 0.9, 0.07, 5, 4),
            ((204.8, 179.2, 870.4, 921.6), 0.9, 0.07, 5, 4),
        )
        for box, scale, ratio, minimum, thinner_minimum in cases:
            cell = Cell.from_box(box)
            _, _, radius = cell.box_center(scale)
            stroke = max(minimum, int(cell.map_radius(radius) * ratio))
            expected = max(thinner_minimum, stroke - 1)
            width = cell.thinner_stroke(
                cell.radius_stroke(radius, ratio, minimum=minimum),
                minimum=thinner_minimum,
            )
            self.assertEqual(max(1, int(round(cell.map_radius(width)))), expected)
