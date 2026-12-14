"""Outdoor nature: tree, flower, leaf, grass."""

from ..colors import FILLS
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, ground_shadow, poly

WHITE = (255, 255, 255)
TRUNK = (140, 96, 58)


def recipe_tree(draw, box):
    cell = Cell.from_box(box)
    canopy = FILLS["item_tree"]
    ground_shadow(draw, cell, footprint_width=0.72, y=0.88)
    poly(draw, cell, [(-0.12, 0.18), (0.12, 0.18), (0.16, 0.72), (-0.16, 0.72)], TRUNK, smooth=False)
    blob(draw, cell, (-0.22, -0.02), (0.34, 0.3), canopy)
    blob(draw, cell, (0.24, 0.02), (0.32, 0.28), canopy)
    blob(draw, cell, (0.0, -0.32), (0.36, 0.32), canopy)
    blob(draw, cell, (-0.1, -0.28), 0.1, mix(canopy, WHITE, 0.35), outline=False)


def recipe_flower(draw, box):
    cell = Cell.from_box(box)
    petal = FILLS["item_flower"]
    center = (240, 188, 48)
    stem = (64, 140, 72)
    ground_shadow(draw, cell, footprint_width=0.45, y=0.88)
    poly(draw, cell, [(-0.04, 0.1), (0.04, 0.1), (0.04, 0.72), (-0.04, 0.72)], stem, smooth=False, outline=False)
    for cx, cy in ((0.0, -0.42), (0.28, -0.18), (0.18, 0.12), (-0.18, 0.12), (-0.28, -0.18)):
        blob(draw, cell, (cx, cy), 0.18, petal)
    blob(draw, cell, (0.0, -0.1), 0.16, center)
    blob(draw, cell, (-0.05, -0.14), 0.05, mix(center, WHITE, 0.4), outline=False)


def recipe_leaf(draw, box):
    """Classic leaf pictogram: pointed tip, wide middle, short stem, midrib."""
    cell = Cell.from_box(box)
    fill = FILLS["item_leaf"]
    vein = mix(fill, (32, 56, 28), 0.4)
    ground_shadow(draw, cell, footprint_width=0.5, y=0.86)
    poly(
        draw,
        cell,
        [
            (0.0, -0.68),
            (0.34, -0.42),
            (0.48, -0.05),
            (0.36, 0.28),
            (0.1, 0.48),
            (0.0, 0.52),
            (-0.1, 0.48),
            (-0.36, 0.28),
            (-0.48, -0.05),
            (-0.34, -0.42),
        ],
        fill,
        smooth=True,
    )
    poly(draw, cell, [(0.0, -0.58), (0.0, 0.48)], vein, closed=False, smooth=False)
    poly(draw, cell, [(-0.04, 0.5), (-0.04, 0.72), (0.04, 0.72), (0.04, 0.5)], TRUNK, smooth=False)
    blob(draw, cell, (-0.14, -0.18), (0.09, 0.11), mix(fill, WHITE, 0.35), outline=False)


def recipe_grass(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_grass"]
    tip = mix(fill, WHITE, 0.2)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.86)
    blades = [
        [(-0.42, 0.62), (-0.48, -0.08), (-0.22, 0.62)],
        [(-0.12, 0.62), (-0.02, -0.55), (0.18, 0.62)],
        [(0.18, 0.62), (0.38, -0.22), (0.52, 0.62)],
        [(0.02, 0.62), (0.12, 0.05), (0.28, 0.62)],
    ]
    for pts in blades:
        poly(draw, cell, pts, fill, smooth=False)
    blob(draw, cell, (-0.02, -0.28), 0.06, tip, outline=False)
