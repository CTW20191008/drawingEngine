from .base import outline_style, stroke_px


def chord(draw, cell, left, top, right, bottom, start, end, fill, outline=True, width=None):
    """Elliptical chord in normalized space. Angles match Pillow (degrees, 0 = east).

    ``width`` is an optional normalized stroke; ``None`` keeps the token width.
    """
    x0, y0 = cell.map_point(left, top)
    x1, y1 = cell.map_point(right, bottom)
    bbox = [x0, y0, x1, y1]
    color, _default_width = outline_style(cell, fill, outline)
    if color is None:
        draw.chord(bbox, start, end, fill=fill)
    else:
        draw.chord(bbox, start, end, fill=fill, outline=color, width=stroke_px(cell, width))
