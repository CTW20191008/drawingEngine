"""Action verbs: move, daily routines, and play."""

from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import bent_limb, blob, capsule_between, ground_shadow, poly

WHITE = (255, 255, 255)
INK = (40, 36, 32)
SKIN = (240, 200, 168)
HAIR = (72, 48, 36)
SHOE = (56, 64, 80)


def _face(draw, cell, center, scale=1.0, sleep=False, sing=False):
    cx, cy = center
    blob(draw, cell, (cx, cy), 0.16 * scale, SKIN)
    blob(draw, cell, (cx, cy - 0.1 * scale), (0.15 * scale, 0.08 * scale), HAIR, outline=False)
    if sleep:
        poly(draw, cell, [(cx - 0.06 * scale, cy), (cx - 0.02 * scale, cy)], INK, closed=False, smooth=False)
        poly(draw, cell, [(cx + 0.02 * scale, cy), (cx + 0.06 * scale, cy)], INK, closed=False, smooth=False)
    else:
        blob(draw, cell, (cx - 0.05 * scale, cy - 0.01 * scale), 0.018 * scale, INK, outline=False)
        blob(draw, cell, (cx + 0.05 * scale, cy - 0.01 * scale), 0.018 * scale, INK, outline=False)
    if sing:
        blob(draw, cell, (cx, cy + 0.06 * scale), (0.03 * scale, 0.025 * scale), (196, 72, 72), outline=False)
    elif not sleep:
        poly(draw, cell, [(cx - 0.03 * scale, cy + 0.06 * scale), (cx + 0.03 * scale, cy + 0.06 * scale)], mix(SKIN, INK, 0.35), closed=False, smooth=False)


def recipe_run(draw, box):
    cell = Cell.from_box(box)
    shirt = (220, 72, 64)
    pants = (56, 96, 168)
    streak = mix(shirt, (180, 196, 214), 0.55)
    ground_shadow(draw, cell, footprint_width=0.78, y=0.92)
    # Speed lines behind the runner, like the reference
    for y, x0, x1 in (
        (-0.46, -0.62, -0.34),
        (-0.28, -0.7, -0.36),
        (-0.1, -0.66, -0.3),
        (0.08, -0.72, -0.4),
        (0.28, -0.64, -0.38),
        (0.5, -0.58, -0.28),
    ):
        poly(draw, cell, [(x0, y), (x1, y)], streak, closed=False, smooth=False)
    # Back leg trails down and behind; front knee stays high
    bent_limb(draw, cell, (-0.06, 0.06), (-0.26, 0.26), (-0.44, 0.52), 0.1, pants)
    bent_limb(draw, cell, (-0.02, -0.2), (-0.22, -0.1), (-0.32, 0.06), 0.08, mix(SKIN, INK, 0.08))
    blob(draw, cell, (-0.48, 0.56), (0.11, 0.04), SHOE, outline=False)
    blob(draw, cell, (-0.4, 0.58), (0.045, 0.028), SHOE, outline=False)
    blob(draw, cell, (-0.34, 0.06), 0.034, SKIN, outline=False)
    # Upright forward lean, not a crouch
    capsule_between(draw, cell, (0.12, -0.28), (-0.04, 0.08), 0.2, shirt)
    blob(draw, cell, (0.18, -0.48), 0.15, SKIN)
    blob(draw, cell, (0.1, -0.58), (0.135, 0.07), HAIR, outline=False)
    blob(draw, cell, (0.04, -0.48), (0.05, 0.09), HAIR, outline=False)
    blob(draw, cell, (0.24, -0.49), 0.017, INK, outline=False)
    blob(draw, cell, (0.31, -0.45), (0.02, 0.015), SKIN)
    poly(draw, cell, [(0.22, -0.39), (0.28, -0.38)], mix(SKIN, INK, 0.35), closed=False, smooth=False)
    # High front knee, hanging shin, pumping front arm
    bent_limb(draw, cell, (0.0, 0.04), (0.38, -0.1), (0.28, 0.2), 0.105, pants)
    bent_limb(draw, cell, (0.12, -0.22), (0.3, -0.16), (0.26, -0.38), 0.08, SKIN)
    blob(draw, cell, (0.3, 0.24), (0.1, 0.036), SHOE, outline=False)
    blob(draw, cell, (0.38, 0.24), (0.04, 0.026), SHOE, outline=False)
    blob(draw, cell, (0.26, -0.4), 0.034, SKIN, outline=False)


