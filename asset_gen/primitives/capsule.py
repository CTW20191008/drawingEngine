import math

from .base import outline_style
from .blob import blob


def _stadium_points(x0, y0, x1, y1, half_t, cap_steps=10, outward=False):
    """Pixel polygon for a stadium from (x0,y0) to (x1,y1).

    Default caps keep the historical inward sweep used by ordinary cards.
    ``outward=True`` sweeps each cap beyond the shaft, which scene limbs need.
    """
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1.0
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    pts = []
    sweep = -1.0 if outward else 1.0
    # Left edge start → end
    pts.append((x0 + nx * half_t, y0 + ny * half_t))
    pts.append((x1 + nx * half_t, y1 + ny * half_t))
    # Cap at end
    base = math.atan2(ny, nx)
    for i in range(1, cap_steps):
        a = base + sweep * math.pi * i / cap_steps
        pts.append((x1 + math.cos(a) * half_t, y1 + math.sin(a) * half_t))
    # Right edge end → start
    pts.append((x1 - nx * half_t, y1 - ny * half_t))
    pts.append((x0 - nx * half_t, y0 - ny * half_t))
    # Cap at start
    for i in range(1, cap_steps):
        a = base + math.pi + sweep * math.pi * i / cap_steps
        pts.append((x0 + math.cos(a) * half_t, y0 + math.sin(a) * half_t))
    return pts


def _draw_stadium(draw, points, fill, color, width):
    if color is None:
        draw.polygon(points, fill=fill)
    else:
        draw.polygon(points, fill=fill, outline=color, width=width)


def capsule(draw, cell, center, length, thickness, fill, outline=True, axis="x", angle=None):
    """Stadium bar. ``length`` / ``thickness`` are normalized full extents.

    - ``axis="x"|"y"``: axis-aligned (ignored if ``angle`` is set)
    - ``angle``: degrees; 0 = rightward, 90 = downward (Pillow Y)
    """
    half_t = cell.map_radius(thickness / 2)
    color, width = outline_style(cell, fill, outline)

    if angle is None and axis in ("x", "y"):
        cx, cy = cell.map_point(center[0], center[1])
        half_length = cell.map_radius(length / 2)
        if axis == "y":
            bbox = (cx - half_t, cy - half_length, cx + half_t, cy + half_length)
        else:
            bbox = (cx - half_length, cy - half_t, cx + half_length, cy + half_t)
        radius = min(bbox[2] - bbox[0], bbox[3] - bbox[1]) / 2
        if color is None:
            draw.rounded_rectangle(bbox, radius=radius, fill=fill)
        else:
            draw.rounded_rectangle(bbox, radius=radius, fill=fill, outline=color, width=width)
        return

    if angle is None:
        raise ValueError("axis must be 'x' or 'y', or pass angle=")
    cx, cy = cell.map_point(center[0], center[1])
    half_length = cell.map_radius(length / 2)
    rad = math.radians(angle)
    dx, dy = math.cos(rad) * half_length, math.sin(rad) * half_length
    pts = _stadium_points(cx - dx, cy - dy, cx + dx, cy + dy, half_t)
    _draw_stadium(draw, pts, fill, color, width)


def capsule_between(draw, cell, p0, p1, thickness, fill, outline=True, outward=False):
    """Stadium from normalized point ``p0`` to ``p1`` (supports diagonals)."""
    x0, y0 = cell.map_point(p0[0], p0[1])
    x1, y1 = cell.map_point(p1[0], p1[1])
    half_t = cell.map_radius(thickness / 2)
    color, width = outline_style(cell, fill, outline)
    pts = _stadium_points(x0, y0, x1, y1, half_t, outward=outward)
    _draw_stadium(draw, pts, fill, color, width)


def bent_limb(draw, cell, a, b, c, thickness, fill, outline=True, join=0.55, ends=0.55):
    """Two-segment limb ``a→b→c`` with soft join/ends (not mannequin balls).

    Segments carry the sticker outline. Join/end blobs are fill-only so they
    blend the seam instead of drawing a second ring of stroke.
    ``join`` / ``ends`` are fractions of ``thickness`` used as blob radii.
    """
    capsule_between(draw, cell, a, b, thickness, fill, outline=outline)
    capsule_between(draw, cell, b, c, thickness * 0.92, fill, outline=outline)
    if join:
        blob(draw, cell, b, thickness * join * 0.5, fill, outline=False)
    if ends:
        r = thickness * ends * 0.5
        blob(draw, cell, a, r, fill, outline=False)
        blob(draw, cell, c, r, fill, outline=False)
