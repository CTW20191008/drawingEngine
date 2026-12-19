"""Body-part recipes on the expanded primitive kit."""

from ..colors import FILLS, INK
from ..draw_common import mix
from ..geom.cell import Cell
from ..parts.sticker import sticker_shadow
from ..primitives import (
    arc,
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


def _edge(fill):
    return mix(fill, INK, 0.36)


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


def recipe_eye(draw, box):
    cell = Cell.from_box(box)
    iris = FILLS["item_eye"]
    dark = _edge(iris)
    white = (252, 248, 242)
    cx, cy, s = cell.box_center(0.78)
    sticker_shadow(draw, cell, (cx, cy + s * 0.08), s * 0.9)
    blob(
        draw,
        cell,
        (cx, cy),
        (s, s * 0.58),
        white,
        outline=dark,
        width=cell.radius_stroke(s, 0.045),
    )
    blob(draw, cell, (cx, cy), s * 0.42, iris, outline=dark, width=cell.norm_stroke(4))
    blob(draw, cell, (cx, cy), s * 0.18, INK, outline=False)
    blob(draw, cell, (cx + s * 0.06, cy - s * 0.13), (s * 0.08, s * 0.09), white, outline=False)


def recipe_ear(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_ear"]
    dark = _edge(fill)
    canal = (196, 108, 104)
    cx, cy, s = cell.box_center(0.8)
    arc(
        draw,
        cell,
        cx - s * 0.7,
        cy - s,
        cx + s * 0.55,
        cy + s * 0.95,
        60,
        300,
        dark,
        width=cell.radius_stroke(s, 0.42, minimum=14),
    )
    arc(
        draw,
        cell,
        cx - s * 0.48,
        cy - s * 0.72,
        cx + s * 0.32,
        cy + s * 0.68,
        70,
        290,
        fill,
        width=cell.radius_stroke(s, 0.22, minimum=10),
    )
    arc(
        draw,
        cell,
        cx - s * 0.22,
        cy - s * 0.35,
        cx + s * 0.28,
        cy + s * 0.42,
        80,
        280,
        canal,
        width=cell.radius_stroke(s, 0.1, minimum=6),
    )
    blob(
        draw,
        cell,
        (cx + s * 0.15, cy + s * 0.60),
        (s * 0.23, s * 0.22),
        fill,
        outline=dark,
        width=cell.radius_stroke(s, 0.045),
    )


def recipe_nose(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_nose"]
    dark = _edge(fill)
    cx, cy, s = cell.box_center(0.72)
    poly(
        draw,
        cell,
        [
            (cx, cy - s),
            (cx + s * 0.62, cy + s * 0.42),
            (cx - s * 0.62, cy + s * 0.42),
        ],
        fill,
        outline=dark,
        smooth=False,
        width=cell.radius_stroke(s, 0.045),
    )
    blob(draw, cell, (cx - s * 0.29, cy + s * 0.40), (s * 0.21, s * 0.22), dark, outline=False)
    blob(draw, cell, (cx + s * 0.29, cy + s * 0.40), (s * 0.21, s * 0.22), dark, outline=False)
    poly(
        draw,
        cell,
        [(cx - s * 0.06, cy - s * 0.55), (cx - s * 0.16, cy + s * 0.15)],
        mix(fill, (255, 255, 255), 0.45),
        closed=False,
        outline=False,
        smooth=False,
        width=cell.norm_stroke(4),
    )


def recipe_mouth(draw, box):
    cell = Cell.from_box(box)
    lip = FILLS["item_mouth"]
    dark = _edge(lip)
    cx, cy, s = cell.box_center(0.78)
    sticker_shadow(draw, cell, (cx, cy + s * 0.15), s * 0.9)
    blob(
        draw,
        cell,
        (cx, cy + s * 0.065),
        (s, s * 0.485),
        lip,
        outline=dark,
        width=cell.radius_stroke(s, 0.045),
    )
    blob(draw, cell, (cx, cy + s * 0.19), (s * 0.62, s * 0.21), (92, 36, 44), outline=False)
    arc(
        draw,
        cell,
        cx - s * 0.72,
        cy - s * 0.48,
        cx + s * 0.72,
        cy + s * 0.12,
        200,
        340,
        mix(lip, (255, 255, 255), 0.4),
        width=cell.norm_stroke(5),
    )
