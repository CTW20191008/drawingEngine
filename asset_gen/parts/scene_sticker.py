"""Shared sticker-layer helpers for scene tree and cloud painters."""

from PIL import Image, ImageDraw

from ..scenes.camera import cam_point


def _destination_image(draw):
    image = getattr(draw, "_image", None)
    if image is None:
        raise RuntimeError("scene sticker needs the destination image")
    return image


def _sticker_layer(image, color):
    if image.mode == "RGBA":
        rgb = color[:3]
        return Image.new("RGBA", image.size, rgb + (255,))
    return Image.new("RGB", image.size, color[:3])


def _paste_mask(image, color, mask):
    image.paste(_sticker_layer(image, color), mask=mask)


def _union_mask(size, ellipses):
    mask = Image.new("L", size, 0)
    mask_draw = ImageDraw.Draw(mask)
    for box in ellipses:
        mask_draw.ellipse(box, fill=255)
    return mask


def _cam_ellipse(cell, x, z, h, rx, ry):
    cx, cy = cell.map_point(*cam_point(x, z, h))
    return [cx - cell.map_radius(rx), cy - cell.map_radius(ry), cx + cell.map_radius(rx), cy + cell.map_radius(ry)]
