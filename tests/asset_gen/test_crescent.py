import math
import unittest

from asset_gen.draw_common import mix
from asset_gen.geom.cell import Cell
from asset_gen.primitives.crescent import crescent, crescent_polygon
from asset_gen.primitives.stem_leaf import stem_leaf
from asset_gen.primitives.wedge import wedge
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


def _thickness(t):
    return 0.15 * (1 - 0.4 * t)


SPINE = [(-0.2, -0.8), (-0.4, -0.2), (0.0, 0.4), (0.3, 0.8)]


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class CrescentTests(unittest.TestCase):
    def setUp(self):
        self.cell = Cell.from_box((0, 0, 100, 100))
        self.draw = _Draw()

    def test_crescent_polygon_point_count(self):
        poly = crescent_polygon(SPINE, _thickness)
        self.assertGreaterEqual(len(poly), 16)

    def test_crescent_polygon_is_outer_plus_inner_ring(self):
        poly = crescent_polygon(SPINE, _thickness)
        self.assertEqual(len(poly) % 2, 0)
        n = len(poly) // 2
        start = _mid(poly[0], poly[-1])
        end = _mid(poly[n - 1], poly[n])
        self.assertAlmostEqual(start[0], SPINE[0][0], places=5)
        self.assertAlmostEqual(start[1], SPINE[0][1], places=5)
        self.assertAlmostEqual(end[0], SPINE[-1][0], places=5)
        self.assertAlmostEqual(end[1], SPINE[-1][1], places=5)
        self.assertAlmostEqual(_dist(poly[0], poly[-1]), 2 * _thickness(0), places=5)
        self.assertAlmostEqual(_dist(poly[n - 1], poly[n]), 2 * _thickness(1), places=5)

    def test_crescent_maps_ring_and_outlines(self):
        fill = (240, 200, 60)
        crescent(self.draw, self.cell, SPINE, _thickness, fill)
        mapped, got_fill, body_outline, _w = self.draw.polygons[0]
        self.assertIsNone(body_outline)
        # outline is a final pass over the same ring
        mapped2, edge_fill, outline, width = self.draw.polygons[-1]
        self.assertEqual(mapped2, mapped)
        self.assertIsNone(edge_fill)
        ring = crescent_polygon(SPINE, _thickness)
        self.assertEqual(mapped, [self.cell.map_point(x, y) for x, y in ring])
        self.assertEqual(got_fill, fill)
        self.assertEqual(outline, mix(fill, tokens.INK, 0.32))
        self.assertEqual(width, self.cell.stroke_width())
        self.assertEqual(self.draw.lines, [])
        self.assertEqual(len(self.draw.polygons), 2)

    def test_crescent_shade_band_and_highlight_stroke(self):
        fill = (240, 200, 60)
        shade = (180, 140, 40)
        highlight = (255, 245, 210)
        crescent(
            self.draw,
            self.cell,
            SPINE,
            _thickness,
            fill,
            shade=shade,
            highlight=highlight,
        )
        # body, shade, final outline
        self.assertEqual(len(self.draw.polygons), 3)
        self.assertIsNotNone(self.draw.polygons[-1][2])
        _mapped, shade_fill, shade_outline, _shade_width = self.draw.polygons[1]
        self.assertEqual(shade_fill, shade)
        self.assertIsNone(shade_outline)
        line, line_fill, line_width = self.draw.lines[0]
        self.assertGreaterEqual(len(line), 2)
        self.assertEqual(line_fill, highlight)
        self.assertEqual(line_width, max(1, int(round(self.cell.map_radius(0.03)))))


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


