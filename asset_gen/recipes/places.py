"""Travel places: stay, eat/shop, city sights, and city buildings."""

import math

from PIL import ImageFont

from ..colors import FILLS
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, capsule_between, ground_shadow, poly
from ..style import tokens as T

WHITE = (255, 255, 255)
INK = (40, 36, 32)
_SIGN_FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


class _FillTokens:
    """Tighter inset so place storefronts use more of the panel."""

    INK = T.INK
    SHADOW_FILL = T.SHADOW_FILL
    STROKE_RATIO = T.STROKE_RATIO
    SAFE_INSET = 0.04
    OPTICAL_Y_BIAS = 0.01
    SHADOW_WIDTH_FRAC = T.SHADOW_WIDTH_FRAC
    SHADOW_HEIGHT_FRAC = T.SHADOW_HEIGHT_FRAC


def _sign_text(draw, cell, text, center=(0.0, -0.45), fill=INK, width_frac=0.7):
    """Draw bold centered label on a fascia; size fits roughly ``width_frac`` of the cell."""
    target_w = cell.w * width_frac
    size = max(12, int(min(cell.w, cell.h) * 0.07))
    font = ImageFont.truetype(_SIGN_FONT, size=size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    if tw > target_w and tw > 0:
        size = max(10, int(size * target_w / tw))
        font = ImageFont.truetype(_SIGN_FONT, size=size)
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    cx, cy = cell.map_point(center[0], center[1])
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, fill=fill, font=font)


def _building(draw, cell, fill, left=-0.42, right=0.42, top=-0.28, bottom=0.55):
    poly(
        draw,
        cell,
        [(left, top), (right, top), (right, bottom), (left, bottom)],
        fill,
        smooth=False,
    )


def _roof(draw, cell, fill, left=-0.5, right=0.5, eaves=-0.28, peak=-0.58):
    poly(
        draw,
        cell,
        [(left, eaves), (0.0, peak), (right, eaves)],
        fill,
        smooth=False,
    )


def _window(draw, cell, cx, cy, fill, rx=0.08, ry=0.1):
    blob(draw, cell, (cx, cy), (rx, ry), fill, outline=False)


def recipe_hotel(draw, box):
    """Hotel after reference: tall center tower, side wings, red HOTEL banner, trees, door canopy."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = (210, 168, 120)
    wall_d = mix(wall, INK, 0.12)
    glass = (140, 196, 220)
    door = (72, 140, 180)
    canopy = (168, 172, 176)
    banner = (220, 56, 64)
    canopy_green = (72, 148, 88)
    cloud = (168, 206, 232)
    ground = (232, 214, 180)
    ground_shadow(draw, cell, footprint_width=0.92, y=0.94)

    # Soft clouds left / right of tower
    blob(draw, cell, (-0.55, -0.62), (0.22, 0.08), cloud, outline=False)
    blob(draw, cell, (0.55, -0.58), (0.2, 0.07), cloud, outline=False)

    # Ground strip
    poly(draw, cell, [(-0.95, 0.72), (0.95, 0.72), (0.95, 0.88), (-0.95, 0.88)], ground, smooth=False, outline=False)
    poly(draw, cell, [(-0.95, 0.72), (0.95, 0.72)], mix(ground, INK, 0.25), closed=False, smooth=False)

    def _rect_window(cx, cy, hw=0.045, hh=0.05):
        poly(
            draw,
            cell,
            [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)],
            glass,
            smooth=False,
        )

    # Side wings (shorter) — small rectangular windows, 2×3
    for left, right in ((-0.72, -0.22), (0.22, 0.72)):
        poly(draw, cell, [(left, -0.05), (right, -0.05), (right, 0.72), (left, 0.72)], wall, smooth=False)
        mid = (left + right) / 2
        for y in (0.05, 0.28, 0.51):
            for x in (mid - 0.1, mid + 0.1):
                _rect_window(x, y)

    # Tall center tower
    poly(draw, cell, [(-0.28, -0.55), (0.28, -0.55), (0.28, 0.72), (-0.28, 0.72)], wall_d, smooth=False)
    # Center grid: 3 cols × 5 rows of small rect windows
    for y in (-0.42, -0.28, -0.14, 0.0, 0.14):
        for x in (-0.15, 0.0, 0.15):
            _rect_window(x, y)

    # Red HOTEL ribbon banner on tower top
    poly(
        draw,
        cell,
        [
            (-0.42, -0.72),
            (-0.34, -0.58),
            (-0.42, -0.44),
            (0.42, -0.44),
            (0.34, -0.58),
            (0.42, -0.72),
        ],
        banner,
        smooth=False,
    )
    _sign_text(draw, cell, "HOTEL", center=(0.0, -0.58), fill=WHITE, width_frac=0.5)

    # Entrance canopy + blue double doors
    poly(draw, cell, [(-0.22, 0.38), (0.22, 0.38), (0.2, 0.48), (-0.2, 0.48)], canopy, smooth=False)
    poly(draw, cell, [(-0.14, 0.48), (0.14, 0.48), (0.14, 0.72), (-0.14, 0.72)], door, smooth=False)
    poly(draw, cell, [(0.0, 0.48), (0.0, 0.72)], mix(door, WHITE, 0.35), closed=False, smooth=False)
    blob(draw, cell, (0.08, 0.58), 0.025, mix(door, WHITE, 0.5), outline=False)

    # Side trees (teardrop canopies)
    for tx in (-0.82, 0.82):
        poly(draw, cell, [(tx - 0.04, 0.55), (tx + 0.04, 0.55), (tx + 0.04, 0.78), (tx - 0.04, 0.78)], (120, 84, 52), smooth=False)
        blob(draw, cell, (tx, 0.38), (0.14, 0.22), canopy_green)
        blob(draw, cell, (tx - 0.04, 0.3), (0.06, 0.08), mix(canopy_green, WHITE, 0.25), outline=False)


def recipe_airport(draw, box):
    """Airport: tower + glass terminal, clean columns, runway, simple climbing jet."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    grey = (168, 176, 186)
    grey_d = (120, 128, 140)
    grey_l = (210, 216, 224)
    glass = (96, 156, 196)
    glass_l = (140, 188, 220)
    white = WHITE
    red = (220, 56, 64)
    asphalt = (96, 104, 112)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.96)

    # Grass / apron behind runway
    poly(draw, cell, [(-0.95, 0.42), (0.95, 0.42), (0.95, 0.62), (-0.95, 0.62)], (160, 196, 140), smooth=False, outline=False)

    # --- Runway (foreground) ---
    poly(draw, cell, [(-0.95, 0.58), (0.95, 0.58), (0.95, 0.88), (-0.95, 0.88)], asphalt, smooth=False)
    # Edge lines
    poly(draw, cell, [(-0.9, 0.62), (0.9, 0.62)], white, closed=False, smooth=False)
    poly(draw, cell, [(-0.9, 0.84), (0.9, 0.84)], white, closed=False, smooth=False)
    # Center dashed line
    for x in (-0.7, -0.4, -0.1, 0.2, 0.5, 0.75):
        poly(draw, cell, [(x, 0.73), (x + 0.14, 0.73)], white, closed=False, smooth=False)
    # Threshold marks near left
    for i in range(4):
        x = -0.88 + i * 0.06
        poly(draw, cell, [(x, 0.64), (x + 0.025, 0.64), (x + 0.025, 0.82), (x, 0.82)], white, smooth=False, outline=False)

    # --- Control tower (left), sits above runway ---
    tx = -0.58
    poly(draw, cell, [(tx - 0.09, -0.2), (tx + 0.09, -0.2), (tx + 0.1, 0.55), (tx - 0.1, 0.55)], grey, smooth=False)
    for y in (0.05, 0.28):
        poly(draw, cell, [(tx - 0.035, y), (tx + 0.035, y), (tx + 0.035, y + 0.1), (tx - 0.035, y + 0.1)], glass, smooth=False)
    poly(
        draw,
        cell,
        [
            (tx - 0.2, -0.25),
            (tx - 0.16, -0.45),
            (tx + 0.16, -0.45),
            (tx + 0.2, -0.25),
            (tx + 0.16, -0.15),
            (tx - 0.16, -0.15),
        ],
        grey_d,
        smooth=False,
    )
    for x0, x1 in ((-0.14, -0.04), (-0.03, 0.03), (0.04, 0.14)):
        poly(
            draw,
            cell,
            [(tx + x0, -0.4), (tx + x1, -0.4), (tx + x1, -0.2), (tx + x0, -0.2)],
            glass_l,
            smooth=False,
        )
    poly(draw, cell, [(tx - 0.18, -0.45), (tx + 0.18, -0.45), (tx + 0.12, -0.55), (tx - 0.12, -0.55)], grey_l, smooth=False)

    # Mid terminal block
    poly(draw, cell, [(-0.42, 0.15), (0.05, 0.15), (0.05, 0.55), (-0.42, 0.55)], grey, smooth=False)
    poly(draw, cell, [(-0.38, 0.25), (0.0, 0.25), (0.0, 0.35), (-0.38, 0.35)], glass, smooth=False)

    # --- Glass terminal with flat canopy + thin vertical columns ---
    poly(draw, cell, [(0.0, 0.12), (0.78, 0.12), (0.78, 0.55), (0.0, 0.55)], grey_d, smooth=False)
    for yi, y in enumerate((0.18, 0.32)):
        for xi, x in enumerate((0.08, 0.24, 0.4, 0.56)):
            fill_g = glass_l if (xi + yi) % 2 == 0 else glass
            poly(draw, cell, [(x, y), (x + 0.12, y), (x + 0.12, y + 0.11), (x, y + 0.11)], fill_g, smooth=False)
    # Flat canopy slab
    poly(draw, cell, [(-0.05, 0.02), (0.82, 0.02), (0.82, 0.14), (-0.05, 0.14)], grey, smooth=False)
    poly(draw, cell, [(-0.02, -0.02), (0.8, -0.02), (0.82, 0.06), (-0.05, 0.06)], grey_l, smooth=False)
    # Thin straight columns (not V)
    for cx in (0.22, 0.48):
        capsule_between(draw, cell, (cx, 0.14), (cx, 0.55), 0.035, white)

    # --- Simple climbing jet (iconic side silhouette) ---
    # Body as a smooth capsule on a gentle climb
    capsule_between(draw, cell, (0.18, -0.42), (0.72, -0.62), 0.1, white)
    # Pointed nose
    poly(draw, cell, [(0.68, -0.66), (0.82, -0.62), (0.68, -0.56)], white, smooth=False)
    # Cockpit
    blob(draw, cell, (0.66, -0.62), (0.05, 0.03), glass, outline=False)
    # Wing: simple swept triangle under body
    poly(
        draw,
        cell,
        [(0.4, -0.52), (0.52, -0.58), (0.62, -0.38), (0.48, -0.36)],
        grey_d,
        smooth=False,
    )
    # Engine
    capsule_between(draw, cell, (0.46, -0.46), (0.56, -0.5), 0.045, grey)
    # Red tail fin — clean triangle
    poly(draw, cell, [(0.16, -0.48), (0.28, -0.52), (0.24, -0.72)], red, smooth=False)
    # Horizontal stabilizer
    poly(draw, cell, [(0.16, -0.44), (0.3, -0.5), (0.28, -0.44), (0.16, -0.4)], grey, smooth=False)
    # Red stripe near rear
    capsule_between(draw, cell, (0.22, -0.44), (0.34, -0.48), 0.03, red)