def recipe_jump(draw, box):
    cell = Cell.from_box(box)
    shirt = (56, 148, 196)
    pants = (232, 140, 56)
    ground_shadow(draw, cell, footprint_width=0.45, y=0.92)
    _face(draw, cell, (0.0, -0.52))
    capsule_between(draw, cell, (0.0, -0.32), (0.0, 0.08), 0.22, shirt)
    bent_limb(draw, cell, (-0.08, -0.22), (-0.32, -0.42), (-0.22, -0.62), 0.08, SKIN)
    bent_limb(draw, cell, (0.08, -0.22), (0.32, -0.42), (0.22, -0.62), 0.08, SKIN)
    bent_limb(draw, cell, (-0.06, 0.06), (-0.22, 0.28), (-0.12, 0.48), 0.09, pants)
    bent_limb(draw, cell, (0.06, 0.06), (0.22, 0.28), (0.12, 0.48), 0.09, pants)
    blob(draw, cell, (-0.14, 0.52), (0.08, 0.04), SHOE, outline=False)
    blob(draw, cell, (0.14, 0.52), (0.08, 0.04), SHOE, outline=False)


def recipe_walk(draw, box):
    cell = Cell.from_box(box)
    shirt = (72, 156, 96)
    pants = (88, 72, 56)
    pack = (56, 132, 148)
    ground_shadow(draw, cell, footprint_width=0.9, y=0.92)
    poly(draw, cell, [(-0.66, 0.74), (0.66, 0.74)], mix(SHOE, (180, 160, 140), 0.35), closed=False, smooth=False)
    # Back leg trails with the heel lifted; back arm swings behind the pack
    bent_limb(draw, cell, (-0.02, 0.14), (-0.2, 0.34), (-0.38, 0.5), 0.1, pants)
    bent_limb(draw, cell, (-0.04, -0.1), (-0.18, 0.04), (-0.12, 0.18), 0.075, mix(SKIN, INK, 0.08))
    blob(draw, cell, (-0.4, 0.54), (0.1, 0.034), SHOE, outline=False)
    blob(draw, cell, (-0.32, 0.6), (0.05, 0.028), SHOE, outline=False)
    blob(draw, cell, (-0.2, -0.02), (0.11, 0.16), pack)
    poly(draw, cell, [(-0.12, -0.16), (-0.02, -0.22), (0.04, -0.12)], mix(pack, INK, 0.2), closed=False, smooth=False)
    # Upright torso
    capsule_between(draw, cell, (0.02, -0.24), (0.0, 0.16), 0.2, shirt)
    blob(draw, cell, (0.06, -0.46), 0.155, SKIN)
    blob(draw, cell, (-0.02, -0.56), (0.14, 0.075), HAIR, outline=False)
    blob(draw, cell, (-0.08, -0.46), (0.055, 0.095), HAIR, outline=False)
    blob(draw, cell, (0.12, -0.47), 0.017, INK, outline=False)
    blob(draw, cell, (0.19, -0.43), (0.02, 0.015), SKIN)
    poly(draw, cell, [(0.1, -0.37), (0.16, -0.36)], mix(SKIN, INK, 0.35), closed=False, smooth=False)
    # Front leg steps forward, foot flat; front arm bends ahead
    bent_limb(draw, cell, (0.02, 0.14), (0.28, 0.34), (0.34, 0.64), 0.1, pants)
    bent_limb(draw, cell, (0.08, -0.1), (0.24, 0.02), (0.38, -0.04), 0.08, SKIN)
    blob(draw, cell, (0.36, 0.68), (0.13, 0.036), SHOE, outline=False)
    blob(draw, cell, (0.46, 0.68), (0.045, 0.028), SHOE, outline=False)
    blob(draw, cell, (0.4, -0.04), 0.032, SKIN, outline=False)


