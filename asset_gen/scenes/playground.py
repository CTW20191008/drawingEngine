from ..geom.cell import Cell
from ..parts import child_face
from ..primitives import blob, capsule_between, ground_shadow, poly, rect, round_rect

INK = (28, 22, 18)
SKY = (126, 196, 232)
GRASS = (118, 176, 92)
SAND = (232, 206, 142)
WOOD = (168, 112, 64)
METAL = (88, 108, 128)
RED = (212, 72, 64)
BLUE = (64, 124, 196)
YELLOW = (236, 188, 64)
SKIN = (240, 200, 168)
SHIRT_KID = (220, 84, 72)
SHIRT_PARENT = (64, 124, 168)
SHIRT_KEEPER = (72, 148, 96)
WHITE = (255, 255, 255)
HAIR = (72, 48, 36)
PANTS = (56, 64, 80)
TREE_LEAF = (56, 140, 72)
TREE_LEAF_DARK = (40, 112, 58)
HORIZON = 0.26


def _inner_frame(size):
    margin = size * 0.022
    return margin + size * 0.012


def paint_playground_backdrop(draw, size):
    inner = _inner_frame(size)
    horizon = size * HORIZON
    draw.rectangle([inner, inner, size - inner, horizon], fill=SKY)
    draw.rectangle([inner, horizon, size - inner, size - inner], fill=GRASS)
    # Keep clouds in the top sky band so they sit above ride roofs and platforms.
    draw.ellipse([size * 0.38, size * 0.046, size * 0.52, size * 0.092], fill=WHITE)
    draw.ellipse([size * 0.455, size * 0.050, size * 0.575, size * 0.090], fill=WHITE)


def paint_playground_trees(draw, size):
    inner = _inner_frame(size)
    for cx, cy, scale in (
        (0.50, 0.86, 1.00),
        (0.58, 0.91, 0.78),
    ):
        _paint_tree(draw, size, cx, cy, scale, inner)


def _tree_geometry(size, cx, cy, scale, inner):
    x = size * cx
    y = size * cy
    trunk_w = size * 0.012 * scale
    trunk_h = size * 0.055 * scale
    canopy_r = size * 0.038 * scale
    stroke = max(2, int(size * 0.003))
    left = max(inner + 2, x - trunk_w)
    right = min(size - inner - 2, x + trunk_w)
    canopy_top = y - trunk_h - canopy_r * 1.15
    canopy_bottom = canopy_top + canopy_r * 1.7
    # Raise the trunk into the canopy so the two shapes overlap with no grass gap.
    overlap = max(stroke + 2, canopy_r * 0.28)
    top = canopy_bottom - overlap
    bottom = min(size - inner - 2, y + trunk_h)
    return {
        "x": x,
        "canopy_r": canopy_r,
        "canopy_top": canopy_top,
        "stroke": stroke,
        "trunk": (left, top, right, bottom),
        "canopy": (x - canopy_r, canopy_top, x + canopy_r, canopy_bottom),
    }


def _paint_tree(draw, size, cx, cy, scale, inner):
    geom = _tree_geometry(size, cx, cy, scale, inner)
    x = geom["x"]
    canopy_r = geom["canopy_r"]
    canopy_top = geom["canopy_top"]
    stroke = geom["stroke"]
    draw.rectangle(list(geom["trunk"]), fill=WOOD, outline=INK, width=stroke)
    draw.ellipse(list(geom["canopy"]), fill=TREE_LEAF, outline=INK, width=stroke)
    draw.ellipse(
        [x - canopy_r * 0.72, canopy_top + canopy_r * 0.18, x + canopy_r * 0.55, canopy_top + canopy_r * 1.35],
        fill=TREE_LEAF_DARK,
        outline=None,
    )