def recipe_station(draw, box):
    """Railway station after reference: canopy hall, skyline windows, platform, orange high-speed train."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    sky = (186, 214, 236)
    wall = (232, 236, 240)
    pillar = (140, 148, 160)
    canopy = (176, 184, 196)
    glass = (120, 168, 204)
    platform = (168, 176, 184)
    track = (88, 96, 104)
    train_w = WHITE
    train_o = (232, 120, 64)
    train_b = (48, 72, 104)
    door = (56, 88, 128)
    sign = (72, 112, 168)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)

    # Hall back wall + skyline through big windows
    poly(draw, cell, [(-0.95, -0.85), (0.95, -0.85), (0.95, 0.2), (-0.95, 0.2)], wall, smooth=False, outline=False)
    poly(draw, cell, [(-0.85, -0.72), (0.85, -0.72), (0.85, -0.15), (-0.85, -0.15)], sky, smooth=False, outline=False)
    # City silhouette
    skyline = (120, 148, 180)
    for cx, hw, top in ((-0.55, 0.1, -0.45), (-0.35, 0.08, -0.55), (-0.15, 0.1, -0.4), (0.1, 0.12, -0.6), (0.35, 0.09, -0.48), (0.55, 0.11, -0.52)):
        poly(draw, cell, [(cx - hw, top), (cx + hw, top), (cx + hw, -0.15), (cx - hw, -0.15)], skyline, smooth=False, outline=False)
    # Window mullions
    for x in (-0.45, 0.0, 0.45):
        poly(draw, cell, [(x, -0.72), (x, -0.15)], mix(wall, INK, 0.15), closed=False, smooth=False)

    # STATION sign board (center)
    poly(draw, cell, [(-0.36, -0.08), (0.36, -0.08), (0.36, 0.12), (-0.36, 0.12)], sign, smooth=False)
    _sign_text(draw, cell, "STATION", center=(0.0, 0.02), fill=WHITE, width_frac=0.48)

    # Canopy roof panels (angled flat sections, not a blob dome)
    poly(draw, cell, [(-0.95, -0.85), (-0.35, -0.95), (-0.35, -0.78), (-0.95, -0.72)], canopy, smooth=False)
    poly(draw, cell, [(-0.35, -0.95), (0.35, -0.95), (0.35, -0.78), (-0.35, -0.78)], mix(canopy, WHITE, 0.15), smooth=False)
    poly(draw, cell, [(0.35, -0.95), (0.95, -0.85), (0.95, -0.72), (0.35, -0.78)], canopy, smooth=False)

    # Pillars with light Y tops
    for cx in (-0.55, -0.15, 0.25, 0.65):
        capsule_between(draw, cell, (cx, -0.75), (cx, 0.45), 0.04, pillar)
        poly(draw, cell, [(cx, -0.78), (cx - 0.08, -0.88), (cx - 0.04, -0.88)], pillar, smooth=False)
        poly(draw, cell, [(cx, -0.78), (cx + 0.08, -0.88), (cx + 0.04, -0.88)], pillar, smooth=False)

    # Platform
    poly(draw, cell, [(-0.95, 0.35), (0.95, 0.35), (0.95, 0.55), (-0.95, 0.55)], platform, smooth=False)
    poly(draw, cell, [(-0.95, 0.55), (0.95, 0.55), (0.95, 0.62), (-0.95, 0.62)], mix(platform, INK, 0.15), smooth=False)
    # Yellow safety line
    poly(draw, cell, [(-0.9, 0.5), (0.9, 0.5)], (240, 200, 64), closed=False, smooth=False)

    # Track bed
    poly(draw, cell, [(-0.95, 0.62), (0.95, 0.62), (0.95, 0.88), (-0.95, 0.88)], track, smooth=False, outline=False)
    for y in (0.7, 0.8):
        poly(draw, cell, [(-0.9, y), (0.9, y)], mix(track, WHITE, 0.25), closed=False, smooth=False)

    # Side-view bullet train on the track (nose pointing right) — classic CRH/Shinkansen silhouette
    # Cabin body
    poly(draw, cell, [(-0.55, 0.22), (0.25, 0.22), (0.25, 0.5), (-0.55, 0.5)], train_o, smooth=False)
    # Long sloping nose (the key “bullet” read)
    poly(
        draw,
        cell,
        [
            (0.22, 0.22),
            (0.45, 0.22),
            (0.7, 0.28),
            (0.88, 0.4),   # tip
            (0.7, 0.5),
            (0.22, 0.5),
        ],
        train_o,
        smooth=False,
    )
    # White belly stripe full length
    poly(draw, cell, [(-0.52, 0.42), (0.7, 0.42), (0.85, 0.4), (0.7, 0.5), (-0.52, 0.5)], train_w, smooth=False, outline=False)
    # Coach windows on body
    for x in (-0.45, -0.3, -0.15, 0.0, 0.12):
        poly(draw, cell, [(x, 0.28), (x + 0.08, 0.28), (x + 0.08, 0.38), (x, 0.38)], train_b, smooth=False)
    # Cab windshield on the slope (tilted parallelogram)
    poly(
        draw,
        cell,
        [(0.32, 0.26), (0.55, 0.28), (0.62, 0.38), (0.38, 0.4)],
        train_b,
        smooth=False,
    )
    poly(draw, cell, [(0.38, 0.3), (0.52, 0.31), (0.55, 0.36), (0.4, 0.36)], mix(glass, WHITE, 0.4), smooth=False, outline=False)
    # Door on body
    poly(draw, cell, [(-0.08, 0.24), (0.02, 0.24), (0.02, 0.5), (-0.08, 0.5)], door, smooth=False)
    # Headlight at tip
    blob(draw, cell, (0.82, 0.4), 0.03, (255, 240, 160))
    # Pantograph on roof
    poly(draw, cell, [(-0.2, 0.22), (-0.2, 0.1), (-0.08, 0.04), (-0.02, 0.12), (-0.08, 0.22)], pillar, closed=False, smooth=False)
    # Wheels under train
    for wx in (-0.4, -0.15, 0.15, 0.4):
        blob(draw, cell, (wx, 0.52), 0.04, (48, 48, 52), outline=False)

    # Passengers on platform (left of train)
    for px, bag in ((-0.75, (220, 72, 72)), (-0.62, (240, 196, 64))):
        blob(draw, cell, (px, 0.18), 0.03, (240, 200, 176), outline=False)
        poly(draw, cell, [(px - 0.03, 0.22), (px + 0.03, 0.22), (px + 0.03, 0.36), (px - 0.03, 0.36)], (72, 120, 180), smooth=False)
        poly(draw, cell, [(px + 0.04, 0.28), (px + 0.09, 0.28), (px + 0.09, 0.38), (px + 0.04, 0.38)], bag, smooth=False)


def recipe_hospital(draw, box):
    """Hospital after reference: center tower + red cross, side wings, HOSPITAL fascia, trees."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = (236, 226, 210)
    wall_d = mix(wall, INK, 0.08)
    glass = (120, 176, 210)
    glass_l = (160, 204, 228)
    red = (220, 56, 64)
    steps = (168, 176, 184)
    trunk = (120, 84, 52)
    leaf = (72, 148, 88)
    ground_shadow(draw, cell, footprint_width=0.92, y=0.94)

    # Grey stepped base
    poly(draw, cell, [(-0.78, 0.62), (0.78, 0.62), (0.82, 0.7), (-0.82, 0.7)], steps, smooth=False)
    poly(draw, cell, [(-0.82, 0.7), (0.82, 0.7), (0.86, 0.78), (-0.86, 0.78)], mix(steps, INK, 0.12), smooth=False)

    # Side wings (two stories) — narrower so center tower can be wider
    for left, right in ((-0.78, -0.36), (0.36, 0.78)):
        poly(draw, cell, [(left, -0.05), (right, -0.05), (right, 0.62), (left, 0.62)], wall, smooth=False)
        # Red floor trims
        poly(draw, cell, [(left, -0.05), (right, -0.05), (right, 0.02), (left, 0.02)], red, smooth=False)
        poly(draw, cell, [(left, 0.28), (right, 0.28), (right, 0.34), (left, 0.34)], red, smooth=False)
        mid = (left + right) / 2
        # Upper window(s)
        if left < 0:
            poly(draw, cell, [(mid - 0.12, 0.06), (mid + 0.12, 0.06), (mid + 0.12, 0.26), (mid - 0.12, 0.26)], glass, smooth=False)
            for gx in (-0.04, 0.04):
                poly(draw, cell, [(mid + gx, 0.06), (mid + gx, 0.26)], mix(glass, INK, 0.2), closed=False, smooth=False)
            poly(draw, cell, [(mid - 0.12, 0.16), (mid + 0.12, 0.16)], mix(glass, INK, 0.2), closed=False, smooth=False)
        else:
            for y in (0.06, 0.16):
                poly(draw, cell, [(mid - 0.12, y), (mid + 0.12, y), (mid + 0.12, y + 0.08), (mid - 0.12, y + 0.08)], glass, smooth=False)
                poly(draw, cell, [(mid, y), (mid, y + 0.08)], mix(glass, INK, 0.2), closed=False, smooth=False)
        # Lower wide window
        poly(draw, cell, [(mid - 0.14, 0.4), (mid + 0.14, 0.4), (mid + 0.14, 0.56), (mid - 0.14, 0.56)], glass_l, smooth=False)
        for gx in (-0.045, 0.045):
            poly(draw, cell, [(mid + gx, 0.4), (mid + gx, 0.56)], mix(glass, INK, 0.15), closed=False, smooth=False)

    # Wider central tower
    poly(draw, cell, [(-0.4, -0.62), (0.4, -0.62), (0.4, 0.62), (-0.4, 0.62)], wall_d, smooth=False)
    poly(draw, cell, [(-0.4, -0.62), (0.4, -0.62), (0.4, -0.54), (-0.4, -0.54)], red, smooth=False)
    # Red medical cross
    poly(draw, cell, [(-0.07, -0.52), (0.07, -0.52), (0.07, -0.18), (-0.07, -0.18)], red, smooth=False)
    poly(draw, cell, [(-0.18, -0.4), (0.18, -0.4), (0.18, -0.28), (-0.18, -0.28)], red, smooth=False)
    # Three tall vertical windows
    for x in (-0.2, 0.0, 0.2):
        poly(draw, cell, [(x - 0.05, -0.1), (x + 0.05, -0.1), (x + 0.05, 0.22), (x - 0.05, 0.22)], glass, smooth=False)

    # HOSPITAL fascia on the tower (above awning), then red awning + blue doors
    poly(draw, cell, [(-0.32, 0.24), (0.32, 0.24), (0.32, 0.36), (-0.32, 0.36)], mix(wall, WHITE, 0.35), smooth=False, outline=False)
    _sign_text(draw, cell, "HOSPITAL", center=(0.0, 0.3), fill=red, width_frac=0.34)
    poly(draw, cell, [(-0.2, 0.38), (0.2, 0.38), (0.18, 0.44), (-0.18, 0.44)], red, smooth=False)
    poly(draw, cell, [(-0.16, 0.44), (0.16, 0.44), (0.16, 0.62), (-0.16, 0.62)], glass, smooth=False)
    poly(draw, cell, [(0.0, 0.44), (0.0, 0.62)], mix(glass, WHITE, 0.4), closed=False, smooth=False)

    # Side trees
    for tx in (-0.85, 0.85):
        poly(draw, cell, [(tx - 0.035, 0.5), (tx + 0.035, 0.5), (tx + 0.035, 0.72), (tx - 0.035, 0.72)], trunk, smooth=False)
        blob(draw, cell, (tx, 0.32), (0.14, 0.2), leaf)
        blob(draw, cell, (tx, 0.62), (0.1, 0.08), mix(leaf, INK, 0.1), outline=False)  # bush


