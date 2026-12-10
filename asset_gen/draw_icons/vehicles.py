from ..colors import FILLS, INK
from ..draw_common import center_of, mix

GLASS = (168, 206, 224)


def _edge(fill):
    return mix(fill, INK, 0.38)


def _stroke(s):
    return max(4, int(s * 0.04))


def _wheel(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(36, 34, 32), outline=INK, width=max(3, int(r * 0.14)))
    draw.ellipse([cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4], fill=(210, 202, 186))


def _ground(draw, cx, cy, s):
    draw.ellipse([cx - s * 0.95, cy + s * 0.55, cx + s * 0.95, cy + s * 0.78], fill=(214, 196, 174))


def draw_car(draw, box):
    """Low, sleek sedan — distinct from the boxy taxi."""
    cx, cy, s = center_of(box, 0.88)
    body, dark, w = FILLS["item_car"], _edge(FILLS["item_car"]), _stroke(s)
    _ground(draw, cx, cy, s)
    # Long low body with short rear deck
    draw.rounded_rectangle(
        [cx - s * 1.02, cy + s * 0.02, cx + s * 1.02, cy + s * 0.4],
        radius=s * 0.14,
        fill=body,
        outline=dark,
        width=w,
    )
    # Sloped cabin
    draw.polygon(
        [
            (cx - s * 0.42, cy + s * 0.04),
            (cx - s * 0.18, cy - s * 0.48),
            (cx + s * 0.42, cy - s * 0.48),
            (cx + s * 0.72, cy + s * 0.04),
        ],
        fill=body,
        outline=dark,
        width=w,
    )
    draw.polygon(
        [(cx - s * 0.28, cy + s * 0.02), (cx - s * 0.1, cy - s * 0.38), (cx + s * 0.12, cy - s * 0.38), (cx + s * 0.18, cy + s * 0.02)],
        fill=GLASS,
    )
    draw.polygon(
        [(cx + s * 0.24, cy + s * 0.02), (cx + s * 0.24, cy - s * 0.38), (cx + s * 0.48, cy - s * 0.38), (cx + s * 0.62, cy + s * 0.02)],
        fill=GLASS,
    )
    # Headlight hint
    draw.ellipse([cx + s * 0.86, cy + s * 0.12, cx + s * 1.0, cy + s * 0.28], fill=(248, 236, 180))
    _wheel(draw, cx - s * 0.58, cy + s * 0.4, s * 0.2)
    _wheel(draw, cx + s * 0.55, cy + s * 0.4, s * 0.2)


def draw_taxi(draw, box):
    """Boxy cab: taller body, checker stripe, big roof light."""
    cx, cy, s = center_of(box, 0.86)
    body, dark, w = FILLS["item_taxi"], _edge(FILLS["item_taxi"]), _stroke(s)
    check_a, check_b = (36, 34, 32), (248, 244, 232)
    _ground(draw, cx, cy, s)
    # Tall upright cabin + short nose (not a low sedan)
    draw.rounded_rectangle(
        [cx - s * 0.95, cy - s * 0.08, cx + s * 0.95, cy + s * 0.42],
        radius=s * 0.1,
        fill=body,
        outline=dark,
        width=w,
    )
    draw.rounded_rectangle(
        [cx - s * 0.55, cy - s * 0.58, cx + s * 0.55, cy - s * 0.05],
        radius=s * 0.08,
        fill=body,
        outline=dark,
        width=w,
    )
    # Windows
    draw.rectangle([cx - s * 0.42, cy - s * 0.48, cx - s * 0.05, cy - s * 0.12], fill=GLASS, outline=dark, width=2)
    draw.rectangle([cx + s * 0.05, cy - s * 0.48, cx + s * 0.42, cy - s * 0.12], fill=GLASS, outline=dark, width=2)
    # Checker belt
    band_y0, band_y1 = cy + s * 0.08, cy + s * 0.22
    draw.rectangle([cx - s * 0.92, band_y0, cx + s * 0.92, band_y1], fill=check_a)
    cell = s * 0.14
    x = cx - s * 0.92
    col = 0
    while x < cx + s * 0.92:
        if col % 2 == 0:
            draw.rectangle([x, band_y0, min(x + cell, cx + s * 0.92), band_y1], fill=check_b)
        x += cell
        col += 1
    # Large roof light
    draw.rounded_rectangle(
        [cx - s * 0.22, cy - s * 0.88, cx + s * 0.22, cy - s * 0.55],
        radius=s * 0.06,
        fill=(36, 34, 32),
        outline=INK,
        width=max(2, w - 1),
    )
    draw.rectangle([cx - s * 0.16, cy - s * 0.82, cx + s * 0.16, cy - s * 0.62], fill=(255, 214, 64))
    _wheel(draw, cx - s * 0.55, cy + s * 0.42, s * 0.2)
    _wheel(draw, cx + s * 0.55, cy + s * 0.42, s * 0.2)


