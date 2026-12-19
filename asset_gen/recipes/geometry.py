"""Geometry basics: point, line, surface, and solid."""

from ..colors import FILLS, INK
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, capsule_between, ground_shadow, poly

WHITE = (255, 255, 255)


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def recipe_point(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_point"]
    tick = mix(fill, INK, 0.28)
    ground_shadow(draw, cell, footprint_width=0.32, y=0.62)
    # Crosshair around a small dot, so a point does not read as a ball.
    poly(draw, cell, [(-0.38, 0.0), (0.38, 0.0)], tick, closed=False, smooth=False)
    poly(draw, cell, [(0.0, -0.4), (0.0, 0.4)], tick, closed=False, smooth=False)
    blob(draw, cell, (0.0, 0.0), 0.14, fill)
    blob(draw, cell, (-0.04, -0.04), 0.038, mix(fill, WHITE, 0.45), outline=False)


def recipe_line(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_line"]
    ground_shadow(draw, cell, footprint_width=0.74, y=0.7)
    capsule_between(draw, cell, (-0.64, 0.2), (0.64, -0.24), 0.12, fill)
    blob(draw, cell, (-0.64, 0.2), 0.095, mix(fill, INK, 0.1))
    blob(draw, cell, (0.64, -0.24), 0.095, mix(fill, INK, 0.1))


def recipe_surface(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_surface"]
    edge = mix(fill, INK, 0.24)
    ground_shadow(draw, cell, footprint_width=0.8, y=0.78)
    # Flat sheet in slight perspective, with a grid that follows the edges.
    nw, ne = (-0.34, -0.4), (0.68, -0.26)
    sw, se = (-0.68, 0.16), (0.34, 0.36)
    poly(draw, cell, [sw, nw, ne, se], fill, smooth=False)
    for t in (0.33, 0.66):
        poly(draw, cell, [_lerp(nw, ne, t), _lerp(sw, se, t)], edge, closed=False, smooth=False)
        poly(draw, cell, [_lerp(nw, sw, t), _lerp(ne, se, t)], edge, closed=False, smooth=False)
    blob(draw, cell, (-0.22, -0.16), (0.12, 0.05), mix(fill, WHITE, 0.34), outline=False)


def recipe_solid(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_solid"]
    top = mix(fill, WHITE, 0.3)
    side = mix(fill, INK, 0.18)
    ground_shadow(draw, cell, footprint_width=0.72, y=0.86)
    poly(draw, cell, [(-0.46, -0.1), (0.0, -0.38), (0.46, -0.1), (0.0, 0.18)], top, smooth=False)
    poly(draw, cell, [(-0.46, -0.1), (0.0, 0.18), (0.0, 0.62), (-0.46, 0.34)], fill, smooth=False)
    poly(draw, cell, [(0.0, 0.18), (0.46, -0.1), (0.46, 0.34), (0.0, 0.62)], side, smooth=False)
    blob(draw, cell, (-0.16, -0.16), (0.09, 0.04), mix(top, WHITE, 0.35), outline=False)