def recipe_restaurant(draw, box):
    """Restaurant storefront after reference: fascia, striped awnings, door, hanging cutlery sign, A-frame menu."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = FILLS["item_restaurant"]
    fascia = mix(wall, WHITE, 0.35)
    awning_a = mix(wall, INK, 0.35)
    awning_b = mix(wall, WHITE, 0.25)
    glass = (186, 214, 230)
    door = (156, 92, 58)
    sign = (236, 228, 210)
    metal = (120, 120, 128)
    bush = (72, 140, 88)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.92)
    # Building body — fill most of the cell
    _building(draw, cell, wall, left=-0.72, right=0.72, top=-0.48, bottom=0.62)
    # Top fascia board with RESTAURANT
    poly(draw, cell, [(-0.55, -0.68), (0.55, -0.68), (0.55, -0.42), (-0.55, -0.42)], fascia, smooth=False)
    _sign_text(draw, cell, "RESTAURANT", center=(0.0, -0.55), fill=INK, width_frac=0.72)
    # Two windows + striped awnings
    for cx in (-0.38, 0.38):
        poly(draw, cell, [(cx - 0.2, -0.02), (cx + 0.2, -0.02), (cx + 0.2, 0.36), (cx - 0.2, 0.36)], glass, smooth=False)
        poly(draw, cell, [(cx - 0.26, -0.32), (cx + 0.26, -0.32), (cx + 0.2, -0.06), (cx - 0.2, -0.06)], awning_a, smooth=False)
        for i, x in enumerate((cx - 0.24, cx - 0.08, cx + 0.08)):
            color = awning_b if i % 2 == 0 else awning_a
            poly(
                draw,
                cell,
                [(x, -0.32), (x + 0.12, -0.32), (x + 0.1, -0.06), (x - 0.02, -0.06)],
                color,
                smooth=False,
                outline=False,
            )
    # Center door with arched top light
    poly(draw, cell, [(-0.14, 0.02), (0.14, 0.02), (0.14, 0.62), (-0.14, 0.62)], door, smooth=False)
    blob(draw, cell, (0.0, 0.12), (0.09, 0.1), glass, outline=False)
    blob(draw, cell, (0.08, 0.36), 0.025, mix(door, WHITE, 0.4), outline=False)
    # Wall lanterns
    for x in (-0.62, 0.62):
        capsule_between(draw, cell, (x, -0.12), (x, 0.06), 0.03, metal)
        blob(draw, cell, (x, 0.1), (0.06, 0.08), (240, 210, 120))
    # Hanging round sign with fork + spoon
    capsule_between(draw, cell, (0.62, -0.22), (0.78, -0.22), 0.035, metal)
    blob(draw, cell, (0.78, -0.02), 0.16, sign)
    for fx in (0.72, 0.76, 0.8):
        capsule_between(draw, cell, (fx, -0.12), (fx, 0.02), 0.018, metal)
    capsule_between(draw, cell, (0.76, 0.02), (0.76, 0.1), 0.03, metal)
    blob(draw, cell, (0.86, -0.06), (0.04, 0.05), metal, outline=False)
    capsule_between(draw, cell, (0.86, -0.02), (0.86, 0.1), 0.022, metal)
    # A-frame menu board with cloche
    poly(draw, cell, [(0.28, 0.38), (0.52, 0.38), (0.58, 0.72), (0.22, 0.72)], sign, smooth=False)
    blob(draw, cell, (0.4, 0.48), (0.09, 0.06), metal, outline=False)
    poly(draw, cell, [(0.4, 0.42), (0.4, 0.48)], metal, closed=False, smooth=False)
    for y in (0.58, 0.64):
        poly(draw, cell, [(0.3, y), (0.5, y)], mix(sign, INK, 0.35), closed=False, smooth=False)
    # Low bushes
    blob(draw, cell, (-0.78, 0.52), (0.14, 0.12), bush, outline=False)
    blob(draw, cell, (0.08, 0.55), (0.12, 0.1), bush, outline=False)


def recipe_cafe(draw, box):
    """Cafe storefront after reference: CAFE fascia + cup, striped awning, green door, window display."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = FILLS["item_cafe"]
    fascia = mix(wall, WHITE, 0.45)
    red = (196, 56, 56)
    stripe = mix(red, WHITE, 0.55)
    glass = (210, 230, 240)
    door = (46, 110, 72)
    wood = (150, 100, 64)
    sign = (236, 220, 190)
    metal = (48, 48, 52)
    bush = (72, 140, 88)
    flower = [(240, 188, 64), (168, 88, 160), (232, 112, 140)]
    ground_shadow(draw, cell, footprint_width=0.95, y=0.92)
    # Building
    _building(draw, cell, wall, left=-0.7, right=0.7, top=-0.28, bottom=0.55)
    # Roof fascia with cup + CAFE
    poly(draw, cell, [(-0.42, -0.78), (0.42, -0.78), (0.48, -0.32), (-0.48, -0.32)], fascia, smooth=False)
    # Cup on fascia
    blob(draw, cell, (0.0, -0.68), (0.1, 0.04), wood, outline=False)
    poly(draw, cell, [(-0.09, -0.68), (0.09, -0.68), (0.07, -0.55), (-0.07, -0.55)], WHITE, smooth=False)
    poly(draw, cell, [(0.09, -0.64), (0.16, -0.62), (0.16, -0.56), (0.09, -0.54)], WHITE, smooth=True)
    for x in (-0.04, 0.0, 0.04):
        poly(draw, cell, [(x, -0.78), (x - 0.02, -0.72), (x + 0.02, -0.7)], mix(wall, INK, 0.25), closed=False, smooth=True)
    _sign_text(draw, cell, "CAFE", center=(0.0, -0.42), fill=mix(wall, INK, 0.55), width_frac=0.45)
    # Red-white striped scalloped awning
    poly(draw, cell, [(-0.72, -0.28), (0.72, -0.28), (0.68, -0.08), (-0.68, -0.08)], red, smooth=False)
    for i, x in enumerate((-0.65, -0.45, -0.25, -0.05, 0.15, 0.35, 0.55)):
        color = stripe if i % 2 == 0 else red
        poly(
            draw,
            cell,
            [(x, -0.08), (x + 0.14, -0.08), (x + 0.16, 0.06), (x + 0.07, 0.1), (x - 0.02, 0.06)],
            color,
            smooth=True,
            outline=False,
        )
    # Green door (left)
    poly(draw, cell, [(-0.55, -0.02), (-0.22, -0.02), (-0.22, 0.55), (-0.55, 0.55)], door, smooth=False)
    poly(draw, cell, [(-0.5, 0.02), (-0.27, 0.02), (-0.27, 0.28), (-0.5, 0.28)], glass, smooth=False)
    poly(draw, cell, [(-0.46, 0.08), (-0.32, 0.08), (-0.32, 0.16), (-0.46, 0.16)], WHITE, smooth=False, outline=False)
    blob(draw, cell, (-0.28, 0.38), 0.025, (220, 180, 64), outline=False)
    # Big display window
    poly(draw, cell, [(-0.12, -0.02), (0.55, -0.02), (0.55, 0.42), (-0.12, 0.42)], glass, smooth=False)
    # Interior: menu board, cake, cup, lamp
    poly(draw, cell, [(-0.05, 0.02), (0.12, 0.02), (0.12, 0.22), (-0.05, 0.22)], (48, 48, 52), smooth=False, outline=False)
    for y in (0.08, 0.12, 0.16):
        poly(draw, cell, [(-0.02, y), (0.09, y)], mix(WHITE, (48, 48, 52), 0.2), closed=False, smooth=False)
    blob(draw, cell, (0.28, 0.28), (0.08, 0.04), wood, outline=False)
    blob(draw, cell, (0.28, 0.22), 0.06, (196, 120, 72), outline=False)
    blob(draw, cell, (0.28, 0.18), 0.045, (168, 96, 56), outline=False)
    poly(draw, cell, [(0.42, 0.2), (0.52, 0.2), (0.5, 0.32), (0.44, 0.32)], (240, 220, 200), smooth=False)
    blob(draw, cell, (0.47, 0.16), 0.025, red, outline=False)
    blob(draw, cell, (0.2, 0.08), 0.04, bush, outline=False)
    capsule_between(draw, cell, (0.35, -0.02), (0.35, 0.08), 0.02, metal)
    blob(draw, cell, (0.35, 0.1), (0.05, 0.04), metal, outline=False)
    # Flower box under window
    poly(draw, cell, [(-0.12, 0.42), (0.55, 0.42), (0.55, 0.52), (-0.12, 0.52)], wood, smooth=False)
    for i, x in enumerate((-0.02, 0.12, 0.26, 0.4)):
        blob(draw, cell, (x, 0.38), 0.05, flower[i % 3], outline=False)
    # Pot plant left of door
    poly(draw, cell, [(-0.72, 0.45), (-0.58, 0.45), (-0.56, 0.58), (-0.74, 0.58)], (176, 96, 64), smooth=False)
    blob(draw, cell, (-0.65, 0.32), (0.12, 0.16), bush, outline=False)
    # Hanging round sign with coffee bean
    capsule_between(draw, cell, (0.62, -0.12), (0.78, -0.12), 0.03, metal)
    blob(draw, cell, (0.78, 0.02), 0.14, sign)
    blob(draw, cell, (0.78, 0.02), (0.05, 0.07), wood, outline=False)