def draw_bus(draw, box):
    cx, cy, s = center_of(box, 0.88)
    body, dark, w = FILLS["item_bus"], _edge(FILLS["item_bus"]), _stroke(s)
    _ground(draw, cx, cy, s)
    draw.rounded_rectangle([cx - s, cy - s * 0.52, cx + s, cy + s * 0.38], radius=s * 0.08, fill=body, outline=dark, width=w)
    draw.rectangle([cx - s, cy - s * 0.08, cx + s, cy + s * 0.06], fill=mix(body, INK, 0.18))
    for ox in (-0.78, -0.42, -0.06, 0.3, 0.66):
        draw.rectangle([cx + ox * s, cy - s * 0.38, cx + (ox + 0.24) * s, cy - s * 0.08], fill=GLASS, outline=dark, width=2)
    _wheel(draw, cx - s * 0.58, cy + s * 0.4, s * 0.18)
    _wheel(draw, cx + s * 0.62, cy + s * 0.4, s * 0.18)


def draw_bike(draw, box):
    cx, cy, s = center_of(box, 0.9)
    frame = FILLS["item_bike"]
    thick = max(5, int(s * 0.07))
    _ground(draw, cx, cy + s * 0.08, s)
    _wheel(draw, cx - s * 0.55, cy + s * 0.32, s * 0.38)
    _wheel(draw, cx + s * 0.55, cy + s * 0.32, s * 0.38)
    draw.line([(cx - s * 0.55, cy + s * 0.32), (cx - s * 0.02, cy - s * 0.22), (cx + s * 0.55, cy + s * 0.32), (cx - s * 0.28, cy + s * 0.32), (cx - s * 0.02, cy - s * 0.22)], fill=frame, width=thick)
    draw.line([(cx - s * 0.28, cy - s * 0.32), (cx + s * 0.08, cy - s * 0.32)], fill=INK, width=thick)
    draw.line([(cx + s * 0.22, cy - s * 0.48), (cx + s * 0.42, cy - s * 0.05)], fill=frame, width=thick)
    draw.line([(cx + s * 0.12, cy - s * 0.52), (cx + s * 0.4, cy - s * 0.4)], fill=INK, width=max(4, thick - 1))


def draw_train(draw, box):
    cx, cy, s = center_of(box, 0.86)
    body, dark, w = FILLS["item_train"], _edge(FILLS["item_train"]), _stroke(s)
    _ground(draw, cx, cy, s)
    draw.rounded_rectangle([cx - s * 0.98, cy - s * 0.22, cx + s * 0.28, cy + s * 0.38], radius=s * 0.1, fill=body, outline=dark, width=w)
    draw.rectangle([cx + s * 0.15, cy - s * 0.62, cx + s * 0.98, cy + s * 0.38], fill=body, outline=dark, width=w)
    draw.rectangle([cx + s * 0.32, cy - s * 0.46, cx + s * 0.8, cy - s * 0.1], fill=GLASS, outline=dark, width=3)
    draw.rectangle([cx - s * 0.72, cy - s * 0.62, cx - s * 0.46, cy - s * 0.18], fill=dark)
    draw.ellipse([cx - s * 0.78, cy - s * 0.78, cx - s * 0.4, cy - s * 0.58], fill=(176, 176, 172))
    _wheel(draw, cx - s * 0.58, cy + s * 0.4, s * 0.18)
    _wheel(draw, cx - s * 0.12, cy + s * 0.4, s * 0.18)
    _wheel(draw, cx + s * 0.55, cy + s * 0.4, s * 0.16)


