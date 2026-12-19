from .base import outline_style, stroke_px


def round_rect(draw, cell, center, size, radius, fill, outline=True, width=None):
    """Rounded box in normalized space. ``center`` and ``size`` are normalized.

    Corners are mapped through ``Cell.map_point`` so callers can reproduce the
    pixel box exactly; mapping ``center +/- half`` would drift by a float ulp.
    ``width`` is an optional normalized stroke; ``None`` keeps the token width.
    """
    half_w = size[0] / 2
    half_h = size[1] / 2
    x0, y0 = cell.map_point(center[0] - half_w, center[1] - half_h)
    x1, y1 = cell.map_point(center[0] + half_w, center[1] + half_h)
    box = [x0, y0, x1, y1]
    color, _default_width = outline_style(cell, fill, outline)
    px_radius = cell.map_radius(radius)
    if color is None:
        draw.rounded_rectangle(box, radius=px_radius, fill=fill)
    else:
        draw.rounded_rectangle(
            box, radius=px_radius, fill=fill, outline=color, width=stroke_px(cell, width)
        )
