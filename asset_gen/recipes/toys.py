"""Play things: ball, kite, balloon, robot."""

from ..colors import FILLS
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, capsule_between, ground_shadow, poly

WHITE = (255, 255, 255)


def recipe_ball(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_ball"]
    ground_shadow(draw, cell, footprint_width=0.62, y=0.86)
    blob(draw, cell, (0.0, -0.02), 0.52, fill)
    blob(draw, cell, (-0.16, -0.22), 0.14, mix(fill, WHITE, 0.45), outline=False)


def recipe_kite(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_kite"]
    tail = mix(fill, (40, 40, 40), 0.25)
    ground_shadow(draw, cell, footprint_width=0.55, y=0.88)
    poly(draw, cell, [(0.0, -0.62), (0.48, 0.0), (0.0, 0.32), (-0.48, 0.0)], fill, smooth=False)
    poly(draw, cell, [(0.0, -0.62), (0.0, 0.32)], mix(fill, WHITE, 0.25), closed=False, outline=False)
    poly(draw, cell, [(-0.48, 0.0), (0.48, 0.0)], mix(fill, WHITE, 0.25), closed=False, outline=False)
    poly(
        draw,
        cell,
        [(0.0, 0.32), (0.12, 0.48), (-0.06, 0.58), (0.1, 0.7), (-0.02, 0.78)],
        tail,
        closed=False,
        smooth=False,
    )
    for cx, cy in ((0.14, 0.46), (-0.08, 0.58), (0.12, 0.7)):
        blob(draw, cell, (cx, cy), 0.05, mix(fill, WHITE, 0.2), outline=False)
    blob(draw, cell, (-0.1, -0.18), 0.08, mix(fill, WHITE, 0.4), outline=False)


def recipe_balloon(draw, box):
    """Round balloon with knot and string."""
    cell = Cell.from_box(box)
    fill = FILLS["item_balloon"]
    string = mix(fill, (40, 40, 40), 0.35)
    ground_shadow(draw, cell, footprint_width=0.4, y=0.9)
    blob(draw, cell, (0.0, -0.22), (0.42, 0.48), fill)
    poly(draw, cell, [(-0.1, 0.22), (0.1, 0.22), (0.0, 0.38)], fill, smooth=False)
    poly(
        draw,
        cell,
        [(0.0, 0.38), (0.06, 0.52), (-0.04, 0.64), (0.05, 0.78)],
        string,
        closed=False,
        smooth=True,
    )
    blob(draw, cell, (-0.14, -0.38), 0.12, mix(fill, WHITE, 0.42), outline=False)


def recipe_robot(draw, box):
    """Simple toy robot: antenna, square head, body, stub arms and legs."""
    cell = Cell.from_box(box)
    fill = FILLS["item_robot"]
    face = mix(fill, WHITE, 0.45)
    ink = mix(fill, (40, 40, 40), 0.45)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.9)
    capsule_between(draw, cell, (0.0, -0.72), (0.0, -0.52), 0.04, ink)
    blob(draw, cell, (0.0, -0.72), 0.07, (220, 72, 72), outline=False)
    poly(draw, cell, [(-0.28, -0.52), (0.28, -0.52), (0.28, -0.12), (-0.28, -0.12)], fill, smooth=False)
    blob(draw, cell, (-0.12, -0.34), 0.06, face, outline=False)
    blob(draw, cell, (0.12, -0.34), 0.06, face, outline=False)
    poly(draw, cell, [(-0.08, -0.22), (0.08, -0.22), (0.08, -0.16), (-0.08, -0.16)], ink, smooth=False, outline=False)
    poly(draw, cell, [(-0.34, -0.08), (0.34, -0.08), (0.34, 0.42), (-0.34, 0.42)], fill, smooth=False)
    capsule_between(draw, cell, (-0.34, 0.05), (-0.62, 0.05), 0.1, fill)
    capsule_between(draw, cell, (0.34, 0.05), (0.62, 0.05), 0.1, fill)
    capsule_between(draw, cell, (-0.18, 0.42), (-0.18, 0.7), 0.1, fill)
    capsule_between(draw, cell, (0.18, 0.42), (0.18, 0.7), 0.1, fill)
    blob(draw, cell, (-0.12, 0.12), (0.08, 0.1), mix(fill, WHITE, 0.35), outline=False)
