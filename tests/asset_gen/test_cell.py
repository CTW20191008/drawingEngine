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
