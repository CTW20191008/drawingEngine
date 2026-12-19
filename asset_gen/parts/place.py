"""Place parts: walls, roofs, windows, and fascia signs."""

from ..primitives import blob, label, poly, rect


def wall(draw, cell, fill, left, right, top, bottom):
    """Hard-cornered building face in normalized space."""
    rect(draw, cell, left, top, right, bottom, fill)


def roof(draw, cell, fill, left=-0.5, right=0.5, eaves=-0.28, peak=-0.58):
    """Pitched triangle roof, peak on the cell's vertical axis."""
    poly(
        draw,
        cell,
        [(left, eaves), (0.0, peak), (right, eaves)],
        fill,
        smooth=False,
    )


def window_rect(draw, cell, cx, cy, fill, hw=0.045, hh=0.05):
    """Hard rectangular window centered on ``(cx, cy)``."""
    rect(draw, cell, cx - hw, cy - hh, cx + hw, cy + hh, fill)


def window_oval(draw, cell, cx, cy, fill, rx=0.08, ry=0.1):
    """Unoutlined oval window."""
    blob(draw, cell, (cx, cy), (rx, ry), fill, outline=False)


def sign(draw, cell, text, center=(0.0, -0.45), fill=(40, 36, 32), width_frac=0.7):
    """Bold fascia label, sized to fit ``width_frac`` of the cell."""
    label(draw, cell, text, center=center, fill=fill, width_frac=width_frac)
