"""Flat shape stickers for the shapes cards."""

import math

from ..colors import FILLS
from ..draw_common import center_of
from ..geom.cell import Cell
from ..primitives import blob, ground_shadow, poly


def _regular(sides, radius, rotation=-math.pi / 2):
    return [
        (
            radius * math.cos(rotation + i * 2 * math.pi / sides),
            radius * math.sin(rotation + i * 2 * math.pi / sides),
        )
        for i in range(sides)
    ]


def _star(outer=0.62, inner=0.26, points=5):
    coords = []
    for i in range(points * 2):
        radius = outer if i % 2 == 0 else inner
        angle = -math.pi / 2 + i * math.pi / points
        coords.append((radius * math.cos(angle), radius * math.sin(angle)))
    return coords


def _heart():
    pts = []
    for i in range(28):
        t = i / 28 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((x / 28, y / 28 + 0.04))
    return pts


def _cross():
    a, b = 0.2, 0.58
    return [
        (-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a),
        (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a),
    ]


def _moon_crescent(outer=0.56, inner=0.48, shift=0.2, samples=28):
    """Classic moon crescent: outer disk minus an offset disk, horns up and down."""
    # Intersection of circle (0,0,outer) and (shift,0,inner).
    x = (shift * shift + outer * outer - inner * inner) / (2 * shift)
    y = math.sqrt(max(0.0, outer * outer - x * x))
    a0 = math.atan2(y, x)
    a1 = math.atan2(-y, x)
    # Outer arc goes the long way, through the left side.
    outer_pts = []
    start = a0
    end = a1 + 2 * math.pi
    for i in range(samples + 1):
        ang = start + (end - start) * i / samples
        outer_pts.append((outer * math.cos(ang), outer * math.sin(ang)))
    b0 = math.atan2(-y, x - shift)
    b1 = math.atan2(y, x - shift)
    # Inner edge is the arc that stays inside the outer disk (through the left).
    inner_pts = []
    start = b0
    end = b1 - 2 * math.pi
    for i in range(samples + 1):
        ang = start + (end - start) * i / samples
        inner_pts.append((shift + inner * math.cos(ang), inner * math.sin(ang)))
    # Shift left so the crescent sits nearer the cell center.
    return [(px - 0.08, py) for px, py in outer_pts + inner_pts]


def _paint(draw, box, item_id, paint):
    fill = FILLS[item_id]
    cell = Cell.from_box(box)
    cx, cy, radius = center_of(box, 0.62)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.86)
    paint(draw, cell, fill, cx, cy, radius)


def recipe_circle(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        blob(draw, cell, (0, 0), 0.58, fill)

    _paint(draw, box, "item_circle", paint)


def recipe_square(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, [(-0.48, -0.48), (0.48, -0.48), (0.48, 0.48), (-0.48, 0.48)], fill, smooth=False)

    _paint(draw, box, "item_square", paint)


def recipe_triangle(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, [(0, -0.58), (0.56, 0.46), (-0.56, 0.46)], fill, smooth=False)

    _paint(draw, box, "item_triangle", paint)


def recipe_rectangle(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, [(-0.62, -0.36), (0.62, -0.36), (0.62, 0.36), (-0.62, 0.36)], fill, smooth=False)

    _paint(draw, box, "item_rectangle", paint)


def recipe_star(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, _star(), fill, smooth=False)

    _paint(draw, box, "item_star", paint)


def recipe_heart(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, _heart(), fill, smooth=True)

    _paint(draw, box, "item_heart", paint)


def recipe_oval(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        blob(draw, cell, (0, 0), (0.64, 0.4), fill)

    _paint(draw, box, "item_oval", paint)


def recipe_diamond(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, [(0, -0.62), (0.46, 0), (0, 0.62), (-0.46, 0)], fill, smooth=False)

    _paint(draw, box, "item_diamond", paint)


def recipe_pentagon(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, _regular(5, 0.6), fill, smooth=False)

    _paint(draw, box, "item_pentagon", paint)


def recipe_hexagon(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, _regular(6, 0.58, rotation=0), fill, smooth=False)

    _paint(draw, box, "item_hexagon", paint)


def recipe_crescent(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, _moon_crescent(), fill, smooth=False)

    _paint(draw, box, "item_crescent", paint)


def recipe_cross(draw, box):
    def paint(draw, cell, fill, cx, cy, radius):
        poly(draw, cell, _cross(), fill, smooth=False)

    _paint(draw, box, "item_cross", paint)
