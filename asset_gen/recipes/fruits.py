import math
import random

from ..colors import FILLS, INK
from ..draw_common import mix
from ..geom.cell import Cell
from ..parts.sticker import sticker, sticker_shadow
from ..primitives import blob, crescent, dots, ground_shadow, highlight, poly, stem_leaf, wedge

WHITE = (255, 255, 255)
BROWN = (110, 68, 40)
LEAF = (46, 140, 78)
SEED = (255, 214, 92)


def recipe_banana(draw, box):
    cell = Cell.from_box(box)
    ink = cell.tokens.INK
    fill = FILLS["item_banana"]
    ground_shadow(draw, cell, footprint_width=0.75, y=0.78)
    spine = [(0.4, -0.85), (0.55, -0.35), (0.38, 0.2), (-0.1, 0.62), (-0.7, 0.72)]
    crescent(
        draw,
        cell,
        spine,
        lambda t: 0.09 + 0.2 * math.sin(t * math.pi),
        fill,
        shade=mix(fill, ink, 0.12),
        highlight=mix(fill, WHITE, 0.55),
    )
    blob(draw, cell, (0.4, -0.9), (0.07, 0.08), BROWN)
    blob(draw, cell, (-0.74, 0.72), 0.07, mix(BROWN, ink, 0.3))


def recipe_strawberry(draw, box):
    """Published strawberry: hard pentagon badge, three triangle leaves, yellow seeds."""
    cell = Cell.from_box(box)
    fill = FILLS["item_strawberry"]
    dark = mix(fill, INK, 0.28)
    leaf_edge = (28, 92, 54)
    cx, cy, s = cell.box_center(0.72)
    sticker_shadow(draw, cell, (cx, cy + s * 0.08), s * 0.85)
    poly(
        draw,
        cell,
        [
            (cx, cy - s * 0.85),
            (cx + s * 0.78, cy - s * 0.15),
            (cx + s * 0.45, cy + s * 0.85),
            (cx - s * 0.45, cy + s * 0.85),
            (cx - s * 0.78, cy - s * 0.15),
        ],
        fill,
        outline=dark,
        smooth=False,
        width=cell.norm_stroke(1),
    )
    for ox in (-0.28, 0.0, 0.28):
        poly(
            draw,
            cell,
            [
                (cx + ox * s, cy - s * 0.95),
                (cx + (ox - 0.18) * s, cy - s * 0.55),
                (cx + (ox + 0.18) * s, cy - s * 0.55),
            ],
            LEAF,
            outline=leaf_edge,
            smooth=False,
            width=cell.norm_stroke(1),
        )
    rng = random.Random(5)
    for _ in range(10):
        ox = cx + rng.uniform(-s * 0.4, s * 0.4)
        oy = cy + rng.uniform(-s * 0.2, s * 0.55)
        blob(draw, cell, (ox + s * 0.04, oy + s * 0.04), s * 0.04, SEED, outline=False)


def recipe_watermelon(draw, box):
    cell = Cell.from_box(box)
    rind = FILLS["item_watermelon"]
    ground_shadow(draw, cell, footprint_width=0.9, y=0.58)
    wedge(
        draw,
        cell,
        tip=(0.0, -0.78),
        left=(-0.92, 0.62),
        right=(0.92, 0.62),
        layers=[
            {"inset": 0.0, "fill": rind},
            {"inset": 0.1, "fill": (236, 244, 214)},
            {"inset": 0.18, "fill": (232, 72, 88)},
        ],
    )
    dots(
        draw,
        cell,
        [(-0.32, 0.28), (0.0, 0.34), (0.32, 0.28), (-0.14, 0.02), (0.14, 0.02), (0.0, -0.28)],
        0.035,
        cell.tokens.INK,
    )


