"""Everyday clothes: hat, shirt, shoe, sock.

Shapes follow common flat-icon silhouettes (front hat, T-shirt, side
sneaker, L-sock): few pieces, clear outline, one soft highlight.
"""

from ..colors import FILLS, PANELS
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, ground_shadow, poly

WHITE = (255, 255, 255)


def recipe_hat(draw, box):
    """Beanie with pompom: round body, fold cuff, ball on top."""
    cell = Cell.from_box(box)
    fill = FILLS["item_hat"]
    cuff = mix(fill, (40, 24, 20), 0.22)
    pomp = mix(fill, WHITE, 0.18)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.88)
    blob(draw, cell, (0.0, 0.0), (0.5, 0.46), fill)
    blob(draw, cell, (0.0, 0.38), (0.52, 0.16), cuff)
    blob(draw, cell, (0.0, -0.58), 0.16, pomp)
    blob(draw, cell, (-0.16, -0.12), (0.1, 0.12), mix(fill, WHITE, 0.42), outline=False)


def recipe_shirt(draw, box):
    """Front T-shirt: short sleeves sloping out, body, open neck."""
    cell = Cell.from_box(box)
    fill = FILLS["item_shirt"]
    panel = PANELS["item_shirt"]
    ground_shadow(draw, cell, footprint_width=0.72, y=0.88)
    poly(
        draw,
        cell,
        [
            (-0.82, -0.08),
            (-0.42, -0.28),
            (-0.36, -0.48),
            (-0.14, -0.62),
            (0.14, -0.62),
            (0.36, -0.48),
            (0.42, -0.28),
            (0.82, -0.08),
            (0.82, 0.12),
            (0.42, -0.02),
            (0.40, 0.62),
            (-0.40, 0.62),
            (-0.42, -0.02),
            (-0.82, 0.12),
        ],
        fill,
        smooth=False,
    )
    # Neck hole cut with panel color so it reads as an opening.
    blob(draw, cell, (0.0, -0.58), (0.16, 0.14), panel, outline=False)
    blob(draw, cell, (-0.14, 0.05), (0.08, 0.12), mix(fill, WHITE, 0.35), outline=False)


def recipe_shoe(draw, box):
    """Side sneaker: curved toe, raised heel, thick light sole."""
    cell = Cell.from_box(box)
    fill = FILLS["item_shoe"]
    sole = mix(fill, WHITE, 0.72)
    ground_shadow(draw, cell, footprint_width=0.88, y=0.84)
    poly(
        draw,
        cell,
        [
            (-0.62, 0.18),
            (-0.64, -0.08),
            (-0.52, -0.32),
            (-0.22, -0.28),
            (0.08, -0.08),
            (0.42, 0.0),
            (0.72, 0.08),
            (0.82, 0.22),
            (0.68, 0.28),
            (-0.56, 0.30),
        ],
        fill,
        smooth=True,
    )
    poly(
        draw,
        cell,
        [(-0.74, 0.22), (0.86, 0.16), (0.88, 0.42), (-0.76, 0.48)],
        sole,
        smooth=False,
    )
    blob(draw, cell, (-0.36, -0.14), (0.1, 0.07), mix(fill, WHITE, 0.4), outline=False)


def recipe_sock(draw, box):
    """Classic L sock: cuff on top, foot to the right."""
    cell = Cell.from_box(box)
    fill = FILLS["item_sock"]
    cuff = mix(fill, WHITE, 0.4)
    ground_shadow(draw, cell, footprint_width=0.55, y=0.86)
    poly(
        draw,
        cell,
        [
            (-0.28, -0.68),
            (0.22, -0.68),
            (0.28, 0.18),
            (0.58, 0.28),
            (0.72, 0.48),
            (0.42, 0.58),
            (-0.08, 0.52),
            (-0.32, 0.22),
        ],
        fill,
        smooth=True,
    )
    poly(
        draw,
        cell,
        [(-0.3, -0.68), (0.24, -0.68), (0.22, -0.38), (-0.28, -0.38)],
        cuff,
        smooth=False,
    )
