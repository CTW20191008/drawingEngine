from ..geom.curves import smooth_closed, smooth_open
from .base import outline_style, stroke_px


def _mapped(cell, points_norm, closed, smooth=True, samples_per_seg=8):
    pts = list(points_norm)
    if not smooth:
        smoothed = pts
    elif closed and len(pts) >= 3:
        smoothed = smooth_closed(pts, samples_per_seg=samples_per_seg)
    elif len(pts) >= 2:
        smoothed = smooth_open(pts, samples_per_seg=samples_per_seg)
    else:
        smoothed = pts
    return [cell.map_point(x, y) for x, y in smoothed]


def poly(draw, cell, points_norm, fill, outline=True, closed=True, smooth=True, samples_per_seg=8, width=None, stroke_only=False):
    """Path in normalized space. Closed paths fill; open paths stroke with ``fill``.

    ``smooth=False`` keeps hard corners (useful for controlled silhouettes).
    ``width`` is an optional normalized stroke; ``None`` keeps the token width.
    ``stroke_only=True`` outlines a closed path without filling it.
    """
    mapped = _mapped(cell, points_norm, closed, smooth=smooth, samples_per_seg=samples_per_seg)
    if closed:
        color, _default_width = outline_style(cell, fill, outline)
        if stroke_only:
            if color is None:
                color = fill
            draw.polygon(mapped, outline=color, width=stroke_px(cell, width))
            return
        if color is None:
            draw.polygon(mapped, fill=fill)
        else:
            draw.polygon(mapped, fill=fill, outline=color, width=stroke_px(cell, width))
        return
    if len(mapped) < 2:
        return
    color, _default_width = outline_style(cell, fill, outline)
    if color is None:
        color = fill
    draw.line(mapped, fill=color, width=stroke_px(cell, width))