def draw_plane(draw, box):
    cx, cy, s = center_of(box, 0.84)
    body, dark, w = FILLS["item_plane"], _edge(FILLS["item_plane"]), _stroke(s)
    draw.polygon([(cx - s * 0.15, cy - s * 0.02), (cx + s * 0.42, cy - s * 0.02), (cx + s * 0.05, cy + s * 0.62), (cx - s * 0.48, cy + s * 0.62)], fill=body, outline=dark, width=w)
    draw.polygon([(cx - s * 0.95, cy - s * 0.18), (cx - s * 0.62, cy - s * 0.18), (cx - s * 0.95, cy - s * 0.68)], fill=body, outline=dark, width=w)
    draw.rounded_rectangle([cx - s * 0.95, cy - s * 0.16, cx + s * 0.72, cy + s * 0.22], radius=s * 0.12, fill=body, outline=dark, width=w)
    draw.polygon([(cx + s * 0.62, cy - s * 0.16), (cx + s * 1.05, cy + s * 0.03), (cx + s * 0.62, cy + s * 0.22)], fill=body, outline=dark, width=w)
    for ox in (-0.45, -0.15, 0.15, 0.42):
        draw.ellipse([cx + ox * s, cy - s * 0.06, cx + ox * s + s * 0.12, cy + s * 0.08], fill=GLASS)


def draw_ship(draw, box):
    cx, cy, s = center_of(box, 0.82)
    hull, dark, w = FILLS["item_ship"], _edge(FILLS["item_ship"]), _stroke(s)
    draw.rectangle([cx - s * 1.05, cy + s * 0.42, cx + s * 1.05, cy + s * 0.62], fill=(64, 132, 168))
    draw.polygon([(cx - s, cy + s * 0.02), (cx + s, cy + s * 0.02), (cx + s * 0.62, cy + s * 0.55), (cx - s * 0.62, cy + s * 0.55)], fill=hull, outline=dark, width=w)
    draw.rectangle([cx - s * 0.22, cy - s * 0.48, cx + s * 0.48, cy + s * 0.05], fill=(236, 230, 214), outline=dark, width=w)
    draw.rectangle([cx + s * 0.08, cy - s * 0.82, cx + s * 0.3, cy - s * 0.45], fill=(168, 64, 52), outline=dark, width=3)
    for ox in (-0.1, 0.12, 0.34):
        draw.rectangle([cx + ox * s, cy - s * 0.32, cx + ox * s + s * 0.12, cy - s * 0.1], fill=GLASS)


def draw_truck(draw, box):
    cx, cy, s = center_of(box, 0.88)
    cab, dark, w = FILLS["item_truck"], _edge(FILLS["item_truck"]), _stroke(s)
    _ground(draw, cx, cy, s)
    draw.rectangle([cx - s, cy - s * 0.48, cx + s * 0.12, cy + s * 0.32], fill=mix(cab, (255, 236, 214), 0.35), outline=dark, width=w)
    draw.polygon([(cx + s * 0.12, cy - s * 0.12), (cx + s * 0.28, cy - s * 0.5), (cx + s * 0.98, cy - s * 0.5), (cx + s * 0.98, cy + s * 0.32), (cx + s * 0.12, cy + s * 0.32)], fill=cab, outline=dark, width=w)
    draw.rectangle([cx + s * 0.38, cy - s * 0.38, cx + s * 0.82, cy - s * 0.05], fill=GLASS, outline=dark, width=3)
    _wheel(draw, cx - s * 0.62, cy + s * 0.38, s * 0.18)
    _wheel(draw, cx - s * 0.18, cy + s * 0.38, s * 0.18)
    _wheel(draw, cx + s * 0.64, cy + s * 0.38, s * 0.2)


DRAWERS = {
    "item_car": draw_car,
    "item_bus": draw_bus,
    "item_bike": draw_bike,
    "item_train": draw_train,
    "item_plane": draw_plane,
    "item_ship": draw_ship,
    "item_taxi": draw_taxi,
    "item_truck": draw_truck,
}
