# Darker than grass and path so the oval reads as contact, not a floating sticker.
CONTACT_SHADOW = (78, 108, 62)


def scene_contact_shadow(draw, cell, footprint_width, feet_y, feet_x=0.0, tight=False):
    """Oval centered on the recipe feet so objects sit on grass or path."""
    cx, cy = cell.map_point(feet_x, feet_y)
    width_frac = 0.46 if tight else cell.tokens.SHADOW_WIDTH_FRAC
    height_frac = 0.040 if tight else cell.tokens.SHADOW_HEIGHT_FRAC
    rw = cell.map_radius(footprint_width) * width_frac
    rh = cell.h * height_frac
    draw.ellipse((cx - rw, cy - rh / 2, cx + rw, cy + rh / 2), fill=CONTACT_SHADOW)