def recipe_slide(draw, box):
    cell = Cell.from_box(box)
    ground_shadow(draw, cell, footprint_width=0.86, y=0.9)
    capsule_between(draw, cell, (-0.62, 0.72), (-0.62, -0.38), 0.055, METAL)
    capsule_between(draw, cell, (-0.38, 0.72), (-0.38, -0.38), 0.055, METAL)
    for y in (0.52, 0.28, 0.04, -0.20):
        capsule_between(draw, cell, (-0.62, y), (-0.38, y), 0.04, YELLOW)
    capsule_between(draw, cell, (-0.50, -0.38), (-0.50, 0.72), 0.05, METAL)
    rect(draw, cell, -0.72, -0.58, -0.28, -0.40, YELLOW)
    capsule_between(draw, cell, (-0.70, -0.58), (-0.70, -0.78), 0.04, METAL)
    capsule_between(draw, cell, (-0.30, -0.58), (-0.30, -0.78), 0.04, METAL)
    capsule_between(draw, cell, (-0.70, -0.78), (-0.30, -0.78), 0.04, METAL)
    poly(
        draw,
        cell,
        [(-0.28, -0.42), (0.70, 0.46), (0.54, 0.64), (-0.42, -0.22)],
        RED,
        smooth=False,
    )
    capsule_between(draw, cell, (-0.28, -0.50), (0.70, 0.38), 0.045, YELLOW)
    capsule_between(draw, cell, (-0.42, -0.14), (0.54, 0.72), 0.04, YELLOW)
    capsule_between(draw, cell, (0.42, 0.52), (0.42, 0.74), 0.05, METAL)


def recipe_swing(draw, box):
    cell = Cell.from_box(box)
    ground_shadow(draw, cell, footprint_width=0.8, y=0.9)
    capsule_between(draw, cell, (-0.55, 0.75), (-0.2, -0.7), 0.06, METAL)
    capsule_between(draw, cell, (0.55, 0.75), (0.2, -0.7), 0.06, METAL)
    capsule_between(draw, cell, (-0.28, -0.7), (0.28, -0.7), 0.05, METAL)
    capsule_between(draw, cell, (-0.12, -0.62), (-0.12, 0.15), 0.03, INK)
    capsule_between(draw, cell, (0.12, -0.62), (0.12, 0.15), 0.03, INK)
    round_rect(draw, cell, (0.0, 0.2), (0.56, 0.16), 0.04, WOOD)


def recipe_seesaw(draw, box):
    cell = Cell.from_box(box)
    ground_shadow(draw, cell, footprint_width=0.86, y=0.9)
    poly(draw, cell, [(-0.12, 0.55), (0.12, 0.55), (0.0, 0.1)], WOOD, smooth=False)
    poly(draw, cell, [(-0.75, -0.05), (0.75, 0.25), (0.75, 0.38), (-0.75, 0.08)], YELLOW, smooth=False)
    blob(draw, cell, (-0.62, -0.02), 0.08, RED)
    blob(draw, cell, (0.62, 0.28), 0.08, BLUE)


def recipe_climbing_frame(draw, box):
    cell = Cell.from_box(box)
    ground_shadow(draw, cell, footprint_width=0.84, y=0.9)
    for x in (-0.55, -0.18, 0.18, 0.55):
        capsule_between(draw, cell, (x, 0.7), (x, -0.65), 0.05, METAL)
    for y in (-0.5, -0.15, 0.2, 0.55):
        capsule_between(draw, cell, (-0.55, y), (0.55, y), 0.045, RED)


def recipe_sandpit(draw, box):
    cell = Cell.from_box(box)
    ground_shadow(draw, cell, footprint_width=0.86, y=0.9)
    round_rect(draw, cell, (0.0, 0.1), (1.4, 0.9), 0.08, WOOD)
    round_rect(draw, cell, (0.0, 0.11), (1.1, 0.62), 0.06, SAND)