def recipe_mall(draw, box):
    """Mall after reference: modern glass block, MALL fascia, sale banners, lawn and lamps."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = (128, 112, 176)
    glass = (168, 210, 236)
    pink = (232, 112, 152)
    orange = (240, 140, 56)
    lawn = (88, 168, 96)
    road = (96, 100, 108)
    lamp = (48, 48, 52)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)
    # Side towers
    _building(draw, cell, wall, left=-0.78, right=-0.42, top=-0.35, bottom=0.42)
    _building(draw, cell, wall, left=0.42, right=0.78, top=-0.2, bottom=0.42)
    # Center glass atrium
    _building(draw, cell, glass, left=-0.42, right=0.42, top=-0.55, bottom=0.42)
    for y in (-0.42, -0.22, -0.02, 0.18):
        poly(draw, cell, [(-0.4, y), (0.4, y)], mix(glass, INK, 0.12), closed=False, smooth=False)
    for x in (-0.2, 0.0, 0.2):
        poly(draw, cell, [(x, -0.52), (x, 0.4)], mix(glass, INK, 0.1), closed=False, smooth=False)
    # MALL fascia
    poly(draw, cell, [(-0.32, -0.72), (0.32, -0.72), (0.32, -0.52), (-0.32, -0.52)], pink, smooth=False)
    _sign_text(draw, cell, "MALL", center=(0.0, -0.62), fill=WHITE, width_frac=0.4)
    # Sale banners
    poly(draw, cell, [(-0.72, -0.15), (-0.48, -0.15), (-0.48, 0.35), (-0.72, 0.35)], orange, smooth=False)
    for y in (-0.05, 0.05, 0.15):
        poly(draw, cell, [(-0.68, y), (-0.52, y)], mix(orange, WHITE, 0.45), closed=False, smooth=False)
    poly(draw, cell, [(0.48, -0.05), (0.72, -0.05), (0.72, 0.32), (0.48, 0.32)], pink, smooth=False)
    for y in (0.05, 0.15):
        poly(draw, cell, [(0.52, y), (0.68, y)], mix(pink, WHITE, 0.4), closed=False, smooth=False)
    # Entrance + WELCOME bar
    poly(draw, cell, [(-0.18, 0.18), (0.18, 0.18), (0.18, 0.42), (-0.18, 0.42)], mix(glass, WHITE, 0.25), smooth=False)
    poly(draw, cell, [(-0.16, 0.18), (0.16, 0.18), (0.16, 0.26), (-0.16, 0.26)], pink, smooth=False)
    poly(draw, cell, [(0.0, 0.26), (0.0, 0.42)], mix(glass, INK, 0.2), closed=False, smooth=False)
    # Lawn + road
    poly(draw, cell, [(-0.85, 0.42), (0.85, 0.42), (0.85, 0.58), (-0.85, 0.58)], lawn, smooth=False, outline=False)
    for x in (-0.55, -0.2, 0.2, 0.55):
        blob(draw, cell, (x, 0.38), (0.08, 0.12), (56, 140, 72), outline=False)
        poly(draw, cell, [(x - 0.02, 0.42), (x + 0.02, 0.42), (x + 0.02, 0.52), (x - 0.02, 0.52)], (120, 80, 48), smooth=False, outline=False)
    poly(draw, cell, [(-0.9, 0.58), (0.9, 0.58), (0.9, 0.78), (-0.9, 0.78)], road, smooth=False)
    for x in (-0.35, 0.0, 0.35):
        poly(draw, cell, [(x - 0.06, 0.66), (x + 0.06, 0.66)], WHITE, closed=False, smooth=False)
    # Lamp posts
    for x in (-0.82, 0.82):
        capsule_between(draw, cell, (x, 0.15), (x, 0.55), 0.03, lamp)
        blob(draw, cell, (x - 0.06, 0.12), 0.04, (240, 196, 64), outline=False)
        blob(draw, cell, (x + 0.06, 0.12), 0.04, (240, 196, 64), outline=False)


def recipe_shop(draw, box):
    """Shop after reference: SHOP fascia, red-white awning, door, display bags, side shrubs."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = mix(FILLS["item_shop"], WHITE, 0.35)
    base = (140, 148, 156)
    red = (220, 56, 64)
    stripe = (230, 240, 246)
    glass = (186, 220, 240)
    door = (196, 140, 72)
    frame = (200, 160, 64)
    bush = (72, 160, 88)
    sign = (240, 168, 56)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.92)
    # Building + stone base
    _building(draw, cell, wall, left=-0.62, right=0.62, top=-0.28, bottom=0.42)
    poly(draw, cell, [(-0.62, 0.42), (0.62, 0.42), (0.62, 0.58), (-0.62, 0.58)], base, smooth=False)
    # SHOP fascia (rounded pill look via thick board)
    poly(draw, cell, [(-0.4, -0.68), (0.4, -0.68), (0.4, -0.4), (-0.4, -0.4)], sign, smooth=False)
    poly(draw, cell, [(-0.36, -0.64), (0.36, -0.64), (0.36, -0.44), (-0.36, -0.44)], mix(sign, WHITE, 0.25), smooth=False, outline=False)
    _sign_text(draw, cell, "SHOP", center=(0.0, -0.54), fill=WHITE, width_frac=0.42)
    # Red / pale striped scalloped awning
    poly(draw, cell, [(-0.7, -0.32), (0.7, -0.32), (0.62, -0.05), (-0.62, -0.05)], red, smooth=False)
    for i, x in enumerate((-0.62, -0.42, -0.22, -0.02, 0.18, 0.38, 0.58)):
        color = stripe if i % 2 == 0 else red
        poly(
            draw,
            cell,
            [(x, -0.05), (x + 0.14, -0.05), (x + 0.16, 0.1), (x + 0.07, 0.14), (x - 0.02, 0.1)],
            color,
            smooth=True,
            outline=False,
        )
    # Door (left)
    poly(draw, cell, [(-0.52, 0.0), (-0.18, 0.0), (-0.18, 0.5), (-0.52, 0.5)], door, smooth=False)
    poly(draw, cell, [(-0.48, 0.04), (-0.22, 0.04), (-0.22, 0.26), (-0.48, 0.26)], glass, smooth=False)
    blob(draw, cell, (-0.35, 0.12), 0.04, (240, 196, 48), outline=False)
    blob(draw, cell, (-0.24, 0.36), 0.025, (220, 180, 64), outline=False)
    # Steps + mat
    poly(draw, cell, [(-0.55, 0.5), (-0.15, 0.5), (-0.12, 0.58), (-0.58, 0.58)], (186, 210, 230), smooth=False)
    poly(draw, cell, [(-0.42, 0.52), (-0.28, 0.52), (-0.28, 0.56), (-0.42, 0.56)], red, smooth=False, outline=False)
    # Display window + goods (bags / boxes)
    poly(draw, cell, [(-0.08, 0.0), (0.52, 0.0), (0.52, 0.4), (-0.08, 0.4)], frame, smooth=False)
    poly(draw, cell, [(-0.04, 0.04), (0.48, 0.04), (0.48, 0.36), (-0.04, 0.36)], glass, smooth=False)
    poly(draw, cell, [(0.02, 0.18), (0.16, 0.18), (0.16, 0.3), (0.02, 0.3)], (96, 140, 200), smooth=False, outline=False)
    poly(draw, cell, [(0.04, 0.12), (0.14, 0.12), (0.14, 0.18), (0.04, 0.18)], (232, 140, 168), smooth=False, outline=False)
    poly(draw, cell, [(0.22, 0.2), (0.34, 0.2), (0.36, 0.32), (0.2, 0.32)], red, smooth=False)
    poly(draw, cell, [(0.24, 0.16), (0.32, 0.16), (0.32, 0.2), (0.24, 0.2)], (120, 80, 48), smooth=False, outline=False)
    poly(draw, cell, [(0.38, 0.12), (0.46, 0.12), (0.46, 0.3), (0.38, 0.3)], (72, 128, 188), smooth=False, outline=False)
    poly(draw, cell, [(0.28, 0.08), (0.42, 0.08), (0.44, 0.18), (0.26, 0.18)], (240, 176, 64), smooth=False)
    # Red bench under window
    poly(draw, cell, [(-0.05, 0.4), (0.48, 0.4), (0.48, 0.48), (-0.05, 0.48)], red, smooth=False)
    blob(draw, cell, (0.0, 0.38), 0.035, bush, outline=False)
    blob(draw, cell, (0.42, 0.38), 0.035, bush, outline=False)
    # Side shrubs in pots
    poly(draw, cell, [(-0.82, 0.45), (-0.66, 0.45), (-0.64, 0.58), (-0.84, 0.58)], (220, 120, 64), smooth=False)
    blob(draw, cell, (-0.74, 0.28), (0.14, 0.18), bush, outline=False)
    poly(draw, cell, [(0.66, 0.45), (0.82, 0.45), (0.84, 0.58), (0.64, 0.58)], base, smooth=False)
    blob(draw, cell, (0.74, 0.28), (0.14, 0.18), bush, outline=False)


def _park_tree(draw, cell, cx, base_y, scale=1.0, canopy_fill=None, trunk_fill=(120, 78, 48)):
    """Cloud-canopy park tree (reference: rounded leafy clumps + thick trunk)."""
    canopy = canopy_fill or FILLS["item_park"]
    light = mix(canopy, WHITE, 0.28)
    dark = mix(canopy, INK, 0.18)
    tw = 0.055 * scale
    poly(
        draw,
        cell,
        [
            (cx - tw, base_y - 0.42 * scale),
            (cx + tw, base_y - 0.42 * scale),
            (cx + tw * 1.35, base_y),
            (cx - tw * 1.35, base_y),
        ],
        trunk_fill,
        smooth=False,
    )
    cy = base_y - 0.48 * scale
    blob(draw, cell, (cx - 0.16 * scale, cy + 0.02 * scale), (0.2 * scale, 0.16 * scale), dark)
    blob(draw, cell, (cx + 0.16 * scale, cy + 0.04 * scale), (0.18 * scale, 0.15 * scale), canopy)
    blob(draw, cell, (cx, cy - 0.14 * scale), (0.24 * scale, 0.2 * scale), canopy)
    blob(draw, cell, (cx - 0.06 * scale, cy - 0.08 * scale), (0.1 * scale, 0.09 * scale), light, outline=False)


def _park_lamp(draw, cell, cx, base_y):
    """Vintage park lamp: pedestal, pole, glowing lantern."""
    metal = (88, 108, 128)
    glow = (255, 220, 120)
    poly(draw, cell, [(cx - 0.06, base_y - 0.02), (cx + 0.06, base_y - 0.02), (cx + 0.05, base_y), (cx - 0.05, base_y)], metal, smooth=False)
    capsule_between(draw, cell, (cx, base_y - 0.02), (cx, base_y - 0.52), 0.028, metal)
    poly(draw, cell, [(cx - 0.07, base_y - 0.58), (cx + 0.07, base_y - 0.58), (cx + 0.06, base_y - 0.48), (cx - 0.06, base_y - 0.48)], metal, smooth=False)
    blob(draw, cell, (cx, base_y - 0.54), (0.05, 0.045), glow, outline=False)
    blob(draw, cell, (cx - 0.015, base_y - 0.555), 0.015, mix(glow, WHITE, 0.5), outline=False)


class _ParkTokens(_FillTokens):
    """Park scene sits smaller in the cell than storefront icons."""

    SAFE_INSET = 0.14


def recipe_park(draw, box):
    """City park: skyline, hills, path, trees, twin lamps, and a wooden bench (ref)."""
    cell = Cell.from_box(box, tokens=_ParkTokens())
    sky = (120, 196, 232)
    cloud = (248, 252, 255)
    hill_a = (86, 168, 92)
    hill_b = (110, 186, 104)
    hill_c = (72, 148, 82)
    path = (214, 188, 142)
    path_edge = (186, 158, 112)
    wood = (156, 108, 62)
    wood_dark = (112, 78, 44)
    metal = (72, 88, 104)
    bush = (64, 140, 72)
    ground_shadow(draw, cell, footprint_width=0.92, y=0.94)

    # Sky
    poly(draw, cell, [(-0.98, -0.95), (0.98, -0.95), (0.98, 0.2), (-0.98, 0.2)], sky, smooth=False, outline=False)
    blob(draw, cell, (-0.55, -0.72), (0.28, 0.1), cloud, outline=False)
    blob(draw, cell, (-0.38, -0.74), (0.18, 0.08), cloud, outline=False)
    blob(draw, cell, (0.42, -0.78), (0.32, 0.1), cloud, outline=False)
    blob(draw, cell, (0.58, -0.8), (0.16, 0.07), cloud, outline=False)

    # Distant city skyline
    skyline = (168, 188, 208)
    skyline_d = mix(skyline, INK, 0.12)
    buildings = [
        (-0.72, 0.22, -0.18),
        (-0.52, 0.14, -0.42),
        (-0.36, 0.12, -0.28),
        (-0.18, 0.16, -0.55),
        (0.0, 0.14, -0.35),
        (0.16, 0.12, -0.48),
        (0.32, 0.15, -0.22),
        (0.48, 0.13, -0.4),
        (0.66, 0.18, -0.2),
    ]
    for cx, half_w, top in buildings:
        fill = skyline if int(cx * 10) % 2 == 0 else skyline_d
        poly(draw, cell, [(cx - half_w, top), (cx + half_w, top), (cx + half_w, 0.05), (cx - half_w, 0.05)], fill, smooth=False, outline=False)
        if top < -0.4:
            poly(draw, cell, [(cx - half_w * 0.35, top), (cx, top - 0.1), (cx + half_w * 0.35, top)], fill, smooth=False, outline=False)

    # Rolling hills (back → front)
    poly(
        draw,
        cell,
        [(-0.98, 0.0), (-0.5, -0.08), (0.0, 0.02), (0.45, -0.1), (0.98, 0.0), (0.98, 0.35), (-0.98, 0.35)],
        hill_c,
        smooth=True,
        outline=False,
    )
    poly(
        draw,
        cell,
        [(-0.98, 0.12), (-0.4, 0.02), (0.2, 0.12), (0.7, 0.04), (0.98, 0.14), (0.98, 0.55), (-0.98, 0.55)],
        hill_a,
        smooth=True,
        outline=False,
    )
    poly(
        draw,
        cell,
        [(-0.08, 0.12), (0.06, 0.12), (0.18, 0.42), (0.02, 0.55), (-0.16, 0.42)],
        path_edge,
        smooth=True,
        outline=False,
    )
    poly(
        draw,
        cell,
        [(-0.05, 0.14), (0.04, 0.14), (0.14, 0.4), (0.0, 0.52), (-0.12, 0.4)],
        path,
        smooth=True,
        outline=False,
    )
    poly(
        draw,
        cell,
        [(-0.98, 0.38), (-0.2, 0.32), (0.3, 0.4), (0.98, 0.34), (0.98, 0.88), (-0.98, 0.88)],
        hill_b,
        smooth=True,
        outline=False,
    )

    _park_tree(draw, cell, -0.55, 0.38, scale=0.85, canopy_fill=(56, 140, 78))
    _park_tree(draw, cell, -0.22, 0.28, scale=0.55, canopy_fill=(72, 156, 88))
    _park_tree(draw, cell, 0.28, 0.3, scale=0.6, canopy_fill=(64, 148, 84))
    _park_tree(draw, cell, 0.62, 0.36, scale=0.9, canopy_fill=(52, 132, 72))

    poly(
        draw,
        cell,
        [(-0.95, 0.58), (0.95, 0.58), (0.98, 0.9), (-0.98, 0.9)],
        path,
        smooth=False,
        outline=False,
    )
    poly(draw, cell, [(-0.95, 0.58), (0.95, 0.58), (0.9, 0.64), (-0.9, 0.64)], path_edge, smooth=False, outline=False)

    _park_tree(draw, cell, -0.82, 0.72, scale=1.15, canopy_fill=(48, 128, 70))
    _park_tree(draw, cell, 0.82, 0.72, scale=1.1, canopy_fill=(56, 136, 76))

    _park_lamp(draw, cell, -0.38, 0.72)
    _park_lamp(draw, cell, 0.38, 0.72)

    poly(draw, cell, [(-0.22, 0.48), (0.22, 0.48), (0.22, 0.54), (-0.22, 0.54)], wood_dark, smooth=False)
    for y in (0.49, 0.515):
        poly(draw, cell, [(-0.2, y), (0.2, y)], mix(wood, WHITE, 0.2), closed=False, smooth=False)
    poly(draw, cell, [(-0.24, 0.54), (0.24, 0.54), (0.22, 0.62), (-0.22, 0.62)], wood, smooth=False)
    for y in (0.56, 0.585, 0.61):
        poly(draw, cell, [(-0.2, y), (0.2, y)], mix(wood, INK, 0.15), closed=False, smooth=False)
    poly(draw, cell, [(-0.26, 0.5), (-0.2, 0.5), (-0.2, 0.62), (-0.26, 0.62)], metal, smooth=False)
    poly(draw, cell, [(0.2, 0.5), (0.26, 0.5), (0.26, 0.62), (0.2, 0.62)], metal, smooth=False)
    capsule_between(draw, cell, (-0.18, 0.62), (-0.18, 0.72), 0.025, metal)
    capsule_between(draw, cell, (0.18, 0.62), (0.18, 0.72), 0.025, metal)

    blob(draw, cell, (-0.55, 0.78), (0.14, 0.1), bush, outline=False)
    blob(draw, cell, (-0.62, 0.74), (0.08, 0.08), mix(bush, WHITE, 0.15), outline=False)
    blob(draw, cell, (0.55, 0.8), (0.16, 0.1), mix(bush, INK, 0.1), outline=False)
    for tip_x in (-0.48, -0.42, 0.48, 0.54):
        poly(draw, cell, [(tip_x, 0.78), (tip_x - 0.02, 0.68), (tip_x + 0.02, 0.68)], (72, 148, 72), smooth=False, outline=False)