def recipe_sit(draw, box):
    cell = Cell.from_box(box)
    shirt = (196, 92, 140)
    pants = (72, 88, 140)
    chair = (168, 120, 72)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.9)
    # Chair
    poly(draw, cell, [(-0.28, 0.18), (0.32, 0.18), (0.32, 0.3), (-0.28, 0.3)], chair, smooth=False)
    poly(draw, cell, [(0.22, -0.22), (0.34, -0.22), (0.34, 0.3), (0.22, 0.3)], chair, smooth=False)
    poly(draw, cell, [(-0.24, 0.3), (-0.18, 0.3), (-0.18, 0.68), (-0.24, 0.68)], mix(chair, INK, 0.15), smooth=False)
    poly(draw, cell, [(0.22, 0.3), (0.28, 0.3), (0.28, 0.68), (0.22, 0.68)], mix(chair, INK, 0.15), smooth=False)
    _face(draw, cell, (-0.02, -0.42))
    capsule_between(draw, cell, (-0.02, -0.22), (-0.02, 0.12), 0.22, shirt)
    bent_limb(draw, cell, (-0.1, -0.1), (-0.28, 0.02), (-0.22, 0.16), 0.08, SKIN)
    bent_limb(draw, cell, (0.06, -0.1), (0.16, 0.04), (0.08, 0.16), 0.08, SKIN)
    # Seated legs forward
    capsule_between(draw, cell, (-0.08, 0.16), (-0.28, 0.28), 0.1, pants)
    capsule_between(draw, cell, (-0.28, 0.28), (-0.28, 0.62), 0.09, pants)
    capsule_between(draw, cell, (0.04, 0.16), (0.12, 0.28), 0.1, pants)
    capsule_between(draw, cell, (0.12, 0.28), (0.12, 0.62), 0.09, pants)
    blob(draw, cell, (-0.28, 0.66), (0.08, 0.04), SHOE, outline=False)
    blob(draw, cell, (0.12, 0.66), (0.08, 0.04), SHOE, outline=False)


def recipe_eat(draw, box):
    cell = Cell.from_box(box)
    shirt = (232, 140, 56)
    pants = (72, 96, 140)
    food = (220, 72, 64)
    ground_shadow(draw, cell, footprint_width=0.55, y=0.9)
    _face(draw, cell, (0.0, -0.42))
    capsule_between(draw, cell, (0.0, -0.22), (0.0, 0.16), 0.22, shirt)
    bent_limb(draw, cell, (-0.08, -0.1), (-0.22, 0.08), (-0.12, 0.2), 0.08, SKIN)
    # Arm bringing food to mouth
    bent_limb(draw, cell, (0.08, -0.12), (0.28, -0.08), (0.16, -0.28), 0.08, SKIN)
    blob(draw, cell, (0.14, -0.34), 0.08, food)
    blob(draw, cell, (0.14, -0.4), 0.03, (72, 148, 72), outline=False)
    bent_limb(draw, cell, (-0.05, 0.14), (-0.12, 0.4), (-0.14, 0.64), 0.09, pants)
    bent_limb(draw, cell, (0.05, 0.14), (0.12, 0.4), (0.14, 0.64), 0.09, pants)
    blob(draw, cell, (-0.16, 0.68), (0.08, 0.04), SHOE, outline=False)
    blob(draw, cell, (0.16, 0.68), (0.08, 0.04), SHOE, outline=False)


