import math

from .base import outline_style

# Leaf size is in normalized cell units, independent of stem length.
_LEAF_REACH = 0.34
_LEAF_BACK = 0.16


def _basis(anchor, stem_to):
    dx = stem_to[0] - anchor[0]
    dy = stem_to[1] - anchor[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return (0.0, -1.0), (1.0, 0.0)
    ux, uy = dx / length, dy / length
    return (ux, uy), (-uy, ux)


def stem_leaf(draw, cell, anchor, stem_to, leaf_style="triangle", fill_stem=(110, 68, 40), fill_leaf=(46, 140, 78)):
    """Stem from ``anchor`` to ``stem_to``, with a triangle or ellipse leaf at the tip.

    The leaf extends along the left normal of the stem (Pillow +Y is down).
    """
    if leaf_style not in ("triangle", "ellipse"):
        raise ValueError("leaf_style must be 'triangle' or 'ellipse'")
    (ux, uy), (px, py) = _basis(anchor, stem_to)
    draw.line(
        [cell.map_point(*anchor), cell.map_point(*stem_to)],
        fill=fill_stem,
        width=max(2, cell.stroke_width() * 2),
    )
    color, width = outline_style(cell, fill_leaf, True)
    if leaf_style == "triangle":
        raw = [
            (stem_to[0] - ux * _LEAF_BACK, stem_to[1] - uy * _LEAF_BACK),
            (stem_to[0] + px * _LEAF_REACH, stem_to[1] + py * _LEAF_REACH),
            (
                stem_to[0] + ux * _LEAF_BACK * 0.35 + px * _LEAF_REACH * 0.25,
                stem_to[1] + uy * _LEAF_BACK * 0.35 + py * _LEAF_REACH * 0.25,
            ),
        ]
        mapped = [cell.map_point(x, y) for x, y in raw]
        if color is None:
            draw.polygon(mapped, fill=fill_leaf)
        else:
            draw.polygon(mapped, fill=fill_leaf, outline=color, width=width)
        return
    cx, cy = cell.map_point(
        stem_to[0] + px * _LEAF_REACH * 0.55,
        stem_to[1] + py * _LEAF_REACH * 0.55,
    )
    rx = cell.map_radius(_LEAF_REACH * 0.7)
    ry = cell.map_radius(_LEAF_REACH * 0.42)
    bbox = (cx - rx, cy - ry, cx + rx, cy + ry)
    if color is None:
        draw.ellipse(bbox, fill=fill_leaf)
    else:
        draw.ellipse(bbox, fill=fill_leaf, outline=color, width=width)