class WedgeTests(unittest.TestCase):
    def setUp(self):
        self.cell = Cell.from_box((0, 0, 100, 100))
        self.draw = _Draw()

    def test_wedge_insets_triangles_toward_centroid(self):
        tip, left, right = (0.0, -0.8), (-0.7, 0.6), (0.7, 0.6)
        rind = (20, 140, 70)
        flesh = (232, 72, 88)
        wedge(
            self.draw,
            self.cell,
            tip,
            left,
            right,
            [{"inset": 0.0, "fill": rind}, {"inset": 0.4, "fill": flesh}],
        )
        centroid = (
            (tip[0] + left[0] + right[0]) / 3,
            (tip[1] + left[1] + right[1]) / 3,
        )
        self.assertEqual(len(self.draw.polygons), 2)
        outer, outer_fill, outer_outline, outer_width = self.draw.polygons[0]
        inner, inner_fill, inner_outline, inner_width = self.draw.polygons[1]
        self.assertEqual(
            outer,
            [self.cell.map_point(*p) for p in (tip, left, right)],
        )
        self.assertEqual(
            inner,
            [
                self.cell.map_point(*_lerp(p, centroid, 0.4))
                for p in (tip, left, right)
            ],
        )
        self.assertEqual(outer_fill, rind)
        self.assertEqual(inner_fill, flesh)
        self.assertEqual(outer_outline, mix(rind, tokens.INK, 0.32))
        self.assertEqual(inner_outline, mix(flesh, tokens.INK, 0.32))
        self.assertEqual(outer_width, self.cell.stroke_width())
        self.assertEqual(inner_width, self.cell.stroke_width())


class StemLeafTests(unittest.TestCase):
    def setUp(self):
        self.cell = Cell.from_box((0, 0, 100, 100))
        self.draw = _Draw()

    def test_triangle_leaf_sits_on_stem_tip(self):
        anchor = (0.0, 0.2)
        stem_to = (0.05, -0.75)
        fill_stem = (110, 68, 40)
        fill_leaf = (46, 140, 78)
        stem_leaf(
            self.draw,
            self.cell,
            anchor,
            stem_to,
            leaf_style="triangle",
            fill_stem=fill_stem,
            fill_leaf=fill_leaf,
        )
        line, stem_fill, stem_width = self.draw.lines[0]
        self.assertEqual(line, [self.cell.map_point(*anchor), self.cell.map_point(*stem_to)])
        self.assertEqual(stem_fill, fill_stem)
        self.assertEqual(stem_width, max(2, self.cell.stroke_width() * 2))
        leaf, leaf_fill, leaf_outline, leaf_width = self.draw.polygons[0]
        dx = stem_to[0] - anchor[0]
        dy = stem_to[1] - anchor[1]
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        px, py = -uy, ux
        reach = 0.34
        back = 0.16
        expected = [
            (stem_to[0] - ux * back, stem_to[1] - uy * back),
            (stem_to[0] + px * reach, stem_to[1] + py * reach),
            (
                stem_to[0] + ux * back * 0.35 + px * reach * 0.25,
                stem_to[1] + uy * back * 0.35 + py * reach * 0.25,
            ),
        ]
        self.assertEqual(leaf, [self.cell.map_point(*p) for p in expected])
        self.assertEqual(leaf_fill, fill_leaf)
        self.assertEqual(leaf_outline, mix(fill_leaf, tokens.INK, 0.32))
        self.assertEqual(leaf_width, self.cell.stroke_width())
        self.assertEqual(self.draw.ellipses, [])

    def test_ellipse_leaf_is_axis_aligned_beside_the_tip(self):
        anchor = (0.0, 0.1)
        stem_to = (0.0, -0.8)
        fill_leaf = (46, 140, 78)
        stem_leaf(
            self.draw,
            self.cell,
            anchor,
            stem_to,
            leaf_style="ellipse",
            fill_stem=(90, 50, 30),
            fill_leaf=fill_leaf,
        )
        self.assertEqual(self.draw.polygons, [])
        bbox, got_fill, outline, width = self.draw.ellipses[0]
        reach = 0.34
        # Stem points straight up in Pillow space, so the left normal is +x.
        cx, cy = self.cell.map_point(stem_to[0] + reach * 0.55, stem_to[1])
        rx = self.cell.map_radius(reach * 0.7)
        ry = self.cell.map_radius(reach * 0.42)
        self.assertEqual(bbox, (cx - rx, cy - ry, cx + rx, cy + ry))
        self.assertEqual(got_fill, fill_leaf)
        self.assertEqual(outline, mix(fill_leaf, tokens.INK, 0.32))
        self.assertEqual(width, self.cell.stroke_width())

    def test_unknown_leaf_style_raises(self):
        with self.assertRaises(ValueError):
            stem_leaf(
                self.draw,
                self.cell,
                (0, 0),
                (0, -0.4),
                leaf_style="star",
                fill_stem=(1, 1, 1),
                fill_leaf=(2, 2, 2),
            )
