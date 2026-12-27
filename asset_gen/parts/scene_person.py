"""Shared scene people: turned head, kid torso, and standing watcher."""

from ..geom.cell import Cell
from ..primitives import blob
from ..scenes.camera import cam_point
from ..scenes.shadow import scene_contact_shadow
from ..scenes.stroke import scene_capsule_between

INK = (28, 22, 18)
SKIN = (240, 200, 168)
PANTS = (56, 64, 80)


def capsule_between(draw, cell, p0, p1, thickness, fill, outline=True):
    """Scene capsules use outward caps so diagonal limbs do not pinch."""
    scene_capsule_between(draw, cell, p0, p1, thickness, fill, outline=outline)


def _shadow_at(draw, cell, x, z, footprint_width, tight=False, h=0.0):
    sx, sy = cam_point(x, z, h)
    scene_contact_shadow(draw, cell, footprint_width=footprint_width, feet_y=sy, feet_x=sx, tight=tight)


def _shirt_side(shirt):
    return tuple(max(0, channel - 28) for channel in shirt)


def paint_turned_head(draw, cell, x, z, h, scale, hair, cap=None):
    """3/4 head turned toward the children on the right, not a front ID photo."""
    blob(draw, cell, cam_point(x - 0.12 * scale, z - 0.04, h), 0.046 * scale, SKIN)
    blob(draw, cell, cam_point(x, z, h), (0.17 * scale, 0.16 * scale), SKIN)
    blob(draw, cell, cam_point(x + 0.125 * scale, z + 0.07, h - 0.018), (0.046 * scale, 0.036 * scale), SKIN)
    blob(draw, cell, cam_point(x - 0.03 * scale, z - 0.02, h + 0.10 * scale), (0.16 * scale, 0.08 * scale), hair, outline=False)
    blob(draw, cell, cam_point(x - 0.11 * scale, z - 0.05, h + 0.02), (0.075 * scale, 0.10 * scale), hair, outline=False)
    if cap is not None:
        blob(draw, cell, cam_point(x - 0.02, z, h + 0.13 * scale), (0.175 * scale, 0.075 * scale), cap)
        blob(draw, cell, cam_point(x + 0.11 * scale, z + 0.07, h + 0.09 * scale), (0.085 * scale, 0.038 * scale), cap)
    blob(draw, cell, cam_point(x + 0.015 * scale, z + 0.045, h + 0.018), 0.020 * scale, INK, outline=False)
    blob(draw, cell, cam_point(x + 0.070 * scale, z + 0.062, h + 0.006), 0.018 * scale, INK, outline=False)
    blob(draw, cell, cam_point(x + 0.050 * scale, z + 0.072, h - 0.058), (0.032 * scale, 0.014 * scale), INK, outline=False)


def paint_scene_torso(draw, cell, p, shirt, scale=1.0):
    """Rounded 3/4 chest: darker flank plus a taller front, not a flat board."""
    side = _shirt_side(shirt)
    blob(draw, cell, p(-0.10 * scale, 0.40, 0.42 * scale), (0.13 * scale, 0.16 * scale), side)
    capsule_between(
        draw,
        cell,
        p(-0.02 * scale, 0.50, 0.54 * scale),
        p(0.02 * scale, 0.54, 0.30 * scale),
        0.34 * scale,
        shirt,
    )
    blob(draw, cell, p(0.04 * scale, 0.56, 0.42 * scale), (0.16 * scale, 0.15 * scale), shirt)


def paint_scene_watcher(draw, box, shirt, hair, cap=None):
    """Standing 3/4 watcher with a rounded chest, skin arms, and separate legs."""
    cell = Cell.from_box(box)
    # Shift the joined body right so the keeper stays off the card-2 path sample.
    dx = 0.12

    def w(x, z, h=0.0):
        return cam_point(x + dx, z, h)

    _shadow_at(draw, cell, -0.02 + dx, 0.52, 0.68)
    side = _shirt_side(shirt)

    # Far leg starts at the hip of the joined torso; the nearer leg steps forward.
    capsule_between(draw, cell, w(-0.06, 0.46, 0.40), w(-0.12, 0.38, 0.03), 0.096, PANTS)
    blob(draw, cell, w(-0.12, 0.38, 0.02), (0.054, 0.028), PANTS)
    capsule_between(draw, cell, w(0.04, 0.60, 0.40), w(0.10, 0.72, 0.02), 0.138, PANTS)
    blob(draw, cell, w(0.10, 0.72, 0.02), (0.092, 0.048), PANTS)

    # Far arm sits behind the flank and stays a skin limb.
    capsule_between(draw, cell, w(-0.16, 0.36, 0.54), w(-0.24, 0.28, 0.42), 0.068, SKIN)
    blob(draw, cell, w(-0.26, 0.26, 0.38), 0.040, SKIN)

    # One torso: darker far side, then a front chest that overlaps the join.
    blob(draw, cell, w(-0.10, 0.44, 0.58), (0.18, 0.25), side)
    capsule_between(draw, cell, w(-0.08, 0.46, 0.76), w(-0.04, 0.50, 0.40), 0.30, side)
    capsule_between(draw, cell, w(0.02, 0.52, 0.78), w(0.06, 0.56, 0.40), 0.48, shirt)
    blob(draw, cell, w(0.06, 0.56, 0.60), (0.22, 0.22), shirt)
    # Cover the inner outlines so the side fill meets the chest fill.
    blob(draw, cell, w(-0.08, 0.46, 0.58), (0.14, 0.22), side, outline=False)
    capsule_between(draw, cell, w(-0.06, 0.48, 0.74), w(-0.01, 0.52, 0.42), 0.18, side, outline=False)
    blob(draw, cell, w(0.04, 0.54, 0.60), (0.16, 0.18), shirt, outline=False)
    capsule_between(draw, cell, w(0.06, 0.58, 0.54), w(0.16, 0.70, 0.38), 0.082, SKIN)
    blob(draw, cell, w(0.18, 0.72, 0.34), 0.062, SKIN)
    capsule_between(draw, cell, w(-0.02, 0.48, 0.72), w(0.02, 0.54, 0.88), 0.10, SKIN)
    paint_turned_head(draw, cell, 0.02 + dx, 0.54, 0.94, 1.18, hair, cap=cap)
