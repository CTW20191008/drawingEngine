import math
import unittest

from asset_gen.geom.cell import Cell
from asset_gen.primitives.capsule import _stadium_points, bent_limb, capsule, capsule_between
from asset_gen.primitives.digit_row import digit_row, finger_fan
from asset_gen.primitives.highlight import highlight
from asset_gen.primitives.poly import poly


class _Draw:
    def __init__(self):
        self.ops = []

    def rounded_rectangle(self, *a, **k):
        self.ops.append(("rr", a, k))

    def polygon(self, *a, **k):
        self.ops.append(("poly", a, k))

    def ellipse(self, *a, **k):
        self.ops.append(("ellipse", a, k))

    def line(self, *a, **k):
        self.ops.append(("line", a, k))


class CapsuleExtTests(unittest.TestCase):
    def test_stadium_points_are_closed_loop(self):
        pts = _stadium_points(0, 0, 100, 0, 10, cap_steps=8)
        self.assertGreaterEqual(len(pts), 8)
        # Roughly unit length horizontal → width ~100, height ~20
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        self.assertGreater(max(xs) - min(xs), 90)
        self.assertGreater(max(ys) - min(ys), 15)

    def test_capsule_angle_uses_polygon(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        capsule(draw, cell, (0, 0), 0.8, 0.25, (200, 150, 120), angle=45)
        kinds = [op[0] for op in draw.ops]
        self.assertIn("poly", kinds)
        self.assertNotIn("rr", kinds)

    def test_capsule_between_diagonal(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        capsule_between(draw, cell, (-0.5, -0.5), (0.5, 0.5), 0.2, (200, 150, 120))
        self.assertEqual(draw.ops[0][0], "poly")

    def test_bent_limb_draws_join_and_segments(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        bent_limb(draw, cell, (-0.5, -0.5), (0, 0), (0.5, 0.5), 0.3, (200, 150, 120))
        kinds = [op[0] for op in draw.ops]
        self.assertGreaterEqual(kinds.count("poly"), 2)
        self.assertGreaterEqual(kinds.count("ellipse"), 2)

    def test_highlight_has_no_outline(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        highlight(draw, cell, (0, 0), 0.2, (200, 150, 120))
        self.assertTrue(draw.ops)
        kwargs = draw.ops[0][2]
        self.assertNotIn("outline", kwargs)
        # blob with outline=False still may pass outline=None via keyword — check fill only ellipse
        self.assertEqual(draw.ops[0][0], "ellipse")

    def test_poly_smooth_false_keeps_vertex_count(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        pts = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
        poly(draw, cell, pts, (1, 2, 3), smooth=False)
        mapped = draw.ops[0][1][0]
        self.assertEqual(len(mapped), 4)

    def test_finger_fan_four_capsules(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        finger_fan(draw, cell, (200, 150, 120))
        self.assertEqual(sum(1 for op in draw.ops if op[0] == "rr"), 4)


if __name__ == "__main__":
    unittest.main()
