"""Table tools: cup, bowl, spoon, fork."""

from ..colors import FILLS
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, capsule_between, ground_shadow, poly

WHITE = (255, 255, 255)


def recipe_cup(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_cup"]
    rim = mix(fill, WHITE, 0.35)
    ground_shadow(draw, cell, footprint_width=0.55, y=0.86)
    poly(
        draw,
        cell,
        [(-0.32, -0.28), (0.32, -0.28), (0.28, 0.58), (-0.28, 0.58)],
        fill,
        smooth=False,
    )
    blob(draw, cell, (0.0, -0.28), (0.34, 0.1), rim)
    # C-shaped handle on the right
    poly(
        draw,
        cell,
        [(0.28, -0.12), (0.58, -0.08), (0.62, 0.28), (0.28, 0.32), (0.28, 0.18), (0.48, 0.16), (0.46, 0.02), (0.28, 0.0)],
        fill,
        smooth=True,
    )
    blob(draw, cell, (-0.12, 0.05), (0.08, 0.14), mix(fill, WHITE, 0.35), outline=False)


def recipe_bowl(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_bowl"]
    inside = mix(fill, WHITE, 0.45)
    ground_shadow(draw, cell, footprint_width=0.78, y=0.82)
    poly(
        draw,
        cell,
        [(-0.72, -0.08), (0.72, -0.08), (0.52, 0.48), (0.0, 0.62), (-0.52, 0.48)],
        fill,
        smooth=True,
    )
    blob(draw, cell, (0.0, -0.08), (0.72, 0.16), inside)
    blob(draw, cell, (-0.22, 0.12), (0.1, 0.08), mix(fill, WHITE, 0.3), outline=False)


def recipe_spoon(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_spoon"]
    ground_shadow(draw, cell, footprint_width=0.35, y=0.86)
    blob(draw, cell, (0.0, -0.38), (0.28, 0.34), fill)
    blob(draw, cell, (0.0, -0.38), (0.16, 0.2), mix(fill, WHITE, 0.35), outline=False)
    capsule_between(draw, cell, (0.0, -0.08), (0.0, 0.72), 0.1, fill)


def recipe_fork(draw, box):
    """Classic flat fork: four parallel tines, shoulder bar, straight handle."""
    cell = Cell.from_box(box)
    fill = FILLS["item_fork"]
    ground_shadow(draw, cell, footprint_width=0.34, y=0.88)
    for x in (-0.27, -0.09, 0.09, 0.27):
        capsule_between(draw, cell, (x, -0.72), (x, -0.02), 0.075, fill)
    poly(
        draw,
        cell,
        [(-0.36, -0.08), (0.36, -0.08), (0.36, 0.14), (-0.36, 0.14)],
        fill,
        smooth=False,
    )
    capsule_between(draw, cell, (0.0, 0.1), (0.0, 0.74), 0.12, fill)
