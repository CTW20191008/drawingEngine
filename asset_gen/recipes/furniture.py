"""Furniture recipes: kid-readable silhouettes on the Cell primitive kit."""

from ..colors import FILLS
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, capsule, capsule_between, ground_shadow, highlight, poly, ring

WHITE = (255, 255, 255)


def recipe_chair(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_chair"]
    ground_shadow(draw, cell, footprint_width=0.72, y=0.82)
    capsule_between(draw, cell, (-0.52, 0.16), (-0.56, 0.78), 0.14, fill)
    capsule_between(draw, cell, (0.42, 0.16), (0.48, 0.78), 0.14, fill)
    poly(
        draw,
        cell,
        [(-0.72, -0.84), (-0.38, -0.84), (-0.38, 0.02), (-0.72, 0.02)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(-0.72, -0.06), (0.64, -0.06), (0.64, 0.2), (-0.72, 0.2)],
        fill,
        smooth=False,
    )
    highlight(draw, cell, (0.05, 0.04), (0.28, 0.06), fill, amount=0.4)


def recipe_table(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_table"]
    ground_shadow(draw, cell, footprint_width=0.86, y=0.84)
    # Back pair first so the top and front legs sit in front.
    capsule_between(draw, cell, (-0.28, -0.02), (-0.22, 0.58), 0.12, fill)
    capsule_between(draw, cell, (0.28, -0.02), (0.22, 0.58), 0.12, fill)
    poly(
        draw,
        cell,
        [(-0.84, -0.46), (0.84, -0.46), (0.76, -0.12), (-0.76, -0.12)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(-0.68, -0.12), (0.68, -0.12), (0.64, 0.06), (-0.64, 0.06)],
        fill,
        smooth=False,
    )
    capsule_between(draw, cell, (-0.56, 0.0), (-0.64, 0.8), 0.15, fill)
    capsule_between(draw, cell, (0.56, 0.0), (0.64, 0.8), 0.15, fill)
    highlight(draw, cell, (-0.28, -0.34), (0.22, 0.06), fill, amount=0.42)


def recipe_bed(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_bed"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.9, y=0.84)
    capsule_between(draw, cell, (-0.58, 0.36), (-0.62, 0.78), 0.12, fill)
    capsule_between(draw, cell, (0.58, 0.36), (0.64, 0.78), 0.12, fill)
    poly(
        draw,
        cell,
        [(-0.86, -0.68), (-0.5, -0.68), (-0.5, 0.5), (-0.86, 0.5)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(0.58, -0.22), (0.84, -0.22), (0.84, 0.5), (0.58, 0.5)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(-0.58, -0.06), (0.7, -0.06), (0.7, 0.42), (-0.58, 0.42)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(0.02, -0.06), (0.7, -0.06), (0.7, 0.42), (0.02, 0.42)],
        mix(fill, ink, 0.16),
        smooth=False,
    )
    blob(draw, cell, (-0.28, 0.1), (0.22, 0.16), mix(fill, WHITE, 0.72))
    highlight(draw, cell, (-0.38, 0.02), (0.08, 0.08), mix(fill, WHITE, 0.72), amount=0.35)


def recipe_lamp(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_lamp"]
    ground_shadow(draw, cell, footprint_width=0.55, y=0.82)
    capsule(draw, cell, (0.0, 0.62), 0.78, 0.16, fill, axis="x")
    capsule_between(draw, cell, (0.0, -0.16), (0.0, 0.52), 0.1, fill)
    poly(
        draw,
        cell,
        [(-0.36, -0.82), (0.36, -0.82), (0.62, -0.22), (-0.62, -0.22)],
        fill,
        smooth=False,
    )
    capsule(draw, cell, (0.0, -0.22), 1.2, 0.08, fill, axis="x")
    highlight(draw, cell, (-0.18, -0.55), (0.12, 0.16), fill, amount=0.45)


def recipe_sofa(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_sofa"]
    ground_shadow(draw, cell, footprint_width=0.88, y=0.84)
    capsule_between(draw, cell, (-0.62, 0.46), (-0.66, 0.8), 0.12, fill)
    capsule_between(draw, cell, (0.62, 0.46), (0.66, 0.8), 0.12, fill)
    poly(
        draw,
        cell,
        [(-0.58, -0.62), (0.58, -0.62), (0.64, 0.12), (-0.64, 0.12)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(-0.5, 0.02), (0.5, 0.02), (0.42, 0.48), (-0.42, 0.48)],
        fill,
        smooth=False,
    )
    capsule(draw, cell, (-0.66, 0.1), 0.82, 0.28, fill, axis="y")
    capsule(draw, cell, (0.66, 0.1), 0.82, 0.28, fill, axis="y")
    highlight(draw, cell, (-0.22, -0.38), (0.16, 0.12), fill, amount=0.4)
    highlight(draw, cell, (-0.16, 0.22), (0.12, 0.1), fill, amount=0.28)


def recipe_desk(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_desk"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.86, y=0.84)
    capsule_between(draw, cell, (-0.62, 0.02), (-0.66, 0.8), 0.13, fill)
    capsule_between(draw, cell, (0.62, 0.02), (0.66, 0.8), 0.13, fill)
    poly(
        draw,
        cell,
        [(-0.46, 0.02), (0.46, 0.02), (0.46, 0.55), (-0.46, 0.55)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(-0.34, 0.12), (0.34, 0.12), (0.34, 0.44), (-0.34, 0.44)],
        mix(fill, ink, 0.14),
        smooth=False,
    )
    ring(draw, cell, (0.0, 0.28), 0.07, 0.028, fill, mix(fill, WHITE, 0.7))
    poly(
        draw,
        cell,
        [(-0.84, -0.34), (0.84, -0.34), (0.78, 0.06), (-0.78, 0.06)],
        fill,
        smooth=False,
    )
    highlight(draw, cell, (-0.3, -0.2), (0.24, 0.07), fill, amount=0.4)


def recipe_door(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_door"]
    ink = cell.tokens.INK
    panel = mix(fill, ink, 0.14)
    ground_shadow(draw, cell, footprint_width=0.55, y=0.86)
    poly(
        draw,
        cell,
        [(-0.46, -0.88), (0.46, -0.88), (0.46, 0.82), (-0.46, 0.82)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(-0.3, -0.72), (0.22, -0.72), (0.22, -0.1), (-0.3, -0.1)],
        panel,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(-0.3, 0.06), (0.22, 0.06), (0.22, 0.66), (-0.3, 0.66)],
        panel,
        smooth=False,
    )
    ring(draw, cell, (0.32, 0.0), 0.08, 0.032, fill, mix(fill, WHITE, 0.55))


def recipe_window(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_window"]
    glass = mix(fill, WHITE, 0.62)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.86)
    poly(
        draw,
        cell,
        [(-0.7, -0.72), (0.7, -0.72), (0.7, 0.64), (-0.7, 0.64)],
        fill,
        smooth=False,
    )
    for x0, y0, x1, y1 in (
        (-0.54, -0.56, -0.08, -0.08),
        (0.08, -0.56, 0.54, -0.08),
        (-0.54, 0.08, -0.08, 0.48),
        (0.08, 0.08, 0.54, 0.48),
    ):
        poly(draw, cell, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], glass, outline=False, smooth=False)
    capsule(draw, cell, (0.0, -0.02), 1.16, 0.12, fill, axis="x")
    capsule(draw, cell, (0.0, -0.04), 1.12, 0.12, fill, axis="y")
    capsule(draw, cell, (0.0, 0.72), 1.58, 0.14, fill, axis="x")
    highlight(draw, cell, (-0.32, -0.36), (0.1, 0.08), glass, amount=0.35)