def recipe_museum(draw, box):
    """Museum: classical columns + pediment with MUSEUM fascia."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    fill = FILLS["item_museum"]
    roof = mix(fill, INK, 0.22)
    col = mix(fill, WHITE, 0.4)
    steps = mix(fill, WHITE, 0.2)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.92)
    # Pediment
    poly(draw, cell, [(-0.72, -0.2), (0.0, -0.72), (0.72, -0.2)], roof, smooth=False)
    # MUSEUM board on pediment face
    poly(draw, cell, [(-0.4, -0.42), (0.4, -0.42), (0.4, -0.22), (-0.4, -0.22)], mix(fill, WHITE, 0.35), smooth=False)
    _sign_text(draw, cell, "MUSEUM", center=(0.0, -0.32), fill=INK, width_frac=0.55)
    _building(draw, cell, fill, left=-0.65, right=0.65, top=-0.2, bottom=0.45)
    for x in (-0.48, -0.24, 0.0, 0.24, 0.48):
        poly(draw, cell, [(x - 0.08, -0.12), (x + 0.08, -0.12), (x + 0.08, 0.45), (x - 0.08, 0.45)], col, smooth=False)
        blob(draw, cell, (x, -0.12), (0.09, 0.04), col, outline=False)
    # Steps
    poly(draw, cell, [(-0.75, 0.45), (0.75, 0.45), (0.8, 0.55), (-0.8, 0.55)], steps, smooth=False)
    poly(draw, cell, [(-0.82, 0.55), (0.82, 0.55), (0.88, 0.68), (-0.88, 0.68)], mix(steps, INK, 0.1), smooth=False)
    # Door
    poly(draw, cell, [(-0.12, 0.15), (0.12, 0.15), (0.12, 0.45), (-0.12, 0.45)], mix(fill, INK, 0.25), smooth=False)


def _beach_chair(draw, cell, cx, cy, stripe_a, stripe_b, wood=(168, 124, 72)):
    """Side-view deck chair: horizontal seat, upright back, vertical legs."""
    # Backrest (upright panel at the left of the seat)
    poly(
        draw,
        cell,
        [(cx, cy - 0.22), (cx + 0.08, cy - 0.22), (cx + 0.08, cy + 0.02), (cx, cy + 0.02)],
        wood,
        smooth=False,
    )
    for i, y in enumerate((-0.2, -0.15, -0.1, -0.05)):
        fill = stripe_a if i % 2 == 0 else stripe_b
        poly(
            draw,
            cell,
            [(cx + 0.01, cy + y), (cx + 0.07, cy + y), (cx + 0.07, cy + y + 0.04), (cx + 0.01, cy + y + 0.04)],
            fill,
            smooth=False,
            outline=False,
        )
    # Seat (flat)
    poly(
        draw,
        cell,
        [(cx, cy), (cx + 0.3, cy), (cx + 0.3, cy + 0.08), (cx, cy + 0.08)],
        wood,
        smooth=False,
    )
    for i, x in enumerate((0.02, 0.09, 0.16, 0.23)):
        fill = stripe_b if i % 2 == 0 else stripe_a
        poly(
            draw,
            cell,
            [(cx + x, cy + 0.01), (cx + x + 0.06, cy + 0.01), (cx + x + 0.06, cy + 0.07), (cx + x, cy + 0.07)],
            fill,
            smooth=False,
            outline=False,
        )
    # Arm + legs (all axis-aligned)
    capsule_between(draw, cell, (cx + 0.08, cy - 0.04), (cx + 0.26, cy - 0.04), 0.022, wood)
    for lx in (0.04, 0.12, 0.2, 0.28):
        capsule_between(draw, cell, (cx + lx, cy + 0.08), (cx + lx, cy + 0.2), 0.018, wood)


def recipe_beach(draw, box):
    """Beach scene: sky, clouds, sea/sand split, side-view parasol + two deck chairs (ref)."""
    cell = Cell.from_box(box, tokens=_ParkTokens())
    sky = (112, 188, 236)
    cloud = (252, 252, 255)
    deep = (48, 124, 180)
    mid = (72, 164, 200)
    foam = (255, 255, 255)
    sand = (236, 214, 168)
    sand_d = (214, 188, 140)
    canopy = (250, 232, 168)
    canopy_d = (214, 180, 100)
    pole = (140, 96, 58)
    horizon = -0.12
    shore = 0.18
    ground_shadow(draw, cell, footprint_width=0.92, y=0.94)

    # Sky + clouds
    poly(draw, cell, [(-0.98, -0.95), (0.98, -0.95), (0.98, horizon), (-0.98, horizon)], sky, smooth=False, outline=False)
    blob(draw, cell, (-0.35, -0.58), (0.32, 0.2), cloud, outline=False)
    blob(draw, cell, (-0.55, -0.5), (0.22, 0.14), cloud, outline=False)
    blob(draw, cell, (-0.18, -0.66), (0.2, 0.16), cloud, outline=False)
    blob(draw, cell, (-0.42, -0.74), (0.16, 0.12), cloud, outline=False)
    blob(draw, cell, (0.5, -0.6), (0.26, 0.12), cloud, outline=False)

    # Sea then sand — hard split, waves stay in sea
    poly(draw, cell, [(-0.98, horizon), (0.98, horizon), (0.98, shore), (-0.98, shore)], deep, smooth=False, outline=False)
    poly(draw, cell, [(-0.98, 0.0), (0.98, 0.0), (0.98, shore), (-0.98, shore)], mid, smooth=False, outline=False)
    for y in (-0.06, 0.02, 0.09):
        poly(
            draw,
            cell,
            [(-0.9, y), (-0.45, y + 0.02), (0.0, y), (0.45, y + 0.02), (0.9, y)],
            mix(foam, mid, 0.3),
            closed=False,
            smooth=True,
        )
    poly(
        draw,
        cell,
        [(-0.98, shore - 0.025), (0.98, shore - 0.025), (0.98, shore), (-0.98, shore)],
        foam,
        smooth=False,
        outline=False,
    )

    poly(draw, cell, [(-0.98, shore), (0.98, shore), (0.98, 0.92), (-0.98, 0.92)], sand, smooth=False, outline=False)
    for y in (0.38, 0.52, 0.68):
        poly(draw, cell, [(-0.7, y), (-0.15, y + 0.008), (0.35, y), (0.75, y + 0.006)], sand_d, closed=False, smooth=True)
    blob(draw, cell, (0.28, 0.8), (0.26, 0.05), mix(sand_d, INK, 0.1), outline=False)

    # Side-view beach umbrella (arched canopy above the sand, only pole crosses shore)
    ux = 0.32
    # Outer arch
    poly(
        draw,
        cell,
        [
            (ux - 0.4, 0.08),
            (ux - 0.32, -0.12),
            (ux - 0.14, -0.28),
            (ux, -0.32),
            (ux + 0.14, -0.28),
            (ux + 0.32, -0.12),
            (ux + 0.4, 0.08),
            (ux + 0.28, 0.12),
            (ux, 0.14),
            (ux - 0.28, 0.12),
        ],
        canopy,
        smooth=True,
    )
    # Inner shade (underside)
    poly(
        draw,
        cell,
        [
            (ux - 0.36, 0.08),
            (ux - 0.2, 0.12),
            (ux, 0.13),
            (ux + 0.2, 0.12),
            (ux + 0.36, 0.08),
            (ux + 0.2, 0.04),
            (ux, 0.03),
            (ux - 0.2, 0.04),
        ],
        canopy_d,
        smooth=True,
        outline=False,
    )
    for dx in (-0.26, -0.12, 0.0, 0.12, 0.26):
        poly(draw, cell, [(ux, -0.28), (ux + dx, 0.1)], mix(canopy_d, INK, 0.2), closed=False, smooth=False)
    blob(draw, cell, (ux - 0.1, -0.12), (0.09, 0.05), mix(canopy, WHITE, 0.4), outline=False)
    blob(draw, cell, (ux, -0.32), 0.035, mix(canopy_d, INK, 0.12))
    capsule_between(draw, cell, (ux, 0.12), (ux, 0.82), 0.03, pole)

    # Deck chairs fully on sand, same upright pose
    _beach_chair(draw, cell, 0.0, 0.48, (72, 140, 196), (248, 212, 96))
    _beach_chair(draw, cell, 0.22, 0.5, (232, 128, 72), (72, 148, 196))


def recipe_bridge(draw, box):
    """Cable-stayed bridge: twin towers + fan of stay cables over water (famous-bridge silhouette)."""
    cell = Cell.from_box(box, tokens=_ParkTokens())
    tower = (88, 96, 112)
    tower_l = mix(tower, WHITE, 0.2)
    deck = (112, 120, 136)
    cable = (72, 80, 96)
    water = (88, 152, 196)
    sky = (186, 214, 236)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)

    # Soft sky band
    poly(draw, cell, [(-0.98, -0.92), (0.98, -0.92), (0.98, 0.2), (-0.98, 0.2)], sky, smooth=False, outline=False)

    # Water
    poly(draw, cell, [(-0.98, 0.35), (0.98, 0.35), (0.98, 0.88), (-0.98, 0.88)], water, smooth=False, outline=False)
    for y in (0.45, 0.58, 0.7):
        poly(
            draw,
            cell,
            [(-0.9, y), (-0.35, y + 0.02), (0.25, y), (0.9, y + 0.02)],
            mix(water, WHITE, 0.22),
            closed=False,
            smooth=True,
        )

    # Deck (roadway spanning the cell)
    poly(draw, cell, [(-0.95, 0.12), (0.95, 0.12), (0.95, 0.26), (-0.95, 0.26)], deck, smooth=False)
    poly(draw, cell, [(-0.95, 0.08), (0.95, 0.08), (0.95, 0.14), (-0.95, 0.14)], mix(deck, WHITE, 0.25), smooth=False)
    # Center stripe
    for x in (-0.55, -0.25, 0.05, 0.35, 0.65):
        poly(draw, cell, [(x, 0.18), (x + 0.12, 0.18)], mix(deck, WHITE, 0.45), closed=False, smooth=False)

    # Twin H-style pylons (cable-stayed landmark look)
    for tx in (-0.32, 0.32):
        # Main shaft
        poly(draw, cell, [(tx - 0.07, -0.72), (tx + 0.07, -0.72), (tx + 0.09, 0.55), (tx - 0.09, 0.55)], tower, smooth=False)
        # Crossbeam near top
        poly(draw, cell, [(tx - 0.16, -0.58), (tx + 0.16, -0.58), (tx + 0.16, -0.48), (tx - 0.16, -0.48)], tower_l, smooth=False)
        # Cap
        poly(draw, cell, [(tx - 0.1, -0.78), (tx + 0.1, -0.78), (tx + 0.08, -0.7), (tx - 0.08, -0.7)], tower_l, smooth=False)
        # Pier footing in water
        poly(draw, cell, [(tx - 0.12, 0.5), (tx + 0.12, 0.5), (tx + 0.14, 0.62), (tx - 0.14, 0.62)], mix(tower, INK, 0.15), smooth=False)

    # Stay cables: fans from each tower top down to the deck (both sides)
    # Left tower: cables to the left span + toward center
    left_anchor = (-0.32, -0.62)
    right_anchor = (0.32, -0.62)
    left_deck_ends = (-0.9, -0.72, -0.55, -0.42, -0.08, 0.05)
    right_deck_ends = (-0.05, 0.08, 0.42, 0.55, 0.72, 0.9)
    for x in left_deck_ends:
        poly(draw, cell, [left_anchor, (x, 0.1)], cable, closed=False, smooth=False)
    for x in right_deck_ends:
        poly(draw, cell, [right_anchor, (x, 0.1)], cable, closed=False, smooth=False)
    # Extra inner fans crossing toward mid-span (classic cable-stayed look)
    for x in (-0.18, -0.05, 0.08, 0.2):
        poly(draw, cell, [left_anchor, (x, 0.1)], mix(cable, WHITE, 0.15), closed=False, smooth=False)
    for x in (-0.2, -0.08, 0.05, 0.18):
        poly(draw, cell, [right_anchor, (x, 0.1)], mix(cable, WHITE, 0.15), closed=False, smooth=False)

    # Side approach piers
    for x in (-0.78, 0.78):
        poly(draw, cell, [(x - 0.05, 0.26), (x + 0.05, 0.26), (x + 0.05, 0.55), (x - 0.05, 0.55)], mix(tower, INK, 0.1), smooth=False)


def _rect(draw, cell, left, top, right, bottom, fill, outline=True):
    poly(draw, cell, [(left, top), (right, top), (right, bottom), (left, bottom)], fill, smooth=False, outline=outline)


def recipe_school(draw, box):
    """Schoolhouse: red brick, clock pediment, SCHOOL fascia, flag, playground fence."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    brick = (196, 92, 72)
    brick_d = mix(brick, INK, 0.12)
    cream = (244, 232, 206)
    glass = (140, 196, 220)
    door = (92, 64, 48)
    flag = (56, 120, 196)
    grass = (88, 168, 96)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)
    _rect(draw, cell, -0.95, 0.68, 0.95, 0.88, grass, outline=False)
    # Main block
    _rect(draw, cell, -0.62, -0.18, 0.62, 0.68, brick)
    # Cream pediment
    poly(draw, cell, [(-0.7, -0.18), (0.0, -0.62), (0.7, -0.18)], cream, smooth=False)
    blob(draw, cell, (0.0, -0.28), 0.1, WHITE)
    poly(draw, cell, [(0.0, -0.34), (0.0, -0.28)], INK, closed=False, smooth=False)
    poly(draw, cell, [(0.0, -0.28), (0.06, -0.24)], INK, closed=False, smooth=False)
    # SCHOOL fascia
    _rect(draw, cell, -0.42, -0.12, 0.42, 0.06, cream)
    _sign_text(draw, cell, "SCHOOL", center=(0.0, -0.03), fill=brick_d, width_frac=0.48)
    # Windows sit below the fascia
    for cx in (-0.38, 0.38):
        for cy in (0.2, 0.46):
            _rect(draw, cell, cx - 0.1, cy - 0.08, cx + 0.1, cy + 0.08, glass)
            poly(draw, cell, [(cx, cy - 0.08), (cx, cy + 0.08)], mix(glass, INK, 0.2), closed=False, smooth=False)
            poly(draw, cell, [(cx - 0.1, cy), (cx + 0.1, cy)], mix(glass, INK, 0.2), closed=False, smooth=False)
    # Door + steps
    _rect(draw, cell, -0.12, 0.28, 0.12, 0.68, door)
    blob(draw, cell, (0.07, 0.5), 0.02, (220, 180, 64), outline=False)
    _rect(draw, cell, -0.18, 0.68, 0.18, 0.76, mix(cream, INK, 0.08))
    # Flag pole
    poly(draw, cell, [(0.78, -0.72), (0.78, 0.68)], (88, 88, 92), closed=False, smooth=False)
    poly(draw, cell, [(0.78, -0.7), (0.96, -0.62), (0.78, -0.54)], flag, smooth=False)
    # Fence
    for x in (-0.88, -0.78, -0.68, 0.68, 0.78, 0.88):
        poly(draw, cell, [(x, 0.58), (x, 0.74)], cream, closed=False, smooth=False)
    poly(draw, cell, [(-0.92, 0.62), (-0.64, 0.62)], cream, closed=False, smooth=False)
    poly(draw, cell, [(0.64, 0.62), (0.92, 0.62)], cream, closed=False, smooth=False)


