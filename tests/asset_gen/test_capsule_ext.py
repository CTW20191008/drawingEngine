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

    def _capsule_image(self, **kwargs):
        from PIL import Image, ImageDraw

        image = Image.new("RGB", (200, 200), (255, 255, 255))
        cell = Cell.from_box((0, 0, 200, 200))
        capsule_between(
            ImageDraw.Draw(image),
            cell,
            (-0.4, -0.4),
            (0.4, 0.4),
            0.18,
            (20, 20, 20),
            outline=False,
            **kwargs,
        )
        return image, cell

    def _axis_sample(self, image, cell):
        import math

        x0, y0 = cell.map_point(-0.4, -0.4)
        x1, y1 = cell.map_point(0.4, 0.4)
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1.0
        ux, uy = dx / length, dy / length
        nx, ny = -uy, ux

        def filled(x, y):
            ix, iy = int(round(x)), int(round(y))
            if not (0 <= ix < 200 and 0 <= iy < 200):
                return False
            return image.getpixel((ix, iy))[0] < 80

        def width_at(px, py):
            return sum(1 for step in range(-30, 31) if filled(px + nx * step, py + ny * step))

        beyond = sum(1 for step in range(1, 16) if filled(x1 + ux * step, y1 + uy * step))
        mid = width_at((x0 + x1) / 2, (y0 + y1) / 2)
        end = width_at(x1, y1)
        return beyond, mid, end

    def test_default_capsule_between_keeps_inward_caps(self):
        image, cell = self._capsule_image()
        beyond, mid, end = self._axis_sample(image, cell)
        self.assertEqual(beyond, 0, beyond)
        self.assertGreater(mid, 8, mid)
        self.assertLess(end, mid * 0.45, (end, mid))

    def test_outward_capsule_end_extends_beyond_the_shaft(self):
        image, cell = self._capsule_image(outward=True)
        beyond, mid, end = self._axis_sample(image, cell)
        self.assertGreater(beyond, 4, beyond)
        self.assertGreater(mid, 8, mid)
        self.assertGreater(end, mid * 0.70, (end, mid))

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
