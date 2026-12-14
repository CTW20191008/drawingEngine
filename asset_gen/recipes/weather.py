"""Simple weather icons: disk, blobs, drops, and a flake."""

from ..colors import FILLS
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, dots, ground_shadow, poly

WHITE = (255, 255, 255)


def recipe_sun(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_sun"]
    ground_shadow(draw, cell, footprint_width=0.55, y=0.86)
    rays = [
        (0.0, -0.78, 0.08, 0.16),
        (0.55, -0.55, 0.16, 0.08),
        (0.78, 0.0, 0.16, 0.08),
        (0.55, 0.55, 0.16, 0.08),
        (0.0, 0.72, 0.08, 0.14),
        (-0.55, 0.55, 0.16, 0.08),
        (-0.78, 0.0, 0.16, 0.08),
        (-0.55, -0.55, 0.16, 0.08),
    ]
    for cx, cy, rx, ry in rays:
        blob(draw, cell, (cx, cy), (rx, ry), fill, outline=False)
    blob(draw, cell, (0.0, -0.02), 0.42, fill)
    blob(draw, cell, (-0.12, -0.14), 0.12, mix(fill, WHITE, 0.45), outline=False)


def recipe_cloud(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_cloud"]
    ground_shadow(draw, cell, footprint_width=0.7, y=0.78)
    blob(draw, cell, (-0.28, 0.12), (0.36, 0.28), fill)
    blob(draw, cell, (0.22, 0.16), (0.4, 0.3), fill)
    blob(draw, cell, (-0.02, -0.18), (0.34, 0.28), fill)
    blob(draw, cell, (0.08, -0.08), 0.12, mix(fill, WHITE, 0.4), outline=False)


def recipe_rain(draw, box):
    cell = Cell.from_box(box)
    cloud = FILLS["item_cloud"]
    drop = FILLS["item_rain"]
    ground_shadow(draw, cell, footprint_width=0.62, y=0.86)
    blob(draw, cell, (-0.22, -0.28), (0.32, 0.24), cloud)
    blob(draw, cell, (0.2, -0.22), (0.36, 0.26), cloud)
    blob(draw, cell, (0.0, -0.46), (0.28, 0.22), cloud)
    for cx, cy in ((-0.28, 0.28), (0.02, 0.42), (0.32, 0.26)):
        poly(draw, cell, [(cx, cy - 0.16), (cx + 0.1, cy + 0.12), (cx - 0.1, cy + 0.12)], drop, smooth=True)


def recipe_snow(draw, box):
    cell = Cell.from_box(box)
    cloud = FILLS["item_cloud"]
    flake = FILLS["item_snow"]
    ground_shadow(draw, cell, footprint_width=0.62, y=0.84)
    blob(draw, cell, (-0.18, -0.34), (0.3, 0.22), cloud)
    blob(draw, cell, (0.22, -0.28), (0.34, 0.24), cloud)
    blob(draw, cell, (0.02, -0.5), (0.26, 0.2), cloud)
    dots(
        draw,
        cell,
        [(-0.32, 0.18), (0.0, 0.32), (0.34, 0.16), (-0.08, 0.52), (0.22, 0.5)],
        0.045,
        flake,
    )
