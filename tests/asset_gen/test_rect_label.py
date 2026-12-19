import unittest

from PIL import Image, ImageDraw

from asset_gen.geom.cell import Cell
from asset_gen.primitives import label, rect, round_rect


class _Draw:
    def __init__(self):
        self.rounded = []
        self.polygons = []

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1):
        self.rounded.append((list(xy), radius, fill, outline, width))

    def polygon(self, xy, fill=None, outline=None, width=1):
        self.polygons.append((list(xy), fill, outline, width))


class _TextDraw:
    """Records ``text()`` calls with a fixed text bbox."""

    def __init__(self, tw=20, th=10):
        self.texts = []
        self.tw = tw
        self.th = th

    def textbbox(self, xy, text, font=None):
        return (0, 0, self.tw, self.th)

    def text(self, xy, text, fill=None, font=None):
        self.texts.append((xy, text, fill, font))


class RectLabelTests(unittest.TestCase):
    def setUp(self):
        self.cell = Cell.from_box((0, 0, 100, 100))
        self.draw = _Draw()

    def test_round_rect_maps_normalized_box(self):
        fill = (210, 168, 120)
        round_rect(self.draw, self.cell, (0.0, 0.1), (0.8, 0.4), 0.08, fill)
        xy, radius, got_fill, outline, width = self.draw.rounded[0]
        x0, y0 = self.cell.map_point(-0.4, -0.1)
        x1, y1 = self.cell.map_point(0.4, 0.3)
        self.assertEqual(xy, [x0, y0, x1, y1])
        self.assertEqual(got_fill, fill)
        self.assertEqual(radius, self.cell.map_radius(0.08))
        self.assertEqual(width, self.cell.stroke_width())

    def test_rect_draws_hard_corners(self):
        fill = (140, 196, 220)
        rect(self.draw, self.cell, -0.2, -0.1, 0.2, 0.1, fill, outline=False)
        points, got_fill, outline, width = self.draw.polygons[0]
        self.assertEqual(got_fill, fill)
        self.assertIsNone(outline)
        self.assertEqual(len(points), 4)

    def test_label_centers_unrotated_text_on_mapped_center(self):
        draw = _TextDraw(tw=20, th=10)
        fill = (40, 36, 32)
        label(draw, self.cell, "CAT", center=(0.0, 0.1), fill=fill)
        (x, y), text, got_fill, _font = draw.texts[0]
        cx, cy = self.cell.map_point(0.0, 0.1)
        self.assertEqual(text, "CAT")
        self.assertEqual(got_fill, fill)
        # Text origin is offset so the glyph bbox is centered on the mapped point.
        self.assertAlmostEqual(x, cx - 10)
        self.assertAlmostEqual(y, cy - 5)

    def test_label_rotates_when_image_is_available(self):
        image = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw._image = image
        label(draw, Cell.from_box((0, 0, 200, 200)), "CAT", fill=(255, 0, 0), rotate=90)
        self.assertTrue(any(pixel[0] > 0 for pixel in image.getdata()))


if __name__ == "__main__":
    unittest.main()
