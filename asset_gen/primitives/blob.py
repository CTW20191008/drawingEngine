from .base import outline_style, stroke_px


def _radii(cell, radii):
    if isinstance(radii, (int, float)) and not isinstance(radii, bool):
        radius = cell.map_radius(radii)
        return radius, radius
    rx, ry = radii
    return cell.map_radius(rx), cell.map_radius(ry)


def blob(draw, cell, center, radii, fill, outline=True, width=None):
    """Ellipse body. ``center`` and ``radii`` are normalized; ``radii`` may be a scalar.

    ``width`` is an optional normalized stroke; ``None`` keeps the token width.
    """
    cx, cy = cell.map_point(center[0], center[1])
    rx, ry = _radii(cell, radii)
    bbox = (cx - rx, cy - ry, cx + rx, cy + ry)
    color, _default_width = outline_style(cell, fill, outline)
    if color is None:
        draw.ellipse(bbox, fill=fill)
    else:
        draw.ellipse(bbox, fill=fill, outline=color, width=stroke_px(cell, width))
