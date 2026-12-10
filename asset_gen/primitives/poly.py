from ..geom.curves import smooth_closed, smooth_open
from .base import outline_style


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


def poly(draw, cell, points_norm, fill, outline=True, closed=True, smooth=True, samples_per_seg=8):
    """Path in normalized space. Closed paths fill; open paths stroke with ``fill``.

    ``smooth=False`` keeps hard corners (useful for controlled silhouettes).
    """
    mapped = _mapped(cell, points_norm, closed, smooth=smooth, samples_per_seg=samples_per_seg)
    if closed:
        color, width = outline_style(cell, fill, outline)
        if color is None:
            draw.polygon(mapped, fill=fill)
        else:
            draw.polygon(mapped, fill=fill, outline=color, width=width)
        return
    if len(mapped) < 2:
        return
    color, width = outline_style(cell, fill, outline)
    if color is None:
        color = fill
        width = cell.stroke_width()
    draw.line(mapped, fill=color, width=width)
