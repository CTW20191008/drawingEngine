"""School basics: book, pencil, bag, ruler."""

from ..colors import FILLS, INK
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, capsule_between, ground_shadow, poly

WHITE = (255, 255, 255)


def recipe_book(draw, box):
    cell = Cell.from_box(box)
    cover = FILLS["item_book"]
    page = mix(cover, WHITE, 0.72)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.78)
    poly(draw, cell, [(-0.55, -0.62), (0.48, -0.62), (0.48, 0.58), (-0.55, 0.58)], cover, smooth=False)
    poly(draw, cell, [(-0.42, -0.5), (0.36, -0.5), (0.36, 0.46), (-0.42, 0.46)], page, smooth=False, outline=False)
    poly(draw, cell, [(-0.55, -0.62), (-0.38, -0.62), (-0.38, 0.58), (-0.55, 0.58)], mix(cover, INK, 0.25), smooth=False, outline=False)


def recipe_pencil(draw, box):
    cell = Cell.from_box(box)
    body = FILLS["item_pencil"]
    wood = (232, 186, 120)
    lead = INK
    eraser = (214, 92, 110)
    ground_shadow(draw, cell, footprint_width=0.28, y=0.82)
    capsule_between(draw, cell, (0.0, -0.35), (0.0, 0.42), 0.16, body)
    poly(draw, cell, [(-0.16, 0.38), (0.16, 0.38), (0.0, 0.72)], wood, smooth=False)
    blob(draw, cell, (0.0, 0.66), 0.045, lead, outline=False)
    poly(draw, cell, [(-0.16, -0.55), (0.16, -0.55), (0.16, -0.35), (-0.16, -0.35)], eraser, smooth=False)
    poly(draw, cell, [(-0.16, -0.38), (0.16, -0.38), (0.16, -0.32), (-0.16, -0.32)], (180, 180, 186), smooth=False, outline=False)


def recipe_bag(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_bag"]
    ground_shadow(draw, cell, footprint_width=0.62, y=0.84)
    poly(draw, cell, [(-0.42, -0.22), (0.42, -0.22), (0.5, 0.62), (-0.5, 0.62)], fill, smooth=False)
    capsule_between(draw, cell, (-0.22, -0.22), (-0.18, -0.62), 0.06, fill)
    capsule_between(draw, cell, (0.22, -0.22), (0.18, -0.62), 0.06, fill)
    capsule_between(draw, cell, (-0.18, -0.62), (0.18, -0.62), 0.06, fill)
    blob(draw, cell, (0.0, 0.05), (0.12, 0.08), mix(fill, WHITE, 0.3), outline=False)


def recipe_ruler(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_ruler"]
    mark = mix(fill, INK, 0.45)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.55)
    poly(draw, cell, [(-0.78, -0.16), (0.78, -0.16), (0.78, 0.22), (-0.78, 0.22)], fill, smooth=False)
    for i, x in enumerate((-0.58, -0.32, -0.06, 0.2, 0.46)):
        h = 0.16 if i % 2 == 0 else 0.1
        poly(draw, cell, [(x, -0.16), (x + 0.04, -0.16), (x + 0.04, -0.16 + h), (x, -0.16 + h)], mark, smooth=False, outline=False)