def recipe_peach(draw, box):
    """Published peach: two overlapping ovals, highlight, small leaf and stem."""
    cell = Cell.from_box(box)
    fill = FILLS["item_peach"]
    dark = mix(fill, INK, 0.28)
    leaf_edge = (28, 92, 54)
    cx, cy, s = cell.box_center(0.7)
    sticker_shadow(draw, cell, (cx, cy + s * 0.08), s)
    blob(
        draw,
        cell,
        (cx - s * 0.40, cy + s * 0.075),
        (s * 0.60, s * 0.925),
        fill,
        outline=dark,
        width=cell.norm_stroke(4),
    )
    blob(
        draw,
        cell,
        (cx + s * 0.40, cy + s * 0.075),
        (s * 0.60, s * 0.925),
        mix(fill, (255, 255, 255), 0.08),
        outline=dark,
        width=cell.norm_stroke(4),
    )
    blob(
        draw,
        cell,
        (cx - s * 0.30, cy - s * 0.25),
        (s * 0.25, s * 0.25),
        mix(fill, (255, 255, 255), 0.42),
        outline=False,
    )
    poly(
        draw,
        cell,
        [(cx, cy - s * 0.78), (cx + s * 0.05, cy - s * 1.12)],
        BROWN,
        closed=False,
        outline=False,
        smooth=False,
        width=cell.norm_stroke(4),
    )
    poly(
        draw,
        cell,
        [
            (cx, cy - s * 1.0),
            (cx + s * 0.42, cy - s * 1.18),
            (cx + s * 0.28, cy - s * 0.78),
        ],
        LEAF,
        outline=leaf_edge,
        smooth=False,
        width=cell.norm_stroke(1),
    )