def recipe_spring_rider(draw, box):
    cell = Cell.from_box(box)
    ground_shadow(draw, cell, footprint_width=0.72, y=0.9)
    capsule_between(draw, cell, (-0.16, 0.74), (0.16, 0.74), 0.07, METAL)
    coil = [
        (0.00, 0.70),
        (0.12, 0.62),
        (-0.12, 0.54),
        (0.12, 0.46),
        (-0.12, 0.38),
        (0.10, 0.30),
        (0.00, 0.22),
    ]
    for a, b in zip(coil, coil[1:]):
        capsule_between(draw, cell, a, b, 0.055, METAL)
    blob(draw, cell, (-0.04, 0.04), (0.40, 0.20), RED)
    blob(draw, cell, (-0.42, -0.02), (0.10, 0.08), RED)
    capsule_between(draw, cell, (0.22, -0.02), (0.34, -0.28), 0.10, RED)
    blob(draw, cell, (0.40, -0.34), (0.18, 0.14), RED)
    blob(draw, cell, (0.56, -0.30), (0.10, 0.07), RED)
    poly(draw, cell, [(0.34, -0.46), (0.40, -0.62), (0.46, -0.44)], RED, smooth=False)
    blob(draw, cell, (0.42, -0.36), 0.035, INK, outline=False)
    capsule_between(draw, cell, (0.18, -0.10), (0.18, -0.32), 0.04, YELLOW)
    capsule_between(draw, cell, (0.30, -0.12), (0.30, -0.34), 0.04, YELLOW)
    round_rect(draw, cell, (-0.02, -0.10), (0.22, 0.10), 0.03, YELLOW)


def _draw_person(draw, box, shirt, pants, face):
    cell = Cell.from_box(box)
    ground_shadow(draw, cell, footprint_width=0.62, y=0.92)
    capsule_between(draw, cell, (-0.12, 0.28), (-0.14, 0.82), 0.10, pants)
    capsule_between(draw, cell, (0.12, 0.28), (0.14, 0.82), 0.10, pants)
    capsule_between(draw, cell, (-0.30, -0.10), (-0.46, 0.28), 0.09, shirt)
    capsule_between(draw, cell, (0.30, -0.10), (0.46, 0.28), 0.09, shirt)
    blob(draw, cell, (-0.48, 0.32), 0.07, SKIN)
    blob(draw, cell, (0.48, 0.32), 0.07, SKIN)
    round_rect(draw, cell, (0.0, 0.06), (0.62, 0.58), 0.10, shirt)
    capsule_between(draw, cell, (0.0, -0.18), (0.0, -0.34), 0.10, SKIN)
    face(draw, cell)


def recipe_kid(draw, box):
    def face(draw, cell):
        child_face(draw, cell, (0.0, -0.50), scale=1.35)

    _draw_person(draw, box, SHIRT_KID, BLUE, face)


def recipe_parent(draw, box):
    def face(draw, cell):
        blob(draw, cell, (0.0, -0.52), 0.24, SKIN)
        blob(draw, cell, (0.0, -0.68), (0.22, 0.11), HAIR, outline=False)
        blob(draw, cell, (-0.08, -0.52), 0.026, INK, outline=False)
        blob(draw, cell, (0.08, -0.52), 0.026, INK, outline=False)

    _draw_person(draw, box, SHIRT_PARENT, PANTS, face)


def recipe_playground_keeper(draw, box):
    def face(draw, cell):
        blob(draw, cell, (0.0, -0.50), 0.23, SKIN)
        blob(draw, cell, (0.0, -0.66), (0.24, 0.10), (48, 88, 56), outline=False)
        blob(draw, cell, (-0.07, -0.50), 0.024, INK, outline=False)
        blob(draw, cell, (0.07, -0.50), 0.024, INK, outline=False)

    _draw_person(draw, box, SHIRT_KEEPER, PANTS, face)


def _carousel_horse(draw, cell, x, fill):
    blob(draw, cell, (x, 0.10), (0.15, 0.09), fill)
    capsule_between(draw, cell, (x + 0.08, 0.06), (x + 0.16, -0.08), 0.055, fill)
    blob(draw, cell, (x + 0.20, -0.12), (0.09, 0.07), fill)
    blob(draw, cell, (x + 0.28, -0.10), (0.05, 0.035), fill)
    poly(draw, cell, [(x + 0.16, -0.18), (x + 0.19, -0.28), (x + 0.23, -0.16)], fill, smooth=False)
    blob(draw, cell, (x + 0.21, -0.13), 0.018, INK, outline=False)
    capsule_between(draw, cell, (x - 0.06, 0.16), (x - 0.08, 0.30), 0.03, fill)
    capsule_between(draw, cell, (x + 0.06, 0.16), (x + 0.08, 0.30), 0.03, fill)
    capsule_between(draw, cell, (x, 0.10), (x, -0.15), 0.028, METAL)


