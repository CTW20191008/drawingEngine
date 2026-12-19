"""Vehicle parts built on Cell-normalized primitives."""

from ..primitives import ring

TIRE = (36, 34, 32)
HUB = (210, 202, 186)


def wheel(draw, cell, center, radius=0.12, outline=True, width=None):
    """Tire plus hub. ``center`` and ``radius`` are normalized.

    ``outline`` and ``width`` pass through to ``ring`` so leftover icons can
    keep their ink stroke when the token width would change the card.
    """
    ring(draw, cell, center, radius, radius * 0.4, TIRE, HUB, outline=outline, width=width)