def recipe_drink(draw, box):
    cell = Cell.from_box(box)
    shirt = (64, 140, 188)
    pants = (96, 72, 56)
    cup = (236, 236, 240)
    juice = (240, 140, 48)
    ground_shadow(draw, cell, footprint_width=0.55, y=0.9)
    _face(draw, cell, (-0.04, -0.4))
    capsule_between(draw, cell, (-0.02, -0.2), (-0.02, 0.16), 0.22, shirt)
    bent_limb(draw, cell, (-0.1, -0.08), (-0.24, 0.08), (-0.14, 0.2), 0.08, SKIN)
    bent_limb(draw, cell, (0.06, -0.1), (0.22, -0.16), (0.18, -0.32), 0.08, SKIN)
    # Cup at mouth
    poly(draw, cell, [(0.1, -0.42), (0.28, -0.42), (0.26, -0.18), (0.12, -0.18)], cup, smooth=False)
    poly(draw, cell, [(0.13, -0.28), (0.25, -0.28), (0.24, -0.2), (0.14, -0.2)], juice, smooth=False, outline=False)
    bent_limb(draw, cell, (-0.06, 0.14), (-0.12, 0.4), (-0.14, 0.64), 0.09, pants)
    bent_limb(draw, cell, (0.04, 0.14), (0.1, 0.4), (0.12, 0.64), 0.09, pants)
    blob(draw, cell, (-0.16, 0.68), (0.08, 0.04), SHOE, outline=False)
    blob(draw, cell, (0.14, 0.68), (0.08, 0.04), SHOE, outline=False)


def recipe_sleep(draw, box):
    cell = Cell.from_box(box)
    blanket = (96, 132, 196)
    pillow = (244, 236, 220)
    bed = (168, 120, 72)
    ground_shadow(draw, cell, footprint_width=0.85, y=0.9)
    # Bed
    poly(draw, cell, [(-0.7, 0.18), (0.7, 0.18), (0.7, 0.42), (-0.7, 0.42)], bed, smooth=False)
    poly(draw, cell, [(-0.62, 0.42), (-0.54, 0.42), (-0.54, 0.68), (-0.62, 0.68)], mix(bed, INK, 0.15), smooth=False)
    poly(draw, cell, [(0.54, 0.42), (0.62, 0.42), (0.62, 0.68), (0.54, 0.68)], mix(bed, INK, 0.15), smooth=False)
    blob(draw, cell, (-0.42, 0.08), (0.18, 0.1), pillow)
    _face(draw, cell, (-0.38, -0.02), scale=0.9, sleep=True)
    # Body under blanket
    poly(draw, cell, [(-0.22, -0.02), (0.55, 0.02), (0.58, 0.28), (-0.18, 0.28)], blanket, smooth=True)
    poly(draw, cell, [(-0.1, 0.08), (0.4, 0.1)], mix(blanket, WHITE, 0.25), closed=False, smooth=False)
    # Zzz
    poly(draw, cell, [(0.28, -0.42), (0.42, -0.42), (0.28, -0.28), (0.42, -0.28)], INK, closed=False, smooth=False)
    poly(draw, cell, [(0.46, -0.58), (0.58, -0.58), (0.46, -0.46), (0.58, -0.46)], INK, closed=False, smooth=False)