def recipe_pear(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_pear"]
    ground_shadow(draw, cell, footprint_width=0.68, y=0.76)
    poly(
        draw,
        cell,
        [
            (0.0, -0.78),
            (0.18, -0.62),
            (0.26, -0.3),
            (0.48, 0.02),
            (0.58, 0.36),
            (0.38, 0.7),
            (0.0, 0.8),
            (-0.38, 0.7),
            (-0.58, 0.36),
            (-0.48, 0.02),
            (-0.26, -0.3),
            (-0.18, -0.62),
        ],
        fill,
        samples_per_seg=10,
    )
    highlight(draw, cell, (-0.28, 0.22), (0.1, 0.18), fill, amount=0.45)
    stem_leaf(draw, cell, (0.0, -0.76), (0.06, -0.98), leaf_style="ellipse", fill_stem=BROWN)


def recipe_cherry(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_cherry"]
    ground_shadow(draw, cell, footprint_width=0.78, y=0.72)
    blob(draw, cell, (-0.32, 0.22), 0.3, fill)
    blob(draw, cell, (0.34, 0.3), 0.28, fill)
    highlight(draw, cell, (-0.44, 0.06), (0.08, 0.1), fill, amount=0.5)
    highlight(draw, cell, (0.22, 0.16), (0.07, 0.09), fill, amount=0.5)
    # Two short shoulders join into one shared stem and leaf.
    poly(draw, cell, [(-0.16, -0.02), (0.0, -0.38)], BROWN, closed=False, outline=False, smooth=False)
    poly(draw, cell, [(0.2, 0.04), (0.0, -0.38)], BROWN, closed=False, outline=False, smooth=False)
    stem_leaf(draw, cell, (0.0, -0.38), (-0.04, -0.82), leaf_style="ellipse", fill_stem=BROWN)


def recipe_lemon(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_lemon"]
    ground_shadow(draw, cell, footprint_width=0.92, y=0.52)
    poly(
        draw,
        cell,
        [
            (-0.9, 0.0),
            (-0.62, -0.3),
            (-0.08, -0.42),
            (0.5, -0.3),
            (0.92, 0.0),
            (0.5, 0.3),
            (-0.08, 0.42),
            (-0.62, 0.3),
        ],
        fill,
        samples_per_seg=10,
    )
    highlight(draw, cell, (-0.22, -0.12), (0.18, 0.12), fill, amount=0.45)
    blob(draw, cell, (-0.94, -0.08), 0.045, BROWN)
    poly(draw, cell, [(-0.86, -0.02), (-0.98, -0.14)], BROWN, closed=False, outline=False, smooth=False)


def recipe_mango(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_mango"]
    ground_shadow(draw, cell, footprint_width=0.72, y=0.78)
    # Offset oval: heavier toward the lower right, stem at the upper-left shoulder.
    poly(
        draw,
        cell,
        [
            (-0.12, -0.64),
            (0.32, -0.52),
            (0.64, -0.12),
            (0.52, 0.38),
            (0.16, 0.74),
            (-0.22, 0.58),
            (-0.5, 0.16),
            (-0.42, -0.32),
        ],
        fill,
        samples_per_seg=10,
    )
    highlight(draw, cell, (0.08, -0.16), (0.16, 0.22), fill, amount=0.42)
    stem_leaf(draw, cell, (-0.1, -0.58), (-0.28, -0.92), leaf_style="ellipse", fill_stem=BROWN)


def recipe_pineapple(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_pineapple"]
    scale = mix(fill, cell.tokens.INK, 0.22)
    ground_shadow(draw, cell, footprint_width=0.62, y=0.82)
    blob(draw, cell, (0.0, 0.22), (0.48, 0.56), fill)
    for cx, cy in (
        (-0.2, -0.08),
        (0.02, -0.14),
        (0.22, -0.06),
        (-0.3, 0.12),
        (-0.08, 0.1),
        (0.14, 0.12),
        (0.32, 0.16),
        (-0.18, 0.32),
        (0.06, 0.34),
        (0.26, 0.34),
        (-0.08, 0.54),
        (0.16, 0.56),
    ):
        s = 0.085
        poly(
            draw,
            cell,
            [(cx, cy - s), (cx + s * 0.7, cy), (cx, cy + s), (cx - s * 0.7, cy)],
            scale,
            outline=False,
            smooth=False,
        )
    for tip_x, tip_y, base_l, base_r in (
        (-0.4, -0.9, (-0.48, -0.28), (-0.2, -0.34)),
        (-0.18, -0.98, (-0.3, -0.3), (-0.04, -0.36)),
        (0.04, -1.02, (-0.1, -0.34), (0.16, -0.34)),
        (0.26, -0.96, (0.1, -0.32), (0.36, -0.28)),
        (0.44, -0.84, (0.28, -0.28), (0.52, -0.24)),
    ):
        poly(draw, cell, [base_l, (tip_x, tip_y), base_r], LEAF, smooth=False)


def recipe_kiwi(draw, box):
    cell = Cell.from_box(box)
    flesh = FILLS["item_kiwi"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.84, y=0.7)
    blob(draw, cell, (0.0, 0.04), (0.72, 0.6), mix(BROWN, ink, 0.15))
    blob(draw, cell, (0.0, 0.04), (0.56, 0.46), flesh)
    blob(draw, cell, (0.0, 0.04), (0.16, 0.13), mix(flesh, WHITE, 0.75), outline=False)
    seeds = [
        (0.34 * math.cos(i * math.tau / 14), 0.04 + 0.26 * math.sin(i * math.tau / 14))
        for i in range(14)
    ]
    dots(draw, cell, seeds, 0.028, ink)


def recipe_plum(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_plum"]
    ground_shadow(draw, cell, footprint_width=0.72, y=0.76)
    blob(draw, cell, (0.0, 0.1), (0.52, 0.6), fill)
    highlight(draw, cell, (-0.22, -0.08), (0.14, 0.18), fill, amount=0.48)
    stem_leaf(draw, cell, (0.04, -0.46), (0.1, -0.86), leaf_style="ellipse", fill_stem=BROWN)


def recipe_berry(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_berry"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.7, y=0.68)
    for i, (x, y, r) in enumerate(
        (
            (-0.32, -0.2, 0.18),
            (0.06, -0.28, 0.17),
            (0.36, -0.1, 0.18),
            (-0.1, 0.0, 0.2),
            (0.26, 0.1, 0.18),
            (-0.34, 0.16, 0.18),
            (0.02, 0.24, 0.2),
            (-0.14, 0.42, 0.18),
        )
    ):
        blob(draw, cell, (x, y), r, fill if i % 2 == 0 else mix(fill, ink, 0.14))
    for leaf in (
        [(-0.16, -0.4), (-0.4, -0.72), (0.0, -0.46)],
        [(0.1, -0.42), (0.04, -0.78), (0.34, -0.48)],
        [(0.28, -0.22), (0.46, -0.5), (0.22, -0.16)],
    ):
        poly(draw, cell, leaf, LEAF, smooth=False)


def recipe_coconut(draw, box):
    cell = Cell.from_box(box)
    shell = FILLS["item_coconut"]
    ink = cell.tokens.INK
    meat = (246, 240, 228)
    fiber = mix(shell, ink, 0.4)
    ground_shadow(draw, cell, footprint_width=0.8, y=0.74)
    blob(draw, cell, (0.0, 0.06), 0.68, shell)
    for ang in (0.35, 1.05, 1.75, 2.5, 3.4, 4.3, 5.2, 5.9):
        c, s = math.cos(ang), math.sin(ang)
        poly(
            draw,
            cell,
            [
                (0.5 * c, 0.06 + 0.5 * s),
                (0.58 * c, 0.06 + 0.58 * s),
                (0.66 * c, 0.06 + 0.66 * s),
            ],
            fiber,
            closed=False,
            outline=False,
            smooth=True,
        )
    blob(draw, cell, (0.0, 0.06), 0.4, meat, outline=False)
    dots(draw, cell, [(-0.12, -0.08), (0.12, -0.08), (0.0, 0.08)], 0.042, ink)


def recipe_apple(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_apple"]
    dark = mix(fill, INK, 0.28)
    leaf_edge = (24, 90, 50)
    cx, cy, s = cell.box_center(0.64)
    sticker_shadow(draw, cell, (cx, cy + s * 0.08), s * 0.92)
    blob(
        draw,
        cell,
        (cx, cy + s * 0.09),
        (s, s * 0.91),
        fill,
        outline=dark,
        width=cell.norm_stroke(5),
    )
    highlight(
        draw,
        cell,
        (cx - s * 0.44, cy - s * 0.24),
        (s * 0.28, s * 0.26),
        fill,
        amount=0.48,
    )
    poly(
        draw,
        cell,
        [(cx, cy - s * 0.78), (cx + s * 0.1, cy - s * 1.18)],
        BROWN,
        closed=False,
        outline=False,
        smooth=False,
        width=cell.radius_stroke(s, 0.07),
    )
    poly(
        draw,
        cell,
        [
            (cx + s * 0.02, cy - s * 1.02),
            (cx + s * 0.62, cy - s * 1.22),
            (cx + s * 0.46, cy - s * 0.7),
        ],
        LEAF,
        outline=leaf_edge,
        smooth=False,
        width=cell.norm_stroke(1),
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.08, cy - s * 0.98), (cx + s * 0.5, cy - s * 0.96)],
        leaf_edge,
        closed=False,
        outline=False,
        smooth=False,
        width=cell.radius_stroke(s, 0.03, minimum=2),
    )


def recipe_orange(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_orange"]
    cx, cy, s = cell.box_center(0.7)
    sticker(draw, cell, (cx, cy), s, fill)
    poly(
        draw,
        cell,
        [
            (cx - s * 0.02, cy - s * 0.92),
            (cx + s * 0.42, cy - s * 1.18),
            (cx + s * 0.28, cy - s * 0.7),
        ],
        LEAF,
        outline=(28, 92, 54),
        smooth=False,
        width=cell.norm_stroke(1),
    )
    rng = random.Random(3)
    speckles = []
    for _ in range(8):
        ox = cx + s * rng.uniform(-0.45, 0.45) + s * 0.03
        oy = cy + s * rng.uniform(-0.4, 0.45) + s * 0.03
        speckles.append((ox, oy))
    dots(draw, cell, speckles, s * 0.03, mix(fill, INK, 0.18))


def recipe_grape(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_grape"]
    dark = mix(fill, INK, 0.25)
    cx, cy, s = cell.box_center(0.86)
    points = [
        (0, 0.42),
        (-0.28, 0.18),
        (0.28, 0.18),
        (-0.48, -0.08),
        (0, -0.08),
        (0.48, -0.08),
        (-0.22, -0.36),
        (0.22, -0.36),
        (0, -0.58),
    ]
    radius = s * 0.24
    for px, py in points:
        berry = fill if (px + py) > -0.2 else dark
        sticker(draw, cell, (cx + px * s, cy + py * s), radius, berry, shadow=False)
    poly(
        draw,
        cell,
        [(cx, cy - s * 0.78), (cx, cy - s * 1.05)],
        (92, 58, 36),
        closed=False,
        outline=False,
        smooth=False,
        width=cell.norm_stroke(4),
    )
    blob(
        draw,
        cell,
        (cx + s * 0.16, cy - s * 0.95),
        (s * 0.16, s * 0.17),
        LEAF,
        outline=False,
    )
