"""Shared cloud sticker for park scenes."""

from PIL import ImageFilter

from ..geom.cell import Cell
from .scene_sticker import (
    _cam_ellipse,
    _destination_image,
    _paste_mask,
    _union_mask,
)

INK = (28, 22, 18)
WHITE = (255, 255, 255)


def paint_scene_cloud(draw, box):
    """Two or three overlapping white blobs with one sticker outline."""
    cell = Cell.from_box(box)
    image = _destination_image(draw)
    stroke = max(2, int(min(cell.w, cell.h) * 0.018))
    blobs = (
        _cam_ellipse(cell, -0.22, 0.48, 0.10, 0.28, 0.16),
        _cam_ellipse(cell, 0.24, 0.52, 0.08, 0.30, 0.15),
        _cam_ellipse(cell, 0.02, 0.46, 0.20, 0.26, 0.16),
    )
    mask = _union_mask(image.size, blobs)
    outline = mask.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    _paste_mask(image, INK, outline)
    _paste_mask(image, WHITE, mask)