def recipe_carousel(draw, box):
    cell = Cell.from_box(box)
    ground_shadow(draw, cell, footprint_width=0.86, y=0.9)
    blob(draw, cell, (0.0, 0.35), (0.7, 0.18), WOOD)
    capsule_between(draw, cell, (0.0, 0.35), (0.0, -0.15), 0.06, METAL)
    poly(draw, cell, [(-0.72, -0.15), (0.72, -0.15), (0.0, -0.7)], RED, smooth=False)
    _carousel_horse(draw, cell, -0.40, YELLOW)
    _carousel_horse(draw, cell, 0.18, BLUE)


def recipe_roller_coaster(draw, box):
    cell = Cell.from_box(box)
    ground_shadow(draw, cell, footprint_width=0.92, y=0.9)

    ground_y = 0.74
    rail_gap = 0.09
    track = [
        (-0.86, 0.42),
        (-0.70, 0.26),
        (-0.54, -0.02),
        (-0.42, -0.34),
        (-0.32, -0.56),
        (-0.16, -0.60),
        (0.00, -0.60),
        (0.16, -0.60),
        (0.32, -0.56),
        (0.44, -0.26),
        (0.54, 0.10),
        (0.64, 0.22),
        (0.74, -0.08),
        (0.82, -0.26),
        (0.90, 0.42),
    ]

    for x, y in (track[0], track[4], track[6], track[11], track[13], track[14]):
        capsule_between(draw, cell, (x, y + rail_gap), (x, ground_y), 0.05, WOOD)
    capsule_between(draw, cell, (0.54, 0.28), (0.54, ground_y), 0.042, WOOD)

    lower = [(x, y + rail_gap) for x, y in track]
    upper = [(x, y - rail_gap) for x, y in track]
    poly(draw, cell, upper + list(reversed(lower)), WOOD, smooth=False)
    for a, b in zip(lower, lower[1:]):
        capsule_between(draw, cell, a, b, 0.042, METAL)
    for i in range(0, len(track), 2):
        x, y = track[i]
        capsule_between(draw, cell, (x, y - rail_gap), (x, y + rail_gap), 0.024, WOOD)
    for a, b in zip(upper, upper[1:]):
        capsule_between(draw, cell, a, b, 0.042, METAL)

    cars = (
        (-0.22, -0.78, RED),
        (0.00, -0.80, YELLOW),
        (0.22, -0.78, BLUE),
    )
    capsule_between(draw, cell, (-0.12, -0.76), (-0.10, -0.76), 0.028, METAL)
    capsule_between(draw, cell, (0.10, -0.76), (0.12, -0.76), 0.028, METAL)
    for cx, cy, fill in cars:
        blob(draw, cell, (cx - 0.055, cy + 0.095), 0.04, INK)
        blob(draw, cell, (cx + 0.055, cy + 0.095), 0.04, INK)
        round_rect(draw, cell, (cx, cy), (0.20, 0.15), 0.038, fill)
        round_rect(draw, cell, (cx, cy - 0.012), (0.09, 0.06), 0.015, WHITE, outline=False)


SCENE_DRAWERS = {
    "item_slide": recipe_slide,
    "item_swing": recipe_swing,
    "item_seesaw": recipe_seesaw,
    "item_climbing_frame": recipe_climbing_frame,
    "item_sandpit": recipe_sandpit,
    "item_spring_rider": recipe_spring_rider,
    "item_spring_rider_02": recipe_spring_rider,
    "item_kid": recipe_kid,
    "item_kid_02": recipe_kid,
    "item_parent": recipe_parent,
    "item_parent_02": recipe_parent,
    "item_carousel": recipe_carousel,
    "item_roller_coaster": recipe_roller_coaster,
    "item_playground_keeper": recipe_playground_keeper,
}
