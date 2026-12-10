"""Farm and ocean animal recipes on the Cell + primitive kit.

Side views face right. Land animals sit on ``ground_shadow``; ocean
animals use the same soft elliptical shadow, tucked under the body.
Fish is intentionally absent — Pet Friends already draws it.
"""

import math

from ..colors import FILLS
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import (
    bent_limb,
    blob,
    capsule,
    capsule_between,
    dots,
    ground_shadow,
    highlight,
    poly,
    ring,
)

WHITE = (255, 255, 255)
PINK = (244, 176, 186)
HORN = (196, 164, 112)
BILL = (232, 120, 42)
SPRAY = (244, 250, 255)


def _eye(draw, cell, center, radius=0.05):
    blob(draw, cell, center, radius, WHITE, outline=False)
    blob(
        draw,
        cell,
        (center[0] + radius * 0.32, center[1] + radius * 0.06),
        radius * 0.46,
        cell.tokens.INK,
        outline=False,
    )


def _quad_legs(draw, cell, xs, y, length, thickness, fill):
    for x in xs:
        capsule(draw, cell, (x, y), length, thickness, fill, axis="y")


def _hooves(draw, cell, xs, y, fill):
    hoof = mix(fill, cell.tokens.INK, 0.55)
    for x in xs:
        blob(draw, cell, (x, y), (0.075, 0.045), hoof, outline=False)


