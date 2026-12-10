from .base import outline_style


def _radii(cell, radii):
    if isinstance(radii, (int, float)) and not isinstance(radii, bool):
        radius = cell.map_radius(radii)
        return radius, radius
    rx, ry = radii
    return cell.map_radius(rx), cell.map_radius(ry)


def blob(draw, cell, center, radii, fill, outline=True):
    """Ellipse body. ``center`` and ``radii`` are normalized; ``radii`` may be a scalar."""
    cx, cy = cell.map_point(center[0], center[1])
    rx, ry = _radii(cell, radii)
    bbox = (cx - rx, cy - ry, cx + rx, cy + ry)
    color, width = outline_style(cell, fill, outline)
    if color is None:
        draw.ellipse(bbox, fill=fill)
    else:
        draw.ellipse(bbox, fill=fill, outline=color, width=width)