def recipe_library(draw, box):
    """Library: stone block, book spines in windows, LIBRARY fascia, stacked books."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    stone = (176, 164, 148)
    stone_d = mix(stone, INK, 0.14)
    glass = (168, 206, 224)
    fascia = (72, 108, 156)
    spine = [(196, 72, 72), (72, 132, 88), (220, 168, 56), (96, 112, 180)]
    wood = (140, 96, 56)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)
    _rect(draw, cell, -0.72, -0.28, 0.72, 0.62, stone)
    # Cornice
    _rect(draw, cell, -0.78, -0.38, 0.78, -0.28, stone_d)
    # LIBRARY fascia
    _rect(draw, cell, -0.55, -0.22, 0.55, -0.02, fascia)
    _sign_text(draw, cell, "LIBRARY", center=(0.0, -0.12), fill=WHITE, width_frac=0.62)
    # Two tall window bays with book spines
    for left in (-0.62, 0.08):
        _rect(draw, cell, left, 0.08, left + 0.54, 0.42, glass)
        for i, x in enumerate((left + 0.06, left + 0.16, left + 0.26, left + 0.36)):
            _rect(draw, cell, x, 0.12, x + 0.08, 0.38, spine[i], outline=False)
            poly(draw, cell, [(x + 0.02, 0.18), (x + 0.06, 0.18)], WHITE, closed=False, smooth=False)
    # Door
    _rect(draw, cell, -0.12, 0.28, 0.12, 0.62, wood)
    blob(draw, cell, (0.07, 0.46), 0.02, (220, 180, 64), outline=False)
    # Steps
    _rect(draw, cell, -0.78, 0.62, 0.78, 0.72, mix(stone, INK, 0.1))
    _rect(draw, cell, -0.82, 0.72, 0.82, 0.8, mix(stone, INK, 0.18))
    # Book stack on the right step
    _rect(draw, cell, 0.42, 0.5, 0.7, 0.56, spine[0])
    _rect(draw, cell, 0.44, 0.44, 0.68, 0.5, spine[2])
    _rect(draw, cell, 0.46, 0.38, 0.66, 0.44, spine[1])


def recipe_bank(draw, box):
    """Bank: classical pediment, four columns, BANK fascia, vault door."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    stone = (228, 220, 200)
    stone_d = mix(stone, INK, 0.12)
    gold = (212, 168, 64)
    door = (72, 88, 120)
    glass = (160, 196, 216)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)
    # Platform
    _rect(draw, cell, -0.82, 0.62, 0.82, 0.74, stone_d)
    _rect(draw, cell, -0.86, 0.74, 0.86, 0.82, mix(stone_d, INK, 0.1))
    # Body
    _rect(draw, cell, -0.72, -0.22, 0.72, 0.62, stone)
    # Pediment
    poly(draw, cell, [(-0.78, -0.22), (0.0, -0.62), (0.78, -0.22)], stone_d, smooth=False)
    blob(draw, cell, (0.0, -0.32), 0.08, gold, outline=False)
    # BANK fascia
    _rect(draw, cell, -0.28, -0.18, 0.28, -0.02, gold)
    _sign_text(draw, cell, "BANK", center=(0.0, -0.1), fill=INK, width_frac=0.32)
    # Columns
    for x in (-0.52, -0.22, 0.22, 0.52):
        _rect(draw, cell, x - 0.07, -0.02, x + 0.07, 0.58, mix(stone, WHITE, 0.35))
        _rect(draw, cell, x - 0.09, -0.06, x + 0.09, -0.02, stone_d)
        _rect(draw, cell, x - 0.09, 0.54, x + 0.09, 0.62, stone_d)
    # Vault door between inner columns
    blob(draw, cell, (0.0, 0.28), 0.16, door)
    blob(draw, cell, (0.0, 0.28), 0.06, gold, outline=False)
    for ang in ((0.1, 0.28), (-0.1, 0.28), (0.0, 0.18), (0.0, 0.38)):
        blob(draw, cell, ang, 0.018, mix(gold, WHITE, 0.3), outline=False)
    # Side windows
    _rect(draw, cell, -0.68, 0.08, -0.58, 0.28, glass)
    _rect(draw, cell, 0.58, 0.08, 0.68, 0.28, glass)


def recipe_house(draw, box):
    """House: pitched roof, chimney, windows, door, path, mailbox."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = (236, 214, 176)
    roof = (176, 72, 64)
    roof_d = mix(roof, INK, 0.15)
    glass = (148, 196, 220)
    door = (92, 128, 168)
    chimney = (140, 108, 88)
    grass = (96, 168, 96)
    path = (196, 176, 140)
    box_mail = (56, 100, 160)
    ground_shadow(draw, cell, footprint_width=0.92, y=0.94)
    _rect(draw, cell, -0.95, 0.68, 0.95, 0.88, grass, outline=False)
    poly(draw, cell, [(-0.12, 0.68), (0.12, 0.68), (0.18, 0.88), (-0.18, 0.88)], path, smooth=False, outline=False)
    # Chimney
    _rect(draw, cell, 0.28, -0.72, 0.46, -0.28, chimney)
    _rect(draw, cell, 0.26, -0.76, 0.48, -0.68, mix(chimney, INK, 0.15))
    # Body + roof
    _rect(draw, cell, -0.52, -0.08, 0.52, 0.68, wall)
    poly(draw, cell, [(-0.64, -0.08), (0.0, -0.62), (0.64, -0.08)], roof, smooth=False)
    poly(draw, cell, [(-0.64, -0.08), (0.64, -0.08)], roof_d, closed=False, smooth=False)
    # Attic window
    blob(draw, cell, (0.0, -0.28), 0.08, glass)
    # Ground windows
    for cx in (-0.3, 0.3):
        _rect(draw, cell, cx - 0.12, 0.08, cx + 0.12, 0.32, glass)
        poly(draw, cell, [(cx, 0.08), (cx, 0.32)], mix(glass, INK, 0.2), closed=False, smooth=False)
        poly(draw, cell, [(cx - 0.12, 0.2), (cx + 0.12, 0.2)], mix(glass, INK, 0.2), closed=False, smooth=False)
    # Door
    _rect(draw, cell, -0.12, 0.28, 0.12, 0.68, door)
    blob(draw, cell, (0.07, 0.5), 0.02, (220, 180, 64), outline=False)
    # Mailbox
    poly(draw, cell, [(0.68, 0.52), (0.68, 0.78)], (88, 88, 92), closed=False, smooth=False)
    _rect(draw, cell, 0.58, 0.42, 0.82, 0.54, box_mail)
    poly(draw, cell, [(0.58, 0.42), (0.7, 0.32), (0.82, 0.42)], mix(box_mail, WHITE, 0.15), smooth=False)


def recipe_church(draw, box):
    """Church: steeple with cross, arched door, stained-glass windows, CHURCH fascia."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = (236, 228, 214)
    wall_d = mix(wall, INK, 0.1)
    roof = (88, 108, 140)
    glass = (96, 140, 196)
    glass_r = (196, 72, 88)
    door = (120, 84, 56)
    gold = (212, 176, 64)
    ground_shadow(draw, cell, footprint_width=0.92, y=0.94)
    # Nave
    _rect(draw, cell, -0.55, -0.08, 0.55, 0.72, wall)
    poly(draw, cell, [(-0.62, -0.08), (0.0, -0.42), (0.62, -0.08)], roof, smooth=False)
    # Tower
    _rect(draw, cell, -0.18, -0.55, 0.18, -0.08, wall_d)
    poly(draw, cell, [(-0.22, -0.55), (0.0, -0.82), (0.22, -0.55)], roof, smooth=False)
    # Cross
    poly(draw, cell, [(0.0, -0.92), (0.0, -0.78)], gold, closed=False, smooth=False)
    poly(draw, cell, [(-0.06, -0.86), (0.06, -0.86)], gold, closed=False, smooth=False)
    # Tower window
    _rect(draw, cell, -0.08, -0.48, 0.08, -0.22, glass)
    # CHURCH fascia
    _rect(draw, cell, -0.32, 0.0, 0.32, 0.14, roof)
    _sign_text(draw, cell, "CHURCH", center=(0.0, 0.07), fill=WHITE, width_frac=0.4)
    # Arched stained-glass windows
    for cx, fill in ((-0.36, glass), (0.36, glass_r)):
        _rect(draw, cell, cx - 0.1, 0.28, cx + 0.1, 0.52, fill)
        blob(draw, cell, (cx, 0.28), (0.1, 0.1), fill)
        poly(draw, cell, [(cx, 0.2), (cx, 0.52)], mix(fill, WHITE, 0.35), closed=False, smooth=False)
    # Arched door
    poly(draw, cell, [(-0.12, 0.72), (-0.12, 0.38), (0.0, 0.26), (0.12, 0.38), (0.12, 0.72)], door, smooth=False)
    blob(draw, cell, (0.06, 0.52), 0.018, gold, outline=False)


