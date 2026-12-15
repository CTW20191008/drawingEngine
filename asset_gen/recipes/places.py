"""Travel places: stay, eat/shop, and city sights."""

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
