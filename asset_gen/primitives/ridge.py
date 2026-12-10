from ..geom.curves import smooth_open


def ridge(draw, cell, points_norm, fill, width_norm=0.03):
    """Thin highlight or facet stroke. ``width_norm`` is a normalized thickness."""
    pts = list(points_norm)
    smoothed = smooth_open(pts) if len(pts) >= 2 else pts
    if len(smoothed) < 2:
        return
    mapped = [cell.map_point(x, y) for x, y in smoothed]
    width = max(1, int(round(cell.map_radius(width_norm))))
    draw.line(mapped, fill=fill, width=width)
