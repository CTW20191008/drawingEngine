"""Everyday objects kids use: wash, get ready, and around the home."""

import math

from PIL import Image, ImageDraw, ImageFont

from ..colors import FILLS, INK, PANELS
from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, capsule_between, ground_shadow, poly, ring
from .shapes import _moon_crescent

WHITE = (255, 255, 255)


def recipe_toothbrush(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_toothbrush"]
    bristle = (252, 252, 254)
    groove = (168, 176, 186)
    paste = (168, 214, 236)
    paste_light = (220, 240, 248)
    ground_shadow(draw, cell, footprint_width=0.88, y=0.7)
    # One continuous red body so the head stays joined to the handle.
    poly(
        draw,
        cell,
        [
            (-0.8, 0.04),
            (-0.46, 0.0),
            (-0.28, 0.1),
            (0.08, 0.12),
            (0.46, 0.06),
            (0.7, 0.08),
            (0.8, 0.18),
            (0.72, 0.3),
            (0.4, 0.3),
            (0.04, 0.28),
            (-0.26, 0.24),
            (-0.46, 0.3),
            (-0.8, 0.28),
            (-0.86, 0.16),
        ],
        fill,
        smooth=True,
    )
    poly(
        draw,
        cell,
        [(-0.72, 0.1), (-0.3, 0.12), (0.16, 0.12), (0.56, 0.1)],
        mix(fill, WHITE, 0.18),
        closed=False,
        smooth=True,
        outline=False,
    )
    poly(
        draw,
        cell,
        [(-0.76, 0.06), (-0.4, 0.04), (-0.38, -0.34), (-0.74, -0.36)],
        bristle,
        smooth=False,
    )
    for x in (-0.68, -0.6, -0.52, -0.46):
        poly(draw, cell, [(x, 0.02), (x + 0.01, -0.32)], groove, closed=False, smooth=False, outline=False)
    poly(
        draw,
        cell,
        [
            (-0.78, -0.32),
            (-0.76, -0.42),
            (-0.68, -0.52),
            (-0.58, -0.58),
            (-0.48, -0.5),
            (-0.4, -0.46),
            (-0.34, -0.52),
            (-0.3, -0.44),
            (-0.32, -0.32),
            (-0.52, -0.28),
            (-0.72, -0.3),
        ],
        paste,
        smooth=True,
        samples_per_seg=6,
    )
    poly(
        draw,
        cell,
        [(-0.68, -0.42), (-0.58, -0.52), (-0.48, -0.44), (-0.38, -0.42), (-0.34, -0.46)],
        paste_light,
        closed=False,
        smooth=True,
        outline=False,
    )


def _soap_label(draw, cell):
    text = "SOAP"
    size = max(12, int(min(cell.w, cell.h) * 0.11))
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", size=size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    cx, cy = cell.map_point(0.0, -0.04)
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, fill=(255, 214, 196), font=font)


def _foam(draw, cell, spots):
    foam = (252, 252, 255)
    shade = (186, 220, 236)
    for x, y, r in spots:
        blob(draw, cell, (x, y), r, foam)
        blob(draw, cell, (x - r * 0.25, y - r * 0.2), r * 0.38, shade, outline=False)


