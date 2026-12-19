"""Shared stroke and fill helpers for Cell-mapped primitives."""

from ..draw_common import mix

# Darken a fill toward ink for the sticker edge. Matches nearby fruit drawers.
EDGE_MIX = 0.32


def outline_style(cell, fill, outline):
    """Return ``(color_or_None, width)``.

    ``outline=True`` mixes ``fill`` toward the cell ink. A color tuple is
    used as-is. ``False`` / ``None`` means no stroke.
    """
    if not outline:
        return None, 0
    color = mix(fill, cell.tokens.INK, EDGE_MIX) if outline is True else outline
    return color, cell.stroke_width()


def stroke_px(cell, width=None):
    """Pixel stroke. ``width=None`` uses the token; a number is normalized."""
    if width is None:
        return cell.stroke_width()
    return max(1, int(round(cell.map_radius(width))))
