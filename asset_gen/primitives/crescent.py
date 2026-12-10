import math

from ..geom.curves import smooth_open
from .base import outline_style

# Highlight sits toward the outer edge, at the same pixel weight as a ridge.
_HIGHLIGHT_ALONG = 0.45
_HIGHLIGHT_WIDTH_NORM = 0.03


def _frames(spine, thickness_fn, samples_per_seg=8):
    """Smoothed spine samples with a unit normal and half-width at each t."""
    pts = list(spine)
    if len(pts) >= 2:
        pts = smooth_open(pts, samples_per_seg=samples_per_seg)
    frames = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        if n < 2:
            dx, dy = 1.0, 0.0
        elif i == 0:
            dx = pts[1][0] - x
            dy = pts[1][1] - y
        elif i == n - 1:
            dx = x - pts[i - 1][0]
            dy = y - pts[i - 1][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length
        t = 0.0 if n < 2 else i / (n - 1)
        frames.append((x, y, nx, ny, thickness_fn(t)))
    return frames


def _edges(frames):
    outer = []
    inner = []
    for x, y, nx, ny, half in frames:
        outer.append((x + nx * half, y + ny * half))
        inner.append((x - nx * half, y - ny * half))
    return outer, inner


def crescent_polygon(spine, thickness_fn, samples_per_seg=8):
    """Normalized outer edge followed by the reversed inner edge. No drawing."""
    outer, inner = _edges(_frames(spine, thickness_fn, samples_per_seg))
    return outer + inner[::-1]


def crescent(draw, cell, spine_norm, thickness_fn, fill, shade=None, highlight=None):
    """Variable-thickness body along a normalized spine.

    ``shade`` fills the inner half (spine to inner edge). ``highlight`` strokes
    a line offset toward the outer edge.
    """
    frames = _frames(spine_norm, thickness_fn)
    outer, inner = _edges(frames)
    spine = [(x, y) for x, y, _nx, _ny, _half in frames]
    highlight_pts = [
        (x + nx * half * _HIGHLIGHT_ALONG, y + ny * half * _HIGHLIGHT_ALONG)
        for x, y, nx, ny, half in frames
    ]
    ring = outer + inner[::-1]
    mapped = [cell.map_point(x, y) for x, y in ring]
    color, width = outline_style(cell, fill, True)
    draw.polygon(mapped, fill=fill)
    if shade is not None and len(frames) >= 2:
        band = inner + spine[::-1]
        draw.polygon([cell.map_point(x, y) for x, y in band], fill=shade)
    if highlight is not None and len(highlight_pts) >= 2:
        stroke = max(1, int(round(cell.map_radius(_HIGHLIGHT_WIDTH_NORM))))
        draw.line(
            [cell.map_point(x, y) for x, y in highlight_pts],
            fill=highlight,
            width=stroke,
        )
    if color is not None:
        draw.polygon(mapped, outline=color, width=width)