def recipe_tower(draw, box):
    """Tower: tall stone shaft, battlements, slit windows, flag."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    stone = (168, 156, 140)
    stone_d = mix(stone, INK, 0.16)
    stone_l = mix(stone, WHITE, 0.18)
    slit = (56, 64, 80)
    flag = (196, 56, 64)
    grass = (88, 160, 88)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.94)
    _rect(draw, cell, -0.7, 0.72, 0.7, 0.88, grass, outline=False)
    # Base plinth
    _rect(draw, cell, -0.38, 0.62, 0.38, 0.76, stone_d)
    # Shaft (slightly taper)
    poly(draw, cell, [(-0.28, -0.42), (0.28, -0.42), (0.32, 0.62), (-0.32, 0.62)], stone, smooth=False)
    # Battlements
    _rect(draw, cell, -0.34, -0.52, 0.34, -0.4, stone_d)
    for x in (-0.32, -0.12, 0.08, 0.26):
        _rect(draw, cell, x, -0.62, x + 0.12, -0.5, stone_l)
    # Slit windows
    for y in (-0.22, 0.38):
        _rect(draw, cell, -0.04, y, 0.04, y + 0.14, slit)
    # TOWER fascia on the shaft
    _rect(draw, cell, -0.26, 0.02, 0.26, 0.2, mix(stone, INK, 0.28))
    _sign_text(draw, cell, "TOWER", center=(0.0, 0.11), fill=WHITE, width_frac=0.36)
    # Door
    poly(draw, cell, [(-0.1, 0.62), (-0.1, 0.42), (0.0, 0.32), (0.1, 0.42), (0.1, 0.62)], (92, 68, 48), smooth=False)
    # Flag
    poly(draw, cell, [(0.0, -0.88), (0.0, -0.6)], (72, 72, 76), closed=False, smooth=False)
    poly(draw, cell, [(0.0, -0.86), (0.22, -0.78), (0.0, -0.7)], flag, smooth=False)


def recipe_castle(draw, box):
    """Castle: twin turrets, crenellations, arched gate, CASTLE fascia."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    stone = (176, 168, 156)
    stone_d = mix(stone, INK, 0.16)
    stone_l = mix(stone, WHITE, 0.15)
    roof = (88, 72, 96)
    gate = (92, 64, 48)
    flag = (196, 56, 64)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)
    # Keep
    _rect(draw, cell, -0.42, -0.18, 0.42, 0.72, stone)
    # Crenels on keep
    for x in (-0.4, -0.2, 0.0, 0.2):
        _rect(draw, cell, x, -0.28, x + 0.12, -0.16, stone_l)
    _rect(draw, cell, -0.44, -0.18, 0.44, -0.1, stone_d)
    # Twin turrets
    for left, right in ((-0.78, -0.42), (0.42, 0.78)):
        _rect(draw, cell, left, -0.35, right, 0.72, stone_d)
        poly(draw, cell, [(left - 0.04, -0.35), ((left + right) / 2, -0.68), (right + 0.04, -0.35)], roof, smooth=False)
        mid = (left + right) / 2
        _rect(draw, cell, mid - 0.06, -0.12, mid + 0.06, 0.08, (56, 64, 80))
        poly(draw, cell, [(mid, -0.82), (mid, -0.66)], (72, 72, 76), closed=False, smooth=False)
        poly(draw, cell, [(mid, -0.8), (mid + 0.14, -0.74), (mid, -0.68)], flag, smooth=False)
    # CASTLE fascia
    _rect(draw, cell, -0.28, -0.02, 0.28, 0.14, stone_d)
    _sign_text(draw, cell, "CASTLE", center=(0.0, 0.06), fill=WHITE, width_frac=0.38)
    # Arched gate
    poly(draw, cell, [(-0.16, 0.72), (-0.16, 0.32), (0.0, 0.18), (0.16, 0.32), (0.16, 0.72)], gate, smooth=False)
    poly(draw, cell, [(0.0, 0.28), (0.0, 0.72)], mix(gate, INK, 0.2), closed=False, smooth=False)
    # Drawbridge hint
    _rect(draw, cell, -0.22, 0.72, 0.22, 0.82, mix(gate, WHITE, 0.12))


def recipe_factory(draw, box):
    """Factory: sawtooth roof, chimney smoke, FACTORY fascia, loading door."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = (148, 156, 164)
    wall_d = mix(wall, INK, 0.16)
    roof = (88, 96, 108)
    glass = (168, 204, 220)
    smoke = (196, 200, 204)
    chimney = (120, 88, 72)
    door = (72, 80, 96)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)
    # Chimney
    _rect(draw, cell, 0.42, -0.72, 0.58, -0.18, chimney)
    blob(draw, cell, (0.5, -0.8), (0.1, 0.07), smoke, outline=False)
    blob(draw, cell, (0.58, -0.88), (0.08, 0.06), mix(smoke, WHITE, 0.25), outline=False)
    # Sawtooth roof
    poly(
        draw,
        cell,
        [(-0.78, -0.18), (-0.52, -0.48), (-0.52, -0.18), (-0.26, -0.48), (-0.26, -0.18), (0.0, -0.48), (0.0, -0.18), (0.26, -0.48), (0.26, -0.18), (-0.78, -0.18)],
        roof,
        smooth=False,
    )
    # Body
    _rect(draw, cell, -0.78, -0.18, 0.62, 0.68, wall)
    # FACTORY fascia
    _rect(draw, cell, -0.48, -0.08, 0.28, 0.1, wall_d)
    _sign_text(draw, cell, "FACTORY", center=(-0.1, 0.01), fill=WHITE, width_frac=0.52)
    # Windows
    for cx in (-0.52, -0.22, 0.08, 0.38):
        _rect(draw, cell, cx - 0.1, 0.18, cx + 0.1, 0.38, glass)
    # Loading door
    _rect(draw, cell, 0.18, 0.38, 0.52, 0.68, door)
    for y in (0.46, 0.54, 0.62):
        poly(draw, cell, [(0.2, y), (0.5, y)], mix(door, WHITE, 0.2), closed=False, smooth=False)
    # Side pipe
    poly(draw, cell, [(-0.72, 0.22), (-0.88, 0.22), (-0.88, 0.55)], wall_d, closed=False, smooth=False)
    blob(draw, cell, (-0.88, 0.58), 0.05, wall_d, outline=False)


def recipe_stadium(draw, box):
    """Stadium: oval bowl, floodlights, pitch, STADIUM fascia."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    stand = (196, 72, 72)
    stand_d = mix(stand, INK, 0.18)
    seat = (220, 196, 64)
    pitch = (72, 156, 80)
    line = WHITE
    metal = (88, 96, 108)
    lamp = (240, 220, 120)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)
    # Outer bowl (raised so the STADIUM board sits clear below)
    blob(draw, cell, (0.0, -0.02), (0.78, 0.5), stand)
    blob(draw, cell, (0.0, 0.0), (0.58, 0.36), stand_d, outline=False)
    # Seat rows
    blob(draw, cell, (0.0, 0.02), (0.48, 0.28), seat, outline=False)
    # Pitch
    blob(draw, cell, (0.0, 0.04), (0.32, 0.18), pitch, outline=False)
    poly(draw, cell, [(0.0, -0.1), (0.0, 0.18)], line, closed=False, smooth=False)
    blob(draw, cell, (0.0, 0.04), 0.05, mix(pitch, WHITE, 0.15), outline=False)
    # STADIUM board at front
    _rect(draw, cell, -0.4, 0.52, 0.4, 0.72, stand_d)
    _sign_text(draw, cell, "STADIUM", center=(0.0, 0.62), fill=WHITE, width_frac=0.5)
    # Floodlights
    for x in (-0.82, 0.82):
        poly(draw, cell, [(x, 0.42), (x, -0.48)], metal, closed=False, smooth=False)
        _rect(draw, cell, x - 0.12, -0.58, x + 0.12, -0.46, metal)
        blob(draw, cell, (x, -0.52), 0.05, lamp, outline=False)


def recipe_cinema(draw, box):
    """Cinema: marquee lights, CINEMA fascia, ticket window, film reel."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = (48, 48, 64)
    marquee = (220, 56, 72)
    bulb = (255, 220, 96)
    glass = (168, 196, 216)
    door = (32, 32, 44)
    reel = (212, 212, 220)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)
    _rect(draw, cell, -0.72, -0.12, 0.72, 0.68, wall)
    # Marquee
    _rect(draw, cell, -0.78, -0.48, 0.78, -0.12, marquee)
    _sign_text(draw, cell, "CINEMA", center=(0.0, -0.3), fill=WHITE, width_frac=0.5)
    for x in (-0.68, -0.48, -0.28, -0.08, 0.12, 0.32, 0.52, 0.68):
        blob(draw, cell, (x, -0.16), 0.03, bulb, outline=False)
        blob(draw, cell, (x, -0.44), 0.03, bulb, outline=False)
    # Double doors
    _rect(draw, cell, -0.18, 0.18, 0.18, 0.68, door)
    poly(draw, cell, [(0.0, 0.18), (0.0, 0.68)], mix(door, WHITE, 0.25), closed=False, smooth=False)
    # Poster windows
    _rect(draw, cell, -0.62, 0.08, -0.28, 0.48, glass)
    _rect(draw, cell, 0.28, 0.08, 0.62, 0.48, glass)
    _rect(draw, cell, -0.56, 0.14, -0.34, 0.42, (196, 72, 88), outline=False)
    _rect(draw, cell, 0.34, 0.14, 0.56, 0.42, (72, 120, 196), outline=False)
    # Film reel + short strip on the roof
    blob(draw, cell, (0.58, -0.64), 0.16, reel)
    blob(draw, cell, (0.58, -0.64), 0.05, wall, outline=False)
    for dx, dy in ((0.09, 0.0), (-0.09, 0.0), (0.0, 0.09), (0.0, -0.09), (0.06, 0.06), (-0.06, 0.06)):
        blob(draw, cell, (0.58 + dx, -0.64 + dy), 0.022, wall, outline=False)
    _rect(draw, cell, 0.7, -0.7, 0.92, -0.52, reel)
    for y in (-0.68, -0.62, -0.56):
        blob(draw, cell, (0.74, y), 0.012, wall, outline=False)
        blob(draw, cell, (0.88, y), 0.012, wall, outline=False)


def recipe_theater(draw, box):
    """Theater: red curtains, gold marquee, THEATER fascia, ticket booth."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    wall = (88, 48, 56)
    gold = (212, 168, 64)
    curtain = (176, 40, 56)
    curtain_d = mix(curtain, INK, 0.2)
    glass = (196, 168, 120)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)
    _rect(draw, cell, -0.72, -0.08, 0.72, 0.7, wall)
    # Gold pediment
    poly(draw, cell, [(-0.78, -0.08), (0.0, -0.48), (0.78, -0.08)], gold, smooth=False)
    _rect(draw, cell, -0.42, -0.18, 0.42, 0.02, mix(gold, WHITE, 0.2))
    _sign_text(draw, cell, "THEATER", center=(0.0, -0.08), fill=wall, width_frac=0.5)
    # Curtain arch
    poly(draw, cell, [(-0.42, 0.7), (-0.42, 0.22), (0.0, 0.08), (0.42, 0.22), (0.42, 0.7)], curtain, smooth=False)
    # Curtain folds
    for x in (-0.28, -0.12, 0.12, 0.28):
        poly(draw, cell, [(x, 0.22), (x, 0.7)], curtain_d, closed=False, smooth=False)
    # Tie-backs
    blob(draw, cell, (-0.32, 0.42), 0.04, gold, outline=False)
    blob(draw, cell, (0.32, 0.42), 0.04, gold, outline=False)
    # Side ticket windows
    _rect(draw, cell, -0.66, 0.18, -0.48, 0.42, glass)
    _rect(draw, cell, 0.48, 0.18, 0.66, 0.42, glass)
    # Gold columns
    for x in (-0.5, 0.5):
        _rect(draw, cell, x - 0.04, 0.08, x + 0.04, 0.68, gold)


