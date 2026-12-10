import random


def dots(draw, cell, centers_norm, radius_norm, fill, seed=None):
    """Filled speckles. ``seed=None`` keeps each center; a seed jitters reproducibly."""
    rng = random.Random(seed) if seed is not None else None
    for nx, ny in centers_norm:
        jx, jy = nx, ny
        scale = 1.0
        if rng is not None:
            jx += (rng.random() - 0.5) * 0.08
            jy += (rng.random() - 0.5) * 0.08
            scale = 0.75 + rng.random() * 0.4
        cx, cy = cell.map_point(jx, jy)
        radius = cell.map_radius(radius_norm) * scale
        draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=fill)
