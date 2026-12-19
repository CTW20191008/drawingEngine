from PIL import Image, ImageDraw, ImageFont

_FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def label(draw, cell, text, center=(0.0, 0.0), fill=(40, 36, 32), width_frac=0.7, rotate=0):
    """Centered text in normalized space, shrinking to fit ``width_frac`` of the cell.

    ``rotate`` (degrees, counter-clockwise) needs ``draw._image``; without it the
    label is skipped rather than drawn unrotated.
    """
    target_w = cell.w * width_frac
    size = max(12, int(min(cell.w, cell.h) * 0.07))
    font = ImageFont.truetype(_FONT, size=size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    if tw > target_w and tw > 0:
        size = max(10, int(size * target_w / tw))
        font = ImageFont.truetype(_FONT, size=size)
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    cx, cy = cell.map_point(center[0], center[1])
    if not rotate:
        draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, fill=fill, font=font)
        return
    image = getattr(draw, "_image", None)
    if image is None:
        return
    pad = 6
    tile = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((pad - bbox[0], pad - bbox[1]), text, fill=fill + (255,), font=font)
    rotated = tile.rotate(rotate, expand=True, resample=Image.Resampling.BICUBIC)
    image.paste(rotated, (int(cx - rotated.width / 2), int(cy - rotated.height / 2)), rotated)