def recipe_soap(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_soap"]
    ground_shadow(draw, cell, footprint_width=0.78, y=0.86)
    blob(draw, cell, (0.0, -0.04), (0.7, 0.42), fill)
    blob(draw, cell, (0.0, -0.04), (0.5, 0.26), mix(fill, (160, 64, 78), 0.16))
    blob(draw, cell, (-0.3, -0.14), (0.12, 0.07), mix(fill, WHITE, 0.28), outline=False)
    _soap_label(draw, cell)
    _foam(
        draw,
        cell,
        (
            (-0.34, -0.4, 0.12),
            (-0.14, -0.5, 0.14),
            (0.08, -0.5, 0.13),
            (0.28, -0.4, 0.12),
            (-0.48, 0.26, 0.13),
            (-0.26, 0.38, 0.15),
            (-0.02, 0.44, 0.16),
            (0.22, 0.38, 0.15),
            (0.44, 0.26, 0.13),
            (-0.12, 0.28, 0.1),
            (0.14, 0.3, 0.1),
        ),
    )


def recipe_towel(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_towel"]
    stripe = mix(fill, WHITE, 0.45)
    ground_shadow(draw, cell, footprint_width=0.62, y=0.86)
    poly(draw, cell, [(-0.42, -0.58), (0.42, -0.58), (0.46, 0.62), (-0.46, 0.62)], fill, smooth=False)
    poly(draw, cell, [(-0.42, -0.28), (0.42, -0.28), (0.43, -0.12), (-0.43, -0.12)], stripe, smooth=False, outline=False)
    poly(draw, cell, [(-0.42, 0.18), (0.44, 0.18), (0.45, 0.34), (-0.44, 0.34)], stripe, smooth=False, outline=False)
    poly(draw, cell, [(-0.42, -0.58), (0.42, -0.58), (0.42, -0.46), (-0.42, -0.46)], mix(fill, INK, 0.16), smooth=False, outline=False)


def recipe_comb(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_comb"]
    ground_shadow(draw, cell, footprint_width=0.72, y=0.78)
    poly(draw, cell, [(-0.66, -0.42), (0.66, -0.42), (0.66, -0.22), (-0.66, -0.22)], fill, smooth=False)
    for i in range(11):
        x = -0.6 + i * 0.11
        poly(
            draw,
            cell,
            [(x, -0.24), (x + 0.045, -0.24), (x + 0.04, 0.58), (x + 0.005, 0.58)],
            fill,
            smooth=False,
            outline=False,
        )
    poly(draw, cell, [(-0.66, -0.42), (0.66, -0.42), (0.66, -0.22), (-0.66, -0.22)], fill, smooth=False)
    blob(draw, cell, (-0.28, -0.32), (0.18, 0.05), mix(fill, WHITE, 0.32), outline=False)


def recipe_glasses(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_glasses"]
    lens = mix(PANELS["item_glasses"], WHITE, 0.35)
    ground_shadow(draw, cell, footprint_width=0.72, y=0.62)
    ring(draw, cell, (-0.32, -0.02), 0.28, 0.18, fill, lens)
    ring(draw, cell, (0.32, -0.02), 0.28, 0.18, fill, lens)
    capsule_between(draw, cell, (-0.06, -0.02), (0.06, -0.02), 0.045, fill)
    capsule_between(draw, cell, (-0.58, -0.08), (-0.72, 0.18), 0.04, fill)
    capsule_between(draw, cell, (0.58, -0.08), (0.72, 0.18), 0.04, fill)


def recipe_watch(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_watch"]
    face = mix(WHITE, fill, 0.08)
    ground_shadow(draw, cell, footprint_width=0.42, y=0.88)
    poly(draw, cell, [(-0.16, -0.78), (0.16, -0.78), (0.18, -0.28), (-0.18, -0.28)], mix(fill, INK, 0.18), smooth=False)
    poly(draw, cell, [(-0.18, 0.28), (0.18, 0.28), (0.16, 0.78), (-0.16, 0.78)], mix(fill, INK, 0.18), smooth=False)
    ring(draw, cell, (0.0, 0.0), 0.4, 0.3, fill, face)
    poly(draw, cell, [(0.0, 0.0), (0.0, -0.18)], INK, closed=False, smooth=False)
    poly(draw, cell, [(0.0, 0.0), (0.16, 0.06)], INK, closed=False, smooth=False)
    blob(draw, cell, (0.0, 0.0), 0.035, INK, outline=False)
    blob(draw, cell, (0.4, 0.0), 0.06, mix(fill, INK, 0.2))


def recipe_key(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_key"]
    ground_shadow(draw, cell, footprint_width=0.62, y=0.78)
    ring(draw, cell, (-0.38, -0.08), 0.26, 0.12, fill, PANELS["item_key"])
    capsule_between(draw, cell, (-0.14, -0.08), (0.58, -0.08), 0.08, fill)
    poly(draw, cell, [(0.28, -0.08), (0.28, 0.22), (0.4, 0.22), (0.4, -0.08)], fill, smooth=False)
    poly(draw, cell, [(0.46, -0.08), (0.46, 0.16), (0.58, 0.16), (0.58, -0.08)], fill, smooth=False)


def recipe_umbrella(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_umbrella"]
    ground_shadow(draw, cell, footprint_width=0.7, y=0.88)
    poly(
        draw,
        cell,
        [(-0.62, 0.02), (-0.42, -0.28), (-0.18, -0.46), (0.0, -0.52), (0.18, -0.46), (0.42, -0.28), (0.62, 0.02), (0.4, -0.06), (0.2, 0.02), (0.0, -0.06), (-0.2, 0.02), (-0.4, -0.06)],
        fill,
        smooth=True,
    )
    capsule_between(draw, cell, (0.0, -0.5), (0.0, 0.52), 0.035, mix(fill, INK, 0.35))
    capsule_between(draw, cell, (0.0, 0.52), (0.16, 0.62), 0.035, mix(fill, INK, 0.35))
    blob(draw, cell, (-0.18, -0.22), (0.1, 0.08), mix(fill, WHITE, 0.35), outline=False)


def recipe_clock(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_clock"]
    face = mix(WHITE, fill, 0.06)
    ground_shadow(draw, cell, footprint_width=0.62, y=0.86)
    ring(draw, cell, (0.0, -0.02), 0.56, 0.44, fill, face)
    for dx, dy in ((0.0, -0.34), (0.34, 0.0), (0.0, 0.3), (-0.34, -0.02)):
        blob(draw, cell, (dx, dy - 0.02), 0.035, mix(fill, INK, 0.25), outline=False)
    poly(draw, cell, [(0.0, -0.02), (0.0, -0.26)], INK, closed=False, smooth=False)
    poly(draw, cell, [(0.0, -0.02), (0.22, 0.08)], INK, closed=False, smooth=False)
    blob(draw, cell, (0.0, -0.02), 0.04, INK, outline=False)


def recipe_phone(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_phone"]
    screen = mix(PANELS["item_phone"], WHITE, 0.2)
    ground_shadow(draw, cell, footprint_width=0.46, y=0.88)
    poly(draw, cell, [(-0.28, -0.62), (0.28, -0.62), (0.28, 0.62), (-0.28, 0.62)], fill, smooth=False)
    poly(draw, cell, [(-0.2, -0.46), (0.2, -0.46), (0.2, 0.4), (-0.2, 0.4)], screen, smooth=False, outline=False)
    capsule_between(draw, cell, (-0.08, -0.54), (0.08, -0.54), 0.025, mix(fill, INK, 0.3))
    blob(draw, cell, (0.0, 0.52), 0.05, mix(fill, WHITE, 0.25))


def _pillow_star(cx, cy, outer):
    coords = []
    for i in range(10):
        radius = outer if i % 2 == 0 else outer * 0.42
        angle = -math.pi / 2 + i * math.pi / 5
        coords.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return coords


def _pillow_moon(cx, cy, scale=0.38):
    # Shape-card crescent opens right; mirror it so the horns face left.
    return [(cx - x * scale, cy + y * scale) for x, y in _moon_crescent()]


def recipe_pillow(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_pillow"]
    moon = (252, 214, 64)
    ground_shadow(draw, cell, footprint_width=0.82, y=0.8)
    # Rectangular pillow with a tuft at each corner, matching the reference.
    poly(
        draw,
        cell,
        [
            (-0.7, -0.48),
            (-0.6, -0.38),
            (-0.48, -0.44),
            (0.48, -0.44),
            (0.6, -0.38),
            (0.7, -0.48),
            (0.64, -0.32),
            (0.7, 0.0),
            (0.64, 0.32),
            (0.7, 0.48),
            (0.6, 0.38),
            (0.48, 0.44),
            (-0.48, 0.44),
            (-0.6, 0.38),
            (-0.7, 0.48),
            (-0.64, 0.32),
            (-0.7, 0.0),
            (-0.64, -0.32),
        ],
        fill,
        smooth=False,
    )
    poly(draw, cell, _pillow_moon(0.3, -0.02, scale=0.42), moon, smooth=False, outline=False)
    for x, y, size in (
        (-0.34, -0.18, 0.07),
        (-0.08, -0.26, 0.052),
        (-0.4, 0.08, 0.048),
        (-0.12, 0.16, 0.058),
        (0.02, -0.04, 0.042),
        (-0.24, 0.2, 0.038),
    ):
        poly(draw, cell, _pillow_star(x, y, size), WHITE, smooth=False, outline=False)
    for x, y, r in (
        (-0.22, -0.06, 0.016),
        (-0.48, -0.12, 0.014),
        (0.02, 0.2, 0.014),
        (0.18, 0.14, 0.012),
        (-0.28, 0.22, 0.013),
        (0.42, -0.2, 0.012),
        (-0.02, -0.16, 0.012),
        (0.16, 0.02, 0.011),
    ):
        blob(draw, cell, (x, y), r, WHITE, outline=False)


def recipe_mirror(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_mirror"]
    glass = (186, 214, 228)
    ground_shadow(draw, cell, footprint_width=0.5, y=0.88)
    blob(draw, cell, (0.0, -0.16), (0.4, 0.5), fill)
    blob(draw, cell, (0.0, -0.16), (0.3, 0.4), glass)
    blob(draw, cell, (-0.1, -0.3), (0.08, 0.14), mix(glass, WHITE, 0.45), outline=False)
    capsule_between(draw, cell, (0.0, 0.32), (0.0, 0.7), 0.06, fill)
    poly(draw, cell, [(-0.16, 0.68), (0.16, 0.68), (0.16, 0.78), (-0.16, 0.78)], fill, smooth=False)


def _brush_bar(draw, cell, p0, p1, thickness, fill):
    """Round-capped bar. Diagonal capsules currently pinch into pointed ends."""
    x0, y0 = cell.map_point(p0[0], p0[1])
    x1, y1 = cell.map_point(p1[0], p1[1])
    width = max(3, int(round(cell.map_radius(thickness))))
    stroke = cell.stroke_width()
    edge = mix(fill, INK, 0.45)
    outer = width + stroke * 2
    draw.line([(x0, y0), (x1, y1)], fill=edge, width=outer)
    radius = outer / 2
    for x, y in ((x0, y0), (x1, y1)):
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=edge)
    draw.line([(x0, y0), (x1, y1)], fill=fill, width=width)
    radius = width / 2
    for x, y in ((x0, y0), (x1, y1)):
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=fill)


def recipe_electric_toothbrush(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_electric_toothbrush"]
    blue = (119, 178, 201)
    white = (248, 246, 242)
    panel = (156, 206, 222)
    bristle = (232, 206, 168)
    bristle_dark = (196, 154, 118)
    base = (-0.62, 0.66)
    tip = (0.5, -0.58)
    dx, dy = tip[0] - base[0], tip[1] - base[1]
    span = math.hypot(dx, dy) or 1.0
    ux, uy = dx / span, dy / span
    px, py = -uy, ux

    def at(t, side=0.0):
        return (base[0] + dx * t + px * side, base[1] + dy * t + py * side)

    ground_shadow(draw, cell, footprint_width=0.86, y=0.86)
    # Same-width parts overlap so the cap, collar, neck, and head stay joined.
    _brush_bar(draw, cell, at(-0.02), at(0.16), 0.24, blue)
    _brush_bar(draw, cell, at(0.1), at(0.5), 0.24, fill)
    _brush_bar(draw, cell, at(0.54), at(0.9), 0.1, white)
    head = at(0.94)
    blob(draw, cell, head, 0.17, white)
    poly(
        draw,
        cell,
        [at(0.42, 0.12), at(0.6, 0.12), at(0.6, -0.12), at(0.42, -0.12)],
        white,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [at(0.47, 0.125), at(0.54, 0.125), at(0.54, -0.125), at(0.47, -0.125)],
        blue,
        smooth=False,
    )
    blob(draw, cell, at(0.74), 0.024, blue)
    for row in range(-2, 3):
        for col in range(-2, 3):
            if row * row + col * col > 5:
                continue
            cx = head[0] + ux * col * 0.048 + px * row * 0.048
            cy = head[1] + uy * col * 0.048 + py * row * 0.048
            blob(draw, cell, (cx, cy), 0.02, bristle if (row + col) % 2 == 0 else bristle_dark, outline=False)
    ring(draw, cell, at(0.35), 0.046, 0.022, blue, mix(blue, WHITE, 0.45))
    _brush_bar(draw, cell, at(0.18), at(0.28), 0.085, panel)
    blob(draw, cell, at(0.13, 0.04), 0.016, mix(fill, INK, 0.35))
    blob(draw, cell, at(0.13, -0.04), 0.016, mix(fill, INK, 0.35))


def recipe_tooth_cup(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_tooth_cup"]
    water = mix(fill, WHITE, 0.45)
    brush = (56, 148, 188)
    ground_shadow(draw, cell, footprint_width=0.58, y=0.86)
    poly(draw, cell, [(-0.34, -0.18), (0.34, -0.18), (0.28, 0.58), (-0.28, 0.58)], fill, smooth=False)
    blob(draw, cell, (0.0, -0.18), (0.36, 0.1), mix(fill, WHITE, 0.25))
    blob(draw, cell, (0.0, 0.02), (0.22, 0.08), water, outline=False)
    capsule_between(draw, cell, (0.08, 0.18), (0.16, -0.52), 0.07, brush)
    poly(draw, cell, [(0.02, -0.52), (0.3, -0.58), (0.28, -0.7), (0.0, -0.64)], mix(brush, WHITE, 0.15), smooth=False)


def recipe_toothpaste(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_toothpaste"]
    cap = (232, 232, 236)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.72)
    poly(draw, cell, [(-0.62, -0.16), (0.28, -0.22), (0.34, 0.22), (-0.58, 0.28)], fill, smooth=False)
    poly(draw, cell, [(0.28, -0.22), (0.5, -0.18), (0.54, 0.16), (0.34, 0.22)], mix(fill, INK, 0.12), smooth=False)
    poly(draw, cell, [(0.5, -0.12), (0.68, -0.1), (0.68, 0.1), (0.54, 0.1)], cap, smooth=False)
    blob(draw, cell, (-0.22, -0.02), (0.16, 0.08), mix(fill, WHITE, 0.35), outline=False)
    poly(draw, cell, [(-0.4, 0.02), (0.08, -0.02)], mix(WHITE, fill, 0.2), closed=False, smooth=False)


def _px_box(cell, left, top, right, bottom):
    x0, y0 = cell.map_point(left, top)
    x1, y1 = cell.map_point(right, bottom)
    return [x0, y0, x1, y1]


def _shampoo_label(draw, cell):
    image = getattr(draw, "_image", None)
    if image is None:
        return
    top = cell.map_point(0.0, -0.22)[1]
    bottom = cell.map_point(0.0, 0.52)[1]
    size = max(18, int((bottom - top) * 0.22))
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", size=size)
    text = "SHAMPOO"
    bbox = font.getbbox(text)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = 6
    tile = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((pad - bbox[0], pad - bbox[1]), text, fill=(24, 42, 88, 255), font=font)
    rotated = tile.rotate(-90, expand=True, resample=Image.Resampling.BICUBIC)
    cx, cy = cell.map_point(0.0, 0.16)
    image.paste(rotated, (int(cx - rotated.width / 2), int(cy - rotated.height / 2)), rotated)


def recipe_shampoo(draw, box):
    cell = Cell.from_box(box)
    bottle = (246, 247, 250)
    collar = (214, 218, 226)
    ridge = (154, 162, 174)
    gold = (228, 176, 48)
    label = FILLS["item_shampoo"]
    stroke = cell.stroke_width()
    ground_shadow(draw, cell, footprint_width=0.56, y=0.9)
    # Tall white pump bottle with gold head, matching the reference.
    draw.rounded_rectangle(_px_box(cell, -0.36, -0.42, 0.36, 0.74), radius=cell.map_radius(0.12), fill=bottle, outline=None)
    blob(draw, cell, (-0.18, 0.06), (0.045, 0.28), (255, 255, 255), outline=False)
    draw.rounded_rectangle(_px_box(cell, -0.36, -0.42, 0.36, 0.74), radius=cell.map_radius(0.12), outline=INK, width=stroke)
    draw.rounded_rectangle(_px_box(cell, -0.2, -0.26, 0.2, 0.56), radius=cell.map_radius(0.07), fill=label, outline=mix(label, INK, 0.18), width=max(2, stroke - 1))
    _shampoo_label(draw, cell)
    draw.rounded_rectangle(_px_box(cell, -0.15, -0.58, 0.15, -0.4), radius=cell.map_radius(0.03), fill=collar, outline=INK, width=stroke)
    for x in (-0.1, -0.05, 0.0, 0.05, 0.1):
        poly(draw, cell, [(x, -0.56), (x, -0.42)], ridge, closed=False, smooth=False)
    draw.rounded_rectangle(_px_box(cell, -0.075, -0.74, 0.075, -0.56), radius=cell.map_radius(0.025), fill=gold, outline=INK, width=stroke)
    draw.rounded_rectangle(_px_box(cell, -0.13, -0.86, 0.11, -0.7), radius=cell.map_radius(0.03), fill=gold, outline=INK, width=stroke)
    poly(draw, cell, [(0.09, -0.84), (0.4, -0.8), (0.42, -0.7), (0.11, -0.72)], gold, smooth=False)


def _body_wash_label(draw, cell):
    size = max(15, int(min(cell.w, cell.h) * 0.088))
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", size=size)
    for text, y in (("BODY", 0.02), ("WASH", 0.24)):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        cx, cy = cell.map_point(0.0, y)
        draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, fill=WHITE, font=font)


def recipe_body_wash(draw, box):
    cell = Cell.from_box(box)
    bottle = (214, 236, 248)
    foam = FILLS["item_body_wash"]
    foam_deep = mix(foam, INK, 0.14)
    pump = (188, 196, 206)
    collar = (168, 176, 188)
    ridge = (154, 162, 174)
    stroke = cell.stroke_width()
    ground_shadow(draw, cell, footprint_width=0.6, y=0.9)
    # Light blue pump bottle with a foam cloud, matching the reference.
    poly(
        draw,
        cell,
        [(-0.26, -0.4), (0.26, -0.4), (0.48, -0.18), (0.5, 0.6), (0.34, 0.78), (-0.34, 0.78), (-0.5, 0.6), (-0.48, -0.18)],
        bottle,
        smooth=False,
    )
    blob(draw, cell, (-0.2, 0.1), (0.05, 0.28), (255, 255, 255), outline=False)
    for x, y, rx, ry, deep in (
        (-0.2, -0.14, 0.23, 0.16, False),
        (0.2, -0.12, 0.23, 0.16, False),
        (-0.28, 0.1, 0.23, 0.18, False),
        (0.28, 0.12, 0.23, 0.18, True),
        (0.0, -0.02, 0.32, 0.2, False),
        (-0.16, 0.3, 0.22, 0.16, True),
        (0.16, 0.32, 0.21, 0.16, True),
        (0.0, 0.16, 0.3, 0.18, False),
        (0.0, 0.44, 0.16, 0.11, True),
    ):
        blob(draw, cell, (x, y), (rx, ry), foam_deep if deep else foam)
    _body_wash_label(draw, cell)
    blob(draw, cell, (-0.22, -0.2), 0.075, WHITE)
    blob(draw, cell, (-0.08, -0.24), 0.06, WHITE)
    blob(draw, cell, (0.22, 0.36), 0.055, WHITE)
    draw.rounded_rectangle(_px_box(cell, -0.16, -0.56, 0.16, -0.38), radius=cell.map_radius(0.03), fill=collar, outline=INK, width=stroke)
    for x in (-0.1, -0.05, 0.0, 0.05, 0.1):
        poly(draw, cell, [(x, -0.54), (x, -0.4)], ridge, closed=False, smooth=False)
    draw.rounded_rectangle(_px_box(cell, -0.055, -0.76, 0.055, -0.52), radius=cell.map_radius(0.02), fill=pump, outline=INK, width=stroke)
    draw.rounded_rectangle(_px_box(cell, -0.13, -0.88, 0.12, -0.7), radius=cell.map_radius(0.03), fill=pump, outline=INK, width=stroke)
    draw.rounded_rectangle(_px_box(cell, -0.44, -0.84, -0.1, -0.74), radius=cell.map_radius(0.02), fill=pump, outline=INK, width=stroke)


def _face_wash_label(draw, cell):
    size = max(13, int(min(cell.w, cell.h) * 0.07))
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", size=size)
    ink = (48, 84, 36)
    for text, y in (("face", -0.16), ("wash", 0.02)):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        cx, cy = cell.map_point(0.0, y)
        draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, fill=ink, font=font)


def recipe_face_wash(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_face_wash"]
    cap = (214, 216, 220)
    label = (156, 196, 72)
    stroke = cell.stroke_width()
    ground_shadow(draw, cell, footprint_width=0.52, y=0.9)
    # Standing squeeze tube: sealed top, white cap at the bottom.
    poly(
        draw,
        cell,
        [(-0.4, -0.74), (0.4, -0.74), (0.3, 0.5), (-0.3, 0.5)],
        fill,
        smooth=False,
    )
    poly(draw, cell, [(-0.4, -0.74), (0.4, -0.74), (0.38, -0.6), (-0.38, -0.6)], mix(fill, INK, 0.12), smooth=False, outline=False)
    blob(draw, cell, (-0.14, -0.3), (0.05, 0.2), mix(fill, WHITE, 0.28), outline=False)
    blob(draw, cell, (0.0, -0.08), 0.28, label)
    _face_wash_label(draw, cell)
    blob(draw, cell, (-0.24, 0.16), 0.035, mix(WHITE, fill, 0.15), outline=False)
    blob(draw, cell, (0.26, -0.3), 0.03, mix(WHITE, fill, 0.2), outline=False)
    draw.rounded_rectangle(_px_box(cell, -0.24, 0.42, 0.24, 0.78), radius=cell.map_radius(0.05), fill=cap, outline=INK, width=stroke)
    draw.rounded_rectangle(_px_box(cell, -0.22, 0.66, 0.22, 0.76), radius=cell.map_radius(0.03), fill=mix(cap, INK, 0.08), outline=None)


def recipe_bath_towel(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_bath_towel"]
    stripe = mix(fill, WHITE, 0.4)
    ground_shadow(draw, cell, footprint_width=0.74, y=0.82)
    poly(draw, cell, [(-0.58, -0.42), (0.58, -0.42), (0.62, 0.42), (-0.62, 0.42)], fill, smooth=False)
    poly(draw, cell, [(-0.58, -0.12), (0.6, -0.12), (0.6, 0.04), (-0.6, 0.04)], stripe, smooth=False, outline=False)
    poly(draw, cell, [(-0.6, 0.16), (0.61, 0.16), (0.62, 0.3), (-0.61, 0.3)], stripe, smooth=False, outline=False)
    poly(draw, cell, [(-0.5, -0.42), (0.5, -0.42), (0.5, -0.28), (-0.5, -0.28)], mix(fill, INK, 0.12), smooth=False, outline=False)


def recipe_shower_cap(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_shower_cap"]
    ground_shadow(draw, cell, footprint_width=0.7, y=0.78)
    blob(draw, cell, (0.0, -0.08), (0.58, 0.42), fill)
    blob(draw, cell, (0.0, 0.28), (0.62, 0.16), mix(fill, INK, 0.12))
    blob(draw, cell, (-0.16, -0.18), (0.14, 0.1), mix(fill, WHITE, 0.35), outline=False)
    for x in (-0.36, -0.12, 0.12, 0.36):
        blob(draw, cell, (x, 0.3), 0.045, mix(fill, WHITE, 0.2), outline=False)


def recipe_face_towel(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_face_towel"]
    ground_shadow(draw, cell, footprint_width=0.58, y=0.78)
    poly(draw, cell, [(-0.42, -0.36), (0.42, -0.36), (0.42, 0.36), (-0.42, 0.36)], fill, smooth=False)
    poly(draw, cell, [(-0.42, -0.08), (0.42, -0.08), (0.42, 0.06), (-0.42, 0.06)], mix(fill, WHITE, 0.4), smooth=False, outline=False)
    blob(draw, cell, (-0.14, -0.16), (0.12, 0.08), mix(fill, WHITE, 0.28), outline=False)


def recipe_hair_clip(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_hair_clip"]
    ground_shadow(draw, cell, footprint_width=0.66, y=0.72)
    # Snap clip: two jaws meeting at a round hinge.
    poly(draw, cell, [(-0.18, -0.28), (0.58, -0.16), (0.54, 0.02), (-0.16, -0.06)], fill, smooth=False)
    poly(draw, cell, [(-0.16, 0.08), (0.54, 0.0), (0.58, 0.18), (-0.18, 0.3)], mix(fill, INK, 0.08), smooth=False)
    blob(draw, cell, (-0.34, 0.0), 0.16, fill)
    blob(draw, cell, (-0.34, 0.0), 0.06, mix(fill, WHITE, 0.3), outline=False)
    for x in (0.02, 0.2, 0.38):
        poly(draw, cell, [(x, -0.04), (x + 0.04, 0.08)], mix(fill, INK, 0.28), closed=False, smooth=False)


def recipe_hair_tie(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_hair_tie"]
    ground_shadow(draw, cell, footprint_width=0.62, y=0.78)
    ring(draw, cell, (0.0, -0.02), 0.5, 0.32, fill, PANELS["item_hair_tie"])
    blob(draw, cell, (-0.16, -0.28), (0.1, 0.06), mix(fill, WHITE, 0.35), outline=False)


def recipe_hair_accessory(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_hair_accessory"]
    ground_shadow(draw, cell, footprint_width=0.62, y=0.72)
    blob(draw, cell, (-0.28, -0.06), (0.3, 0.22), fill)
    blob(draw, cell, (0.28, -0.06), (0.3, 0.22), fill)
    blob(draw, cell, (0.0, -0.02), 0.12, mix(fill, INK, 0.12))
    poly(draw, cell, [(-0.08, 0.08), (-0.16, 0.48), (0.0, 0.28)], fill, smooth=False)
    poly(draw, cell, [(0.08, 0.08), (0.16, 0.48), (0.0, 0.28)], fill, smooth=False)
    blob(draw, cell, (-0.3, -0.12), (0.1, 0.06), mix(fill, WHITE, 0.35), outline=False)


def recipe_television(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_television"]
    screen = (126, 176, 204)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.86)
    poly(draw, cell, [(-0.62, -0.42), (0.62, -0.42), (0.62, 0.28), (-0.62, 0.28)], fill, smooth=False)
    poly(draw, cell, [(-0.5, -0.3), (0.5, -0.3), (0.5, 0.16), (-0.5, 0.16)], screen, smooth=False, outline=False)
    blob(draw, cell, (-0.22, -0.12), (0.12, 0.06), mix(screen, WHITE, 0.35), outline=False)
    poly(draw, cell, [(-0.08, 0.28), (0.08, 0.28), (0.08, 0.46), (-0.08, 0.46)], mix(fill, INK, 0.1), smooth=False)
    poly(draw, cell, [(-0.28, 0.46), (0.28, 0.46), (0.28, 0.56), (-0.28, 0.56)], fill, smooth=False)


def recipe_remote(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_remote"]
    ground_shadow(draw, cell, footprint_width=0.42, y=0.88)
    draw.rounded_rectangle(_px_box(cell, -0.22, -0.7, 0.22, 0.7), radius=cell.map_radius(0.1), fill=fill, outline=INK, width=cell.stroke_width())
    blob(draw, cell, (0.0, -0.46), 0.07, (196, 64, 64))
    for y in (-0.18, 0.02, 0.22):
        for x in (-0.08, 0.08):
            blob(draw, cell, (x, y), 0.045, (214, 216, 222))
    blob(draw, cell, (0.0, 0.46), (0.08, 0.05), (88, 148, 96))


def recipe_blanket(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_blanket"]
    stripe = mix(fill, WHITE, 0.35)
    ground_shadow(draw, cell, footprint_width=0.74, y=0.78)
    poly(draw, cell, [(-0.62, -0.28), (0.5, -0.36), (0.62, 0.28), (-0.5, 0.36)], fill, smooth=False)
    poly(draw, cell, [(-0.5, -0.08), (0.54, -0.16), (0.56, -0.02), (-0.48, 0.06)], stripe, smooth=False, outline=False)
    poly(draw, cell, [(-0.46, 0.12), (0.58, 0.04), (0.6, 0.18), (-0.44, 0.26)], stripe, smooth=False, outline=False)
    poly(draw, cell, [(-0.62, -0.28), (-0.34, -0.32), (-0.22, 0.34), (-0.5, 0.36)], mix(fill, INK, 0.12), smooth=False)


def recipe_pajamas(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_pajamas"]
    ground_shadow(draw, cell, footprint_width=0.7, y=0.88)
    poly(draw, cell, [(-0.28, -0.18), (0.28, -0.18), (0.34, 0.22), (-0.34, 0.22)], fill, smooth=False)
    poly(draw, cell, [(-0.28, -0.18), (-0.52, -0.02), (-0.42, 0.16), (-0.22, 0.02)], fill, smooth=False)
    poly(draw, cell, [(0.28, -0.18), (0.52, -0.02), (0.42, 0.16), (0.22, 0.02)], fill, smooth=False)
    poly(draw, cell, [(-0.16, -0.18), (-0.1, -0.34), (0.1, -0.34), (0.16, -0.18)], mix(fill, WHITE, 0.18), smooth=False)
    poly(draw, cell, [(-0.3, 0.22), (-0.06, 0.22), (-0.1, 0.7), (-0.32, 0.7)], mix(fill, INK, 0.08), smooth=False)
    poly(draw, cell, [(0.06, 0.22), (0.3, 0.22), (0.32, 0.7), (0.1, 0.7)], mix(fill, INK, 0.08), smooth=False)
    blob(draw, cell, (-0.1, -0.02), (0.08, 0.1), mix(fill, WHITE, 0.28), outline=False)


def recipe_slipper(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_slipper"]
    ground_shadow(draw, cell, footprint_width=0.74, y=0.78)
    blob(draw, cell, (0.06, 0.16), (0.58, 0.22), fill)
    blob(draw, cell, (-0.18, -0.02), (0.32, 0.24), mix(fill, WHITE, 0.12))
    poly(draw, cell, [(-0.42, 0.22), (0.56, 0.28), (0.52, 0.4), (-0.46, 0.34)], mix(fill, INK, 0.16), smooth=False)
    blob(draw, cell, (-0.22, -0.08), (0.1, 0.06), mix(fill, WHITE, 0.3), outline=False)


def recipe_hairbrush(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_hairbrush"]
    pad = mix(fill, INK, 0.18)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.78)
    capsule_between(draw, cell, (-0.08, 0.08), (-0.08, 0.66), 0.14, fill)
    blob(draw, cell, (0.08, -0.18), (0.42, 0.34), fill)
    blob(draw, cell, (0.08, -0.18), (0.3, 0.24), pad)
    for x, y in ((-0.08, -0.28), (0.08, -0.32), (0.24, -0.26), (-0.02, -0.12), (0.16, -0.14), (0.0, 0.02), (0.2, 0.0)):
        blob(draw, cell, (x, y), 0.028, (244, 232, 210), outline=False)


def recipe_tissue(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_tissue"]
    paper = (248, 248, 250)
    ground_shadow(draw, cell, footprint_width=0.68, y=0.84)
    poly(draw, cell, [(-0.5, -0.08), (0.5, -0.08), (0.46, 0.52), (-0.46, 0.52)], fill, smooth=False)
    poly(draw, cell, [(-0.22, -0.08), (0.22, -0.08), (0.16, -0.42), (-0.16, -0.42)], paper, smooth=False)
    poly(draw, cell, [(-0.08, -0.42), (0.02, -0.62), (0.18, -0.4)], paper, smooth=False)
    blob(draw, cell, (-0.22, 0.16), (0.12, 0.08), mix(fill, WHITE, 0.28), outline=False)


def recipe_lotion(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_lotion"]
    pump = (236, 238, 242)
    ground_shadow(draw, cell, footprint_width=0.48, y=0.88)
    draw.rounded_rectangle(_px_box(cell, -0.28, -0.22, 0.28, 0.66), radius=cell.map_radius(0.1), fill=fill, outline=INK, width=cell.stroke_width())
    blob(draw, cell, (-0.1, 0.16), (0.06, 0.2), mix(fill, WHITE, 0.3), outline=False)
    draw.rounded_rectangle(_px_box(cell, -0.1, -0.4, 0.1, -0.2), radius=cell.map_radius(0.03), fill=mix(fill, INK, 0.12), outline=INK, width=cell.stroke_width())
    draw.rounded_rectangle(_px_box(cell, -0.08, -0.58, 0.08, -0.38), radius=cell.map_radius(0.025), fill=pump, outline=INK, width=cell.stroke_width())
    draw.rounded_rectangle(_px_box(cell, -0.06, -0.7, 0.28, -0.56), radius=cell.map_radius(0.03), fill=pump, outline=INK, width=cell.stroke_width())