def recipe_read(draw, box):
    cell = Cell.from_box(box)
    shirt = (88, 120, 176)
    pants = (72, 72, 80)
    book = (196, 72, 64)
    page = (248, 244, 232)
    ground_shadow(draw, cell, footprint_width=0.6, y=0.9)
    _face(draw, cell, (0.0, -0.48))
    capsule_between(draw, cell, (0.0, -0.28), (0.0, 0.1), 0.22, shirt)
    # Arms holding book
    bent_limb(draw, cell, (-0.08, -0.14), (-0.28, 0.02), (-0.18, 0.16), 0.08, SKIN)
    bent_limb(draw, cell, (0.08, -0.14), (0.28, 0.02), (0.18, 0.16), 0.08, SKIN)
    poly(draw, cell, [(-0.32, -0.02), (0.0, 0.06), (0.0, 0.28), (-0.32, 0.2)], book, smooth=False)
    poly(draw, cell, [(0.32, -0.02), (0.0, 0.06), (0.0, 0.28), (0.32, 0.2)], mix(book, INK, 0.12), smooth=False)
    poly(draw, cell, [(-0.28, 0.02), (-0.04, 0.08), (-0.04, 0.24), (-0.28, 0.18)], page, smooth=False, outline=False)
    poly(draw, cell, [(0.28, 0.02), (0.04, 0.08), (0.04, 0.24), (0.28, 0.18)], page, smooth=False, outline=False)
    bent_limb(draw, cell, (-0.05, 0.1), (-0.12, 0.38), (-0.14, 0.62), 0.09, pants)
    bent_limb(draw, cell, (0.05, 0.1), (0.12, 0.38), (0.14, 0.62), 0.09, pants)
    blob(draw, cell, (-0.16, 0.66), (0.08, 0.04), SHOE, outline=False)
    blob(draw, cell, (0.16, 0.66), (0.08, 0.04), SHOE, outline=False)


def recipe_play(draw, box):
    cell = Cell.from_box(box)
    shirt = (220, 88, 64)
    pants = (56, 96, 168)
    ball = (240, 196, 48)
    ground_shadow(draw, cell, footprint_width=0.75, y=0.9)
    _face(draw, cell, (-0.18, -0.42))
    capsule_between(draw, cell, (-0.16, -0.22), (-0.12, 0.14), 0.22, shirt)
    bent_limb(draw, cell, (-0.22, -0.1), (-0.4, 0.02), (-0.32, 0.16), 0.08, SKIN)
    bent_limb(draw, cell, (-0.08, -0.1), (0.08, 0.02), (0.02, 0.16), 0.08, SKIN)
    bent_limb(draw, cell, (-0.16, 0.12), (-0.28, 0.36), (-0.22, 0.6), 0.09, pants)
    # Kicking leg
    bent_limb(draw, cell, (-0.08, 0.12), (0.12, 0.22), (0.28, 0.18), 0.09, pants)
    blob(draw, cell, (-0.24, 0.64), (0.08, 0.04), SHOE, outline=False)
    blob(draw, cell, (0.32, 0.16), (0.08, 0.04), SHOE, outline=False)
    blob(draw, cell, (0.48, 0.28), 0.16, ball)
    blob(draw, cell, (0.42, 0.2), 0.04, mix(ball, WHITE, 0.4), outline=False)


def recipe_sing(draw, box):
    cell = Cell.from_box(box)
    shirt = (168, 72, 168)
    pants = (72, 88, 140)
    note = (56, 56, 64)
    ground_shadow(draw, cell, footprint_width=0.55, y=0.9)
    _face(draw, cell, (0.0, -0.42), sing=True)
    capsule_between(draw, cell, (0.0, -0.22), (0.0, 0.16), 0.22, shirt)
    bent_limb(draw, cell, (-0.08, -0.1), (-0.28, -0.22), (-0.22, -0.4), 0.08, SKIN)
    bent_limb(draw, cell, (0.08, -0.1), (0.26, 0.02), (0.18, 0.16), 0.08, SKIN)
    # Microphone
    capsule_between(draw, cell, (-0.22, -0.4), (-0.18, -0.22), 0.05, (88, 88, 96))
    blob(draw, cell, (-0.24, -0.46), 0.06, (48, 48, 56))
    bent_limb(draw, cell, (-0.05, 0.14), (-0.12, 0.4), (-0.14, 0.64), 0.09, pants)
    bent_limb(draw, cell, (0.05, 0.14), (0.12, 0.4), (0.14, 0.64), 0.09, pants)
    blob(draw, cell, (-0.16, 0.68), (0.08, 0.04), SHOE, outline=False)
    blob(draw, cell, (0.16, 0.68), (0.08, 0.04), SHOE, outline=False)
    # Music notes
    blob(draw, cell, (0.38, -0.28), 0.05, note, outline=False)
    poly(draw, cell, [(0.42, -0.28), (0.42, -0.52)], note, closed=False, smooth=False)
    poly(draw, cell, [(0.42, -0.52), (0.54, -0.46)], note, closed=False, smooth=False)
    blob(draw, cell, (0.52, -0.18), 0.04, note, outline=False)
    poly(draw, cell, [(0.56, -0.18), (0.56, -0.38)], note, closed=False, smooth=False)


