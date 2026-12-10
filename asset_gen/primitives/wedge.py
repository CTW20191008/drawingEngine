from .base import outline_style


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def wedge(draw, cell, tip, left, right, layers):
    """Concentric triangles. ``layers`` run outer to inner as ``{inset, fill}``.

    ``inset`` is 0 on the given corners and 1 at their centroid.
    """
    corners = (tip, left, right)
    centroid = (
        (tip[0] + left[0] + right[0]) / 3,
        (tip[1] + left[1] + right[1]) / 3,
    )
    for layer in layers:
        inset = layer["inset"]
        fill = layer["fill"]
        shrunk = [_lerp(point, centroid, inset) for point in corners]
        mapped = [cell.map_point(x, y) for x, y in shrunk]
        color, width = outline_style(cell, fill, True)
        if color is None:
            draw.polygon(mapped, fill=fill)
        else:
            draw.polygon(mapped, fill=fill, outline=color, width=width)
