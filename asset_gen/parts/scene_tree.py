"""Shared park tree sticker: 3/4 trunk and leafy crown."""

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from ..geom.cell import Cell
from ..scenes.camera import cam_point
from ..scenes.shadow import scene_contact_shadow
from .scene_sticker import (
    _cam_ellipse,
    _destination_image,
    _paste_mask,
    _sticker_layer,
    _union_mask,
)

INK = (28, 22, 18)
WOOD = (168, 112, 64)
WOOD_DARK = (132, 84, 46)
TREE_LEAF = (56, 140, 72)
TREE_LEAF_DARK = (40, 112, 58)


def paint_scene_tree(draw, box):
    """Park tree from the shared elevated 3/4 camera: trunk, side, leafy crown."""
    cell = Cell.from_box(box)
    image = _destination_image(draw)
    stroke = max(2, int(min(cell.w, cell.h) * 0.018))

    feet = cam_point(0.00, 0.58, 0.00)
    scene_contact_shadow(draw, cell, footprint_width=0.78, feet_y=feet[1], feet_x=feet[0])

    def p(x, z, h):
        return cell.map_point(*cam_point(x, z, h))

    def paint_trunk():
        trunk_front = [
            p(-0.12, 0.50, 0.46),
            p(0.08, 0.50, 0.46),
            p(0.12, 0.62, 0.00),
            p(-0.15, 0.62, 0.00),
        ]
        # Visible 3/4 side: extrude the front-right edge toward the camera-right.
        side_dx = max(4.0, cell.w * 0.035)
        side_dy = -max(2.0, cell.h * 0.012)
        trunk_side = [
            trunk_front[1],
            (trunk_front[1][0] + side_dx, trunk_front[1][1] + side_dy),
            (trunk_front[2][0] + side_dx, trunk_front[2][1] + side_dy),
            trunk_front[2],
        ]
        draw.polygon(trunk_side, fill=WOOD_DARK, outline=INK)
        draw.polygon(trunk_front, fill=WOOD, outline=INK)
        return trunk_front + trunk_side

    paint_trunk()

    # Overlapping leaf masses, wider than the trunk, with a lit top over a darker wall.
    masses = (
        _cam_ellipse(cell, -0.34, 0.44, 0.54, 0.26, 0.17),
        _cam_ellipse(cell, 0.36, 0.50, 0.56, 0.28, 0.18),
        _cam_ellipse(cell, -0.06, 0.38, 0.74, 0.30, 0.18),
        _cam_ellipse(cell, 0.10, 0.46, 0.70, 0.28, 0.16),
        _cam_ellipse(cell, -0.18, 0.62, 0.46, 0.28, 0.15),
        _cam_ellipse(cell, 0.20, 0.64, 0.48, 0.26, 0.15),
        _cam_ellipse(cell, 0.02, 0.54, 0.58, 0.32, 0.16),
    )
    mask = _union_mask(image.size, masses)
    outline = mask.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    _paste_mask(image, INK, outline)

    fill = _sticker_layer(image, TREE_LEAF_DARK)
    fill_draw = ImageDraw.Draw(fill)
    fill_draw.ellipse(_cam_ellipse(cell, -0.08, 0.42, 0.76, 0.28, 0.16), fill=TREE_LEAF)
    fill_draw.ellipse(_cam_ellipse(cell, 0.12, 0.44, 0.72, 0.24, 0.14), fill=TREE_LEAF)
    fill_draw.ellipse(_cam_ellipse(cell, 0.22, 0.64, 0.48, 0.22, 0.12), fill=TREE_LEAF_DARK)
    fill_draw.ellipse(_cam_ellipse(cell, -0.16, 0.64, 0.46, 0.20, 0.11), fill=TREE_LEAF_DARK)
    image.paste(fill, mask=mask)

    # Crown overlaps the trunk; redraw wood after the leaf lip so the side stays visible.
    trunk_pts = paint_trunk()
    lip = Image.new("L", image.size, 0)
    trunk_top = min(pt[1] for pt in trunk_pts)
    ImageDraw.Draw(lip).rectangle([0, 0, image.size[0], trunk_top + cell.map_radius(0.12)], fill=255)
    image.paste(fill, mask=ImageChops.multiply(mask, lip))
    _paste_mask(image, INK, ImageChops.subtract(outline, mask))
    paint_trunk()