def recipe_dance(draw, box):
    cell = Cell.from_box(box)
    shirt = (232, 96, 140)
    pants = (72, 72, 168)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.9)
    _face(draw, cell, (0.0, -0.48))
    capsule_between(draw, cell, (0.0, -0.28), (0.0, 0.1), 0.22, shirt)
    # Arms wide and high, classic dance pose
    bent_limb(draw, cell, (-0.08, -0.18), (-0.34, -0.34), (-0.5, -0.22), 0.08, SKIN)
    bent_limb(draw, cell, (0.08, -0.18), (0.34, -0.36), (0.5, -0.2), 0.08, SKIN)
    # Standing leg + lifted knee
    bent_limb(draw, cell, (-0.04, 0.08), (-0.1, 0.36), (-0.12, 0.64), 0.09, pants)
    bent_limb(draw, cell, (0.04, 0.08), (0.28, 0.0), (0.22, 0.22), 0.09, pants)
    blob(draw, cell, (-0.14, 0.68), (0.09, 0.04), SHOE, outline=False)
    blob(draw, cell, (0.24, 0.26), (0.08, 0.04), SHOE, outline=False)
    # Music notes so dance reads apart from jump
    note = (72, 56, 88)
    blob(draw, cell, (0.42, -0.48), 0.04, note, outline=False)
    poly(draw, cell, [(0.46, -0.48), (0.46, -0.66)], note, closed=False, smooth=False)


def recipe_swim(draw, box):
    cell = Cell.from_box(box)
    suit = (40, 120, 188)
    water = (88, 176, 220)
    water_d = mix(water, INK, 0.12)
    ground_shadow(draw, cell, footprint_width=0.85, y=0.9)
    # Water, with the swimmer lying in it
    poly(draw, cell, [(-0.85, -0.02), (0.85, -0.02), (0.85, 0.62), (-0.85, 0.62)], water, smooth=False, outline=False)
    # Swimmer horizontal, head above the waterline
    _face(draw, cell, (-0.42, -0.16), scale=0.85)
    capsule_between(draw, cell, (-0.28, -0.02), (0.22, 0.04), 0.18, suit)
    # Stroke arm above water
    bent_limb(draw, cell, (-0.18, -0.06), (-0.06, -0.28), (0.14, -0.34), 0.07, SKIN)
    bent_limb(draw, cell, (0.1, 0.02), (0.3, 0.1), (0.44, 0.04), 0.07, SKIN)
    # Legs kicking
    capsule_between(draw, cell, (0.2, 0.02), (0.48, -0.08), 0.08, SKIN)
    capsule_between(draw, cell, (0.2, 0.06), (0.5, 0.16), 0.08, SKIN)
    blob(draw, cell, (0.52, -0.1), (0.06, 0.03), SKIN, outline=False)
    blob(draw, cell, (0.54, 0.18), (0.06, 0.03), SKIN, outline=False)
    # Waves over the body so swimming reads clearly
    for y in (0.08, 0.24, 0.4, 0.54):
        poly(draw, cell, [(-0.8, y), (-0.5, y - 0.04), (-0.2, y), (0.1, y - 0.04), (0.4, y), (0.75, y - 0.04)], water_d, closed=False, smooth=True)