def _arch_poly(left, right, spring, peak, bottom):
    """Filled horseshoe: vertical sides plus a rounded crown."""
    mid = (left + right) / 2
    half = (right - left) / 2
    crown = []
    for i in range(9):
        t = i / 8
        ang = 3.14159265 * (1 - t)
        crown.append((mid + half * math.cos(ang), spring - (spring - peak) * math.sin(ang)))
    return [(left, bottom), (left, spring)] + crown + [(right, spring), (right, bottom)]


def recipe_zoo(draw, box):
    """Zoo entrance: brick arch, owl, ZOO plaque, barred gate, panda, snake, and front animals."""
    cell = Cell.from_box(box, tokens=_FillTokens())
    brick = (196, 112, 84)
    mortar = mix(brick, INK, 0.22)
    iron = (88, 80, 74)
    coping = (156, 148, 140)
    wood = (132, 84, 48)
    panda = (248, 248, 246)
    panda_ink = (36, 36, 40)
    blue = (88, 164, 220)
    blue_d = mix(blue, INK, 0.1)
    mane = (168, 88, 44)
    face = (248, 236, 220)
    cub = (220, 164, 64)
    croc = (80, 168, 68)
    snake = (72, 168, 72)
    owl = (132, 84, 48)
    ground_shadow(draw, cell, footprint_width=0.95, y=0.94)

    # Peeking panda, left of the arch
    blob(draw, cell, (-0.8, 0.0), (0.14, 0.13), panda)
    blob(draw, cell, (-0.9, -0.1), 0.05, panda_ink)
    blob(draw, cell, (-0.7, -0.1), 0.05, panda_ink)
    blob(draw, cell, (-0.85, -0.01), (0.045, 0.035), panda_ink, outline=False)
    blob(draw, cell, (-0.75, -0.01), (0.045, 0.035), panda_ink, outline=False)
    blob(draw, cell, (-0.85, -0.01), 0.012, WHITE, outline=False)
    blob(draw, cell, (-0.75, -0.01), 0.012, WHITE, outline=False)
    blob(draw, cell, (-0.8, 0.05), 0.018, panda_ink, outline=False)
    blob(draw, cell, (-0.88, 0.12), (0.05, 0.04), panda_ink, outline=False)
    blob(draw, cell, (-0.72, 0.12), (0.05, 0.04), panda_ink, outline=False)

    # Peeking snake: densely overlapped beads so head and body stay one piece
    snake_spine = [
        (0.8, 0.2),
        (0.88, 0.14),
        (0.82, 0.06),
        (0.74, -0.02),
        (0.76, -0.12),
        (0.84, -0.2),
        (0.82, -0.3),
        (0.82, -0.36),
    ]
    blob(draw, cell, (0.8, 0.2), (0.13, 0.08), snake, outline=False)
    beads = []
    for i in range(len(snake_spine) - 1):
        x0, y0 = snake_spine[i]
        x1, y1 = snake_spine[i + 1]
        for step in range(6):
            t = step / 6
            beads.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    beads.append(snake_spine[-1])
    for i, (sx, sy) in enumerate(beads):
        radius = 0.062 - i * 0.0004
        blob(draw, cell, (sx, sy), radius, snake, outline=False)
    # Head overlaps the neck
    blob(draw, cell, (0.82, -0.38), (0.09, 0.07), snake)
    blob(draw, cell, (0.79, -0.39), 0.013, INK, outline=False)
    blob(draw, cell, (0.855, -0.39), 0.013, INK, outline=False)
    poly(draw, cell, [(0.82, -0.33), (0.82, -0.25)], (220, 72, 72), closed=False, smooth=False)
    poly(draw, cell, [(0.82, -0.25), (0.78, -0.23)], (220, 72, 72), closed=False, smooth=False)
    poly(draw, cell, [(0.82, -0.25), (0.86, -0.23)], (220, 72, 72), closed=False, smooth=False)

    # Brick arch body, then white gate opening
    poly(draw, cell, _arch_poly(-0.62, 0.62, -0.22, -0.7, 0.62), brick, smooth=False)
    poly(draw, cell, _arch_poly(-0.36, 0.36, 0.02, -0.34, 0.62), WHITE, smooth=False)
    # Brick courses on the piers
    for y in (-0.08, 0.08, 0.24, 0.4, 0.54):
        poly(draw, cell, [(-0.6, y), (-0.38, y)], mortar, closed=False, smooth=False)
        poly(draw, cell, [(0.38, y), (0.6, y)], mortar, closed=False, smooth=False)
    for x in (-0.5, 0.5):
        poly(draw, cell, [(x, -0.16), (x, 0.6)], mortar, closed=False, smooth=False)

    # Grey coping band sitting on the brick crown
    outer, inner = [], []
    for i in range(17):
        t = i / 16
        ang = math.pi * (1 - t)
        outer.append((0.68 * math.cos(ang), -0.22 - 0.54 * math.sin(ang)))
        inner.append((0.60 * math.cos(ang), -0.22 - 0.46 * math.sin(ang)))
    poly(draw, cell, outer + inner[::-1], coping, smooth=False)
    # Spiral finials
    for cx, side in ((-0.72, -1), (0.72, 1)):
        blob(draw, cell, (cx, -0.5), 0.1, coping)
        spiral = []
        for i in range(18):
            a = i / 17 * 4.2
            r = 0.07 * (1 - i / 20)
            spiral.append((cx + side * r * math.cos(a), -0.5 + r * math.sin(a)))
        poly(draw, cell, spiral, mix(coping, INK, 0.35), closed=False, smooth=True)

    # Iron gate: arched frame, vertical bars, one rail
    poly(draw, cell, _arch_poly(-0.32, 0.32, 0.04, -0.3, 0.6), iron, closed=False, smooth=False)
    for x in (-0.24, -0.16, -0.08, 0.0, 0.08, 0.16, 0.24):
        top = -0.26 + abs(x) * 0.35
        poly(draw, cell, [(x, top), (x, 0.58)], iron, closed=False, smooth=False)
    poly(draw, cell, [(-0.3, 0.16), (0.3, 0.16)], iron, closed=False, smooth=False)
    poly(draw, cell, [(-0.32, 0.6), (0.32, 0.6)], iron, closed=False, smooth=False)

    # Wooden ZOO plaque
    _rect(draw, cell, -0.26, -0.58, 0.26, -0.36, wood)
    _sign_text(draw, cell, "ZOO", center=(0.0, -0.47), fill=WHITE, width_frac=0.3)

    # Owl sitting on the arch
    blob(draw, cell, (0.0, -0.8), (0.13, 0.12), owl)
    blob(draw, cell, (-0.09, -0.88), 0.04, owl, outline=False)
    blob(draw, cell, (0.09, -0.88), 0.04, owl, outline=False)
    blob(draw, cell, (0.0, -0.78), (0.085, 0.08), WHITE)
    blob(draw, cell, (-0.035, -0.8), 0.026, (240, 188, 56), outline=False)
    blob(draw, cell, (0.035, -0.8), 0.026, (240, 188, 56), outline=False)
    blob(draw, cell, (-0.035, -0.8), 0.011, INK, outline=False)
    blob(draw, cell, (0.035, -0.8), 0.011, INK, outline=False)
    poly(draw, cell, [(-0.018, -0.74), (0.0, -0.7), (0.018, -0.74)], (228, 132, 48), smooth=False)

    # Front row, overlapping the gate like the reference
    # Lion
    blob(draw, cell, (-0.64, 0.5), 0.2, mane)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        blob(draw, cell, (-0.64 + 0.16 * math.cos(rad), 0.5 + 0.16 * math.sin(rad)), 0.07, mane, outline=False)
    blob(draw, cell, (-0.64, 0.52), 0.11, face)
    blob(draw, cell, (-0.68, 0.5), 0.015, INK, outline=False)
    blob(draw, cell, (-0.6, 0.5), 0.015, INK, outline=False)
    blob(draw, cell, (-0.64, 0.56), 0.018, (220, 120, 110), outline=False)
    blob(draw, cell, (-0.72, 0.72), (0.07, 0.05), face, outline=False)
    blob(draw, cell, (-0.56, 0.72), (0.07, 0.05), face, outline=False)
    # Cub
    blob(draw, cell, (-0.34, 0.64), 0.1, cub)
    blob(draw, cell, (-0.4, 0.56), 0.03, cub, outline=False)
    blob(draw, cell, (-0.28, 0.56), 0.03, cub, outline=False)
    blob(draw, cell, (-0.37, 0.63), 0.013, INK, outline=False)
    blob(draw, cell, (-0.31, 0.63), 0.013, INK, outline=False)
    # Blue elephant
    blob(draw, cell, (0.02, 0.56), (0.15, 0.13), blue)
    blob(draw, cell, (-0.14, 0.54), (0.09, 0.11), blue_d)
    blob(draw, cell, (0.18, 0.54), (0.09, 0.11), blue_d)
    blob(draw, cell, (-0.04, 0.52), 0.015, INK, outline=False)
    blob(draw, cell, (0.06, 0.52), 0.015, INK, outline=False)
    poly(draw, cell, [(0.01, 0.62), (-0.02, 0.76), (0.08, 0.78)], blue, closed=False, smooth=True)
    blob(draw, cell, (-0.06, 0.72), (0.055, 0.045), blue, outline=False)
    blob(draw, cell, (0.1, 0.72), (0.055, 0.045), blue, outline=False)
    # Crocodile facing left, long snout and tail
    blob(draw, cell, (0.5, 0.62), (0.18, 0.09), croc)
    poly(draw, cell, [(0.34, 0.56), (0.18, 0.58), (0.18, 0.64), (0.34, 0.66)], croc, smooth=False)
    blob(draw, cell, (0.36, 0.55), 0.016, INK, outline=False)
    blob(draw, cell, (0.7, 0.66), (0.12, 0.03), mix(croc, INK, 0.06), outline=False)
    blob(draw, cell, (0.42, 0.7), (0.045, 0.028), croc, outline=False)
    blob(draw, cell, (0.56, 0.7), (0.045, 0.028), croc, outline=False)
    for sx in (0.42, 0.5, 0.58):
        poly(draw, cell, [(sx, 0.54), (sx + 0.02, 0.5), (sx + 0.04, 0.54)], mix(croc, INK, 0.12), smooth=False)