def recipe_cow(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_cow"]
    ink = cell.tokens.INK
    spot = mix(fill, ink, 0.78)
    ground_shadow(draw, cell, footprint_width=0.82, y=0.84)
    legs = (-0.36, -0.14, 0.16, 0.4)
    _quad_legs(draw, cell, legs, 0.5, 0.46, 0.13, fill)
    _hooves(draw, cell, legs, 0.72, fill)
    capsule_between(draw, cell, (-0.5, 0.0), (-0.7, 0.38), 0.08, fill)
    blob(draw, cell, (-0.72, 0.46), (0.1, 0.12), spot, outline=False)
    # Blocky side body: low head, deep belly, room for horns and an udder.
    poly(
        draw,
        cell,
        [
            (0.86, 0.02),
            (0.68, -0.1),
            (0.5, -0.32),
            (0.28, -0.2),
            (0.02, -0.32),
            (-0.38, -0.22),
            (-0.56, 0.02),
            (-0.4, 0.28),
            (0.02, 0.36),
            (0.38, 0.28),
            (0.62, 0.14),
            (0.86, 0.12),
        ],
        fill,
        samples_per_seg=6,
    )
    blob(draw, cell, (0.06, 0.3), (0.14, 0.1), PINK, outline=False)
    blob(draw, cell, (0.84, 0.06), (0.1, 0.07), PINK)
    dots(draw, cell, [(0.8, 0.05), (0.9, 0.07)], 0.018, ink)
    capsule_between(draw, cell, (0.4, -0.28), (0.28, -0.58), 0.07, HORN)
    capsule_between(draw, cell, (0.52, -0.3), (0.62, -0.6), 0.07, HORN)
    blob(draw, cell, (0.3, -0.28), (0.08, 0.06), fill)
    for center, radii in (
        ((-0.22, -0.08), (0.14, 0.1)),
        ((0.12, 0.06), (0.1, 0.08)),
        ((-0.4, 0.1), (0.09, 0.07)),
        ((0.36, -0.02), (0.07, 0.06)),
    ):
        blob(draw, cell, center, radii, spot, outline=False)
    _eye(draw, cell, (0.6, -0.16), 0.05)


def recipe_pig(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_pig"]
    ink = cell.tokens.INK
    snout = mix(fill, ink, 0.16)
    ground_shadow(draw, cell, footprint_width=0.76, y=0.84)
    legs = (-0.32, -0.08, 0.28, 0.5)
    _quad_legs(draw, cell, legs, 0.5, 0.34, 0.15, fill)
    _hooves(draw, cell, legs, 0.66, fill)
    # Round barrel with a snout bump; the curl sits on the rump afterward.
    poly(
        draw,
        cell,
        [
            (0.84, 0.06),
            (0.62, -0.14),
            (0.38, -0.3),
            (0.05, -0.34),
            (-0.32, -0.22),
            (-0.52, 0.06),
            (-0.36, 0.34),
            (0.08, 0.4),
            (0.42, 0.3),
            (0.68, 0.18),
            (0.88, 0.12),
        ],
        fill,
        samples_per_seg=6,
    )
    poly(
        draw,
        cell,
        [(0.16, -0.16), (0.02, -0.5), (0.36, -0.2)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(0.16, -0.22), (0.1, -0.4), (0.3, -0.24)],
        mix(fill, PINK, 0.45),
        smooth=False,
    )
    ring(draw, cell, (-0.58, -0.02), 0.13, 0.065, fill, mix(fill, WHITE, 0.55))
    blob(draw, cell, (0.74, 0.06), (0.16, 0.12), snout)
    dots(draw, cell, [(0.68, 0.06), (0.8, 0.07)], 0.022, ink)
    highlight(draw, cell, (-0.12, -0.12), (0.16, 0.12), fill)
    _eye(draw, cell, (0.48, -0.12), 0.05)


def recipe_horse(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_horse"]
    ink = cell.tokens.INK
    mane = mix(fill, ink, 0.5)
    ground_shadow(draw, cell, footprint_width=0.8, y=0.86)
    legs = (-0.38, -0.14, 0.18, 0.4)
    _quad_legs(draw, cell, legs, 0.42, 0.58, 0.12, fill)
    _hooves(draw, cell, legs, 0.7, fill)
    poly(
        draw,
        cell,
        [(-0.42, -0.06), (-0.76, -0.08), (-0.7, 0.4), (-0.52, 0.36), (-0.46, 0.08)],
        mane,
        samples_per_seg=5,
    )
    # Long face and neck — the mane and tail carry the horse cue.
    poly(
        draw,
        cell,
        [
            (0.9, -0.18),
            (0.7, -0.28),
            (0.54, -0.52),
            (0.36, -0.38),
            (0.16, -0.2),
            (-0.12, -0.28),
            (-0.46, -0.12),
            (-0.54, 0.1),
            (-0.18, 0.22),
            (0.22, 0.24),
            (0.42, 0.04),
            (0.5, -0.14),
            (0.68, -0.1),
            (0.9, -0.06),
        ],
        fill,
        samples_per_seg=6,
    )
    # Crest stays on the neck so it reads as a mane, not a saddle.
    poly(
        draw,
        cell,
        [
            (0.5, -0.46),
            (0.36, -0.66),
            (0.24, -0.4),
            (0.1, -0.56),
            (0.0, -0.3),
            (0.14, -0.26),
            (0.3, -0.34),
            (0.44, -0.38),
        ],
        mane,
        smooth=False,
    )
    poly(draw, cell, [(0.4, -0.4), (0.32, -0.66), (0.52, -0.44)], fill, smooth=False)
    blob(draw, cell, (0.72, -0.28), (0.045, 0.12), mix(fill, WHITE, 0.62), outline=False)
    highlight(draw, cell, (-0.22, -0.18), (0.08, 0.05), fill, amount=0.28)
    dots(draw, cell, [(0.84, -0.12)], 0.02, ink)
    _eye(draw, cell, (0.58, -0.32), 0.045)


def recipe_duck(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_duck"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.62, y=0.8)
    for x in (-0.02, 0.22):
        capsule(draw, cell, (x, 0.5), 0.18, 0.07, BILL, axis="y")
        capsule(draw, cell, (x, 0.58), 0.18, 0.05, BILL, axis="x")
    poly(
        draw,
        cell,
        [(-0.38, 0.02), (-0.62, -0.06), (-0.58, 0.16), (-0.32, 0.14)],
        fill,
        smooth=False,
    )
    capsule_between(draw, cell, (0.1, 0.02), (0.3, -0.2), 0.18, fill)
    # Separate round body and head — a single poly collapsed into a diamond.
    blob(draw, cell, (-0.08, 0.12), (0.4, 0.28), fill)
    blob(draw, cell, (0.34, -0.32), (0.22, 0.2), fill)
    blob(draw, cell, (-0.06, 0.1), (0.18, 0.12), mix(fill, ink, 0.16), outline=False)
    # Flat orange bill — the duck cue against the round yellow body.
    poly(
        draw,
        cell,
        [(0.46, -0.38), (0.9, -0.34), (0.92, -0.2), (0.46, -0.22)],
        BILL,
        smooth=False,
    )
    dots(draw, cell, [(0.78, -0.28)], 0.016, ink)
    highlight(draw, cell, (0.22, -0.4), (0.08, 0.06), fill)
    _eye(draw, cell, (0.4, -0.32), 0.048)


def recipe_whale(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_whale"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.72, y=0.58)
    # Shallow wide fluke — a tall fork reads as a fish tail.
    poly(
        draw,
        cell,
        [(-0.55, -0.02), (-0.94, -0.16), (-0.76, 0.0), (-0.94, 0.14), (-0.52, 0.04)],
        fill,
        smooth=False,
    )
    # Square head, heavy front, narrow peduncle.
    poly(
        draw,
        cell,
        [
            (0.55, -0.36),
            (0.78, -0.28),
            (0.88, -0.06),
            (0.88, 0.18),
            (0.62, 0.34),
            (0.18, 0.28),
            (-0.22, 0.12),
            (-0.62, 0.02),
            (-0.55, -0.08),
            (-0.22, -0.26),
            (0.18, -0.4),
        ],
        fill,
        samples_per_seg=5,
    )
    poly(draw, cell, [(0.15, 0.08), (0.42, 0.28), (0.05, 0.26)], fill, smooth=False)
    blob(draw, cell, (0.28, 0.12), (0.28, 0.12), mix(fill, WHITE, 0.55), outline=False)
    dots(draw, cell, [(0.42, -0.28)], 0.02, ink)
    for center, radius in (
        ((0.4, -0.52), 0.05),
        ((0.5, -0.68), 0.065),
        ((0.32, -0.66), 0.045),
        ((0.42, -0.84), 0.055),
    ):
        blob(draw, cell, center, radius, SPRAY, outline=False)
    highlight(draw, cell, (0.35, -0.16), (0.16, 0.1), fill)
    _eye(draw, cell, (0.62, -0.04), 0.04)


def recipe_shark(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_shark"]
    ink = cell.tokens.INK
    gill = mix(fill, ink, 0.45)
    ground_shadow(draw, cell, footprint_width=0.72, y=0.58)
    poly(
        draw,
        cell,
        [(-0.5, -0.02), (-0.92, -0.4), (-0.66, 0.02), (-0.9, 0.26), (-0.46, 0.08)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [
            (0.9, 0.0),
            (0.55, -0.18),
            (0.05, -0.14),
            (-0.42, -0.04),
            (-0.62, 0.02),
            (-0.38, 0.12),
            (0.12, 0.24),
            (0.58, 0.14),
            (0.88, 0.08),
        ],
        fill,
        samples_per_seg=5,
    )
    # Tall triangle dorsal is the shark cue; belly and gills keep it from reading as a whale.
    poly(draw, cell, [(0.22, -0.12), (0.02, -0.68), (-0.16, -0.08)], fill, smooth=False)
    poly(draw, cell, [(0.12, 0.08), (0.38, 0.28), (0.02, 0.3)], fill, smooth=False)
    blob(draw, cell, (0.12, 0.1), (0.36, 0.08), mix(fill, WHITE, 0.78), outline=False)
    for x in (0.48, 0.38, 0.28):
        poly(draw, cell, [(x, -0.06), (x - 0.02, 0.08)], gill, closed=False, outline=False, smooth=False)
    poly(draw, cell, [(0.62, 0.06), (0.84, 0.1), (0.64, 0.14)], gill, smooth=False)
    highlight(draw, cell, (0.2, -0.08), (0.12, 0.06), fill)
    _eye(draw, cell, (0.62, -0.08), 0.04)


def recipe_dolphin(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_dolphin"]
    ground_shadow(draw, cell, footprint_width=0.68, y=0.52)
    poly(
        draw,
        cell,
        [(-0.42, 0.0), (-0.82, -0.26), (-0.56, 0.02), (-0.84, 0.22), (-0.4, 0.08)],
        fill,
        smooth=False,
    )
    # Long beak and a short curved dorsal — slimmer than the whale, softer than the shark.
    poly(
        draw,
        cell,
        [
            (0.92, -0.02),
            (0.66, -0.1),
            (0.48, -0.3),
            (0.18, -0.18),
            (-0.22, -0.06),
            (-0.5, 0.0),
            (-0.28, 0.12),
            (0.2, 0.2),
            (0.55, 0.06),
            (0.78, 0.04),
        ],
        fill,
        samples_per_seg=5,
    )
    poly(draw, cell, [(0.08, -0.14), (-0.02, -0.48), (-0.16, -0.08)], fill, smooth=False)
    blob(draw, cell, (0.15, 0.08), (0.28, 0.08), mix(fill, WHITE, 0.5), outline=False)
    poly(
        draw,
        cell,
        [(0.58, 0.0), (0.72, 0.05), (0.86, 0.0)],
        mix(fill, cell.tokens.INK, 0.35),
        closed=False,
        outline=False,
        smooth=True,
        samples_per_seg=4,
    )
    highlight(draw, cell, (0.15, -0.14), (0.12, 0.08), fill)
    _eye(draw, cell, (0.5, -0.16), 0.042)


def recipe_seal(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_seal"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.7, y=0.62)
    # Sausage body, dog-like nose, whiskers, flippers — no dorsal fin.
    poly(
        draw,
        cell,
        [
            (0.72, 0.02),
            (0.5, -0.22),
            (0.16, -0.26),
            (-0.28, -0.14),
            (-0.68, 0.04),
            (-0.48, 0.24),
            (0.08, 0.34),
            (0.5, 0.22),
            (0.76, 0.1),
        ],
        fill,
        samples_per_seg=6,
    )
    poly(draw, cell, [(0.2, 0.12), (0.52, 0.32), (0.22, 0.42), (0.02, 0.22)], fill, smooth=False)
    poly(draw, cell, [(-0.55, 0.08), (-0.82, -0.02), (-0.78, 0.2), (-0.5, 0.18)], fill, smooth=False)
    blob(draw, cell, (0.12, 0.16), (0.28, 0.1), mix(fill, WHITE, 0.45), outline=False)
    blob(draw, cell, (0.7, 0.04), (0.06, 0.045), ink, outline=False)
    for dy in (-0.04, 0.02, 0.08):
        poly(
            draw,
            cell,
            [(0.64, 0.02 + dy), (0.9, dy)],
            ink,
            closed=False,
            outline=False,
            smooth=False,
        )
    highlight(draw, cell, (0.05, -0.1), (0.16, 0.08), fill)
    _eye(draw, cell, (0.42, -0.08), 0.055)


def recipe_crab(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_crab"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.8, y=0.72)
    for side in (-1, 1):
        for y0, x1, y1 in ((-0.02, 0.78, -0.22), (0.12, 0.84, 0.16), (0.24, 0.7, 0.48)):
            capsule_between(draw, cell, (side * 0.28, y0), (side * x1, y1), 0.07, fill)
        # Open pincer: two tips with a notch between them.
        poly(
            draw,
            cell,
            [
                (side * 0.22, -0.08),
                (side * 0.5, -0.32),
                (side * 0.78, -0.52),
                (side * 0.58, -0.28),
                (side * 0.86, -0.16),
                (side * 0.48, -0.08),
                (side * 0.24, 0.06),
            ],
            fill,
            smooth=False,
        )
    blob(draw, cell, (0.0, 0.08), (0.38, 0.28), fill)
    highlight(draw, cell, (-0.12, -0.02), (0.12, 0.08), fill)
    for side in (-1, 1):
        capsule_between(draw, cell, (side * 0.1, -0.12), (side * 0.16, -0.42), 0.055, fill)
        _eye(draw, cell, (side * 0.17, -0.48), 0.05)
    dots(draw, cell, [(0.0, 0.12)], 0.03, mix(fill, ink, 0.35))


def recipe_turtle(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_turtle"]
    ink = cell.tokens.INK
    limb = mix(fill, ink, 0.22)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.78)
    for center in ((-0.42, -0.16), (0.42, -0.16), (-0.46, 0.28), (0.46, 0.28)):
        blob(draw, cell, center, (0.16, 0.11), limb)
    capsule(draw, cell, (0.0, 0.55), 0.16, 0.08, limb, axis="y")
    capsule_between(draw, cell, (0.0, -0.28), (0.0, -0.46), 0.12, fill)
    blob(draw, cell, (0.0, -0.52), (0.16, 0.13), fill)
    _eye(draw, cell, (-0.06, -0.54), 0.032)
    _eye(draw, cell, (0.06, -0.54), 0.032)
    # Domed shell covers the limb roots. A plain dome stays a shell; seam lines were reading as a face.
    blob(draw, cell, (0.0, 0.05), (0.48, 0.38), fill)
    blob(draw, cell, (0.0, 0.04), (0.3, 0.22), mix(fill, WHITE, 0.18), outline=False)
    highlight(draw, cell, (-0.12, -0.06), (0.1, 0.08), fill)


def recipe_octopus(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_octopus"]
    sucker = mix(fill, WHITE, 0.62)
    ground_shadow(draw, cell, footprint_width=0.62, y=0.86)
    arms = (
        ((-0.28, -0.08), (-0.62, -0.02), (-0.88, 0.18)),
        ((-0.2, -0.02), (-0.48, 0.22), (-0.62, 0.62)),
        ((-0.1, 0.02), (-0.22, 0.4), (-0.28, 0.88)),
        ((-0.02, 0.04), (-0.02, 0.46), (0.02, 0.9)),
        ((0.08, 0.02), (0.2, 0.42), (0.22, 0.86)),
        ((0.16, -0.02), (0.42, 0.28), (0.55, 0.68)),
        ((0.24, -0.06), (0.58, 0.08), (0.86, 0.28)),
        ((0.3, -0.12), (0.7, -0.08), (0.9, 0.05)),
    )
    for root, mid, tip in arms:
        bent_limb(
            draw,
            cell,
            a=root,
            b=mid,
            c=tip,
            thickness=0.11,
            fill=fill,
            join=0.45,
            ends=0.35,
        )
    blob(draw, cell, (0.0, -0.38), (0.4, 0.34), fill)
    highlight(draw, cell, (-0.14, -0.5), (0.14, 0.1), fill)
    _eye(draw, cell, (-0.12, -0.32), 0.055)
    _eye(draw, cell, (0.12, -0.32), 0.055)
    poly(
        draw,
        cell,
        [(-0.1, -0.16), (0.0, -0.08), (0.1, -0.16)],
        mix(fill, cell.tokens.INK, 0.35),
        closed=False,
        outline=False,
        smooth=True,
        samples_per_seg=4,
    )


def recipe_starfish(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_starfish"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.55, y=0.72)
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        radius = 0.84 if i % 2 == 0 else 0.34
        points.append((math.cos(angle) * radius, math.sin(angle) * radius))
    poly(draw, cell, points, fill, smooth=False)
    blob(draw, cell, (0.0, 0.02), 0.16, mix(fill, WHITE, 0.35), outline=False)
    arm_dots = []
    for i in range(5):
        angle = -math.pi / 2 + i * 2 * math.pi / 5
        arm_dots.append((math.cos(angle) * 0.5, math.sin(angle) * 0.5))
        arm_dots.append((math.cos(angle) * 0.68, math.sin(angle) * 0.68))
    dots(draw, cell, arm_dots, 0.035, mix(fill, ink, 0.28))
    highlight(draw, cell, (-0.08, -0.1), (0.1, 0.08), fill)
    _eye(draw, cell, (-0.1, -0.06), 0.04)
    _eye(draw, cell, (0.1, -0.06), 0.04)
