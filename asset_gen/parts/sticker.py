"""Round sticker and its soft shadow, built on Cell-normalized primitives."""

from ..colors import INK
from ..draw_common import mix
from ..primitives import blob, highlight


def sticker_shadow(draw, cell, center, radius):
    """Flat oval just under the bottom of a round sticker of ``radius``.

    ``center`` is the sticker center; both are normalized. Recipes that sit a
    non-round subject on the same shadow pass that subject's footprint radius.
    """
    cx, cy = center
    blob(
        draw,
        cell,
        (cx, cy + radius * 0.835),
        (radius * 0.72, radius * 0.115),
        cell.tokens.SHADOW_FILL,
        outline=False,
    )


def sticker(draw, cell, center, radius, fill, shadow=True):
    """Inked disk with a top-left highlight, optionally over ``sticker_shadow``."""
    cx, cy = center
    if shadow:
        sticker_shadow(draw, cell, center, radius)
    blob(
        draw,
        cell,
        (cx, cy),
        radius,
        fill,
        outline=mix(fill, INK, 0.35),
        width=cell.radius_stroke(radius, 0.06),
    )
    highlight(
        draw,
        cell,
        (cx - radius * 0.45, cy - radius * 0.50),
        (radius * 0.27, radius * 0.28),
        fill,
        amount=0.55,
    )
