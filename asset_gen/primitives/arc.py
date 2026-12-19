from .base import stroke_px


def arc(draw, cell, left, top, right, bottom, start, end, fill, width=None):
    """Circular arc in normalized space. Angles match Pillow (degrees, 0 = east).

    ``width`` is an optional normalized stroke; ``None`` keeps the token width.
    """
    x0, y0 = cell.map_point(left, top)
    x1, y1 = cell.map_point(right, bottom)
    draw.arc([x0, y0, x1, y1], start, end, fill=fill, width=stroke_px(cell, width))
