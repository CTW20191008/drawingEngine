from .base import outline_style, stroke_px


def ring(draw, cell, center, outer, inner, fill, inner_fill, outline=True, width=None):
    """Wheel or hoop. ``outer`` and ``inner`` are normalized radii.

    The outer disk is ``fill``; the hub is ``inner_fill``. ``inner`` must be
    in ``[0, outer)``. ``inner == 0`` skips the hub.
    ``width`` is an optional normalized stroke; ``None`` keeps the token width.
    """
    if inner < 0 or inner >= outer:
        raise ValueError("inner radius must satisfy 0 <= inner < outer")
    cx, cy = cell.map_point(center[0], center[1])
    radius = cell.map_radius(outer)
    bbox = (cx - radius, cy - radius, cx + radius, cy + radius)
    color, _default_width = outline_style(cell, fill, outline)
    if color is None:
        draw.ellipse(bbox, fill=fill)
    else:
        draw.ellipse(bbox, fill=fill, outline=color, width=stroke_px(cell, width))
    if inner <= 0:
        return
    hub = cell.map_radius(inner)
    draw.ellipse((cx - hub, cy - hub, cx + hub, cy + hub), fill=inner_fill)
