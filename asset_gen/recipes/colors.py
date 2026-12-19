"""Color-swatch recipes composed from Cell primitives."""

from ..colors import FILLS
from ..geom.cell import Cell
from ..parts.sticker import sticker


def recipe_color(draw, box, item_id):
    cell = Cell.from_box(box)
    cx, cy, radius = cell.box_center(0.7)
    sticker(draw, cell, (cx, cy), radius, FILLS[item_id])
