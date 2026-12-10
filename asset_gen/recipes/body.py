"""Body-part recipes on the expanded primitive kit."""

from ..colors import FILLS
from ..geom.cell import Cell
from ..primitives import (
    bent_limb,
    blob,
    capsule,
    capsule_between,
    finger_fan,
    ground_shadow,
    highlight,
    poly,
    toe_tips,
)


def recipe_hand(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_hand"]
    ground_shadow(draw, cell, footprint_width=0.62, y=0.86)
    blob(draw, cell, (0.02, 0.28), (0.55, 0.48), fill)
    finger_fan(draw, cell, fill)
    # Thumb via diagonal capsule
    capsule_between(draw, cell, (-0.42, 0.12), (-0.88, -0.32), 0.26, fill)
    blob(draw, cell, (-0.88, -0.32), 0.14, fill)
    highlight(draw, cell, (-0.05, 0.22), (0.18, 0.14), fill)


def recipe_foot(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_foot"]
    ground_shadow(draw, cell, footprint_width=0.86, y=0.86)
    capsule(draw, cell, (-0.32, -0.52), 0.58, 0.36, fill, axis="y")
    poly(
        draw,
        cell,
        [
            (-0.55, -0.2),
            (-0.88, 0.05),
            (-0.95, 0.4),
            (-0.7, 0.72),
            (-0.15, 0.78),
            (0.45, 0.72),
            (0.78, 0.55),
            (0.72, 0.22),
            (0.35, 0.0),
            (-0.15, -0.12),
        ],
        fill,
        smooth=True,
        samples_per_seg=6,
    )
    toe_tips(draw, cell, fill)
    highlight(draw, cell, (-0.25, 0.25), (0.16, 0.12), fill)


def recipe_arm(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_arm"]
    ground_shadow(draw, cell, footprint_width=0.48, y=0.86)
    bent_limb(
        draw,
        cell,
        a=(-0.72, -0.82),
        b=(-0.22, -0.05),
        c=(0.68, 0.62),
        thickness=0.42,
        fill=fill,
        join=0.5,
        ends=0.55,
    )
    highlight(draw, cell, (-0.4, -0.4), (0.12, 0.1), fill)


def recipe_leg(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_leg"]
    ground_shadow(draw, cell, footprint_width=0.75, y=0.9)
    bent_limb(
        draw,
        cell,
        a=(-0.08, -0.88),
        b=(0.02, 0.05),
        c=(0.08, 0.55),
        thickness=0.46,
        fill=fill,
        join=0.45,
        ends=0.4,
    )
    # Forward foot
    poly(
        draw,
        cell,
        [
            (-0.22, 0.48),
            (0.2, 0.45),
            (0.85, 0.62),
            (0.88, 0.9),
            (-0.25, 0.92),
        ],
        fill,
        smooth=True,
        samples_per_seg=5,
    )
    highlight(draw, cell, (-0.05, -0.5), (0.12, 0.16), fill)
