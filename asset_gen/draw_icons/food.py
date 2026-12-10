from ..colors import FILLS, INK
from ..draw_common import center_of, draw_shadow, mix


def _edge(fill, t=0.36):
    return mix(fill, INK, t)


def _stroke(s):
    return max(4, int(s * 0.045))


def draw_bread(draw, box):
    cx, cy, s = center_of(box, 0.74)
    crust = FILLS["item_bread"]
    dark = _edge(crust)
    w = _stroke(s)
    left, right = cx - s * 0.95, cx + s * 0.95
    join, bottom = cy - s * 0.08, cy + s * 0.68
    dome = s * 0.52
    draw_shadow(draw, cx, cy + s * 0.25, s * 0.9)
    draw.rectangle([left, join, right, bottom], fill=crust)
    draw.chord([left, join - dome, right, join + dome], 180, 360, fill=crust, outline=dark, width=w)
    draw.rectangle([left + w, join - 1, right - w, join + s * 0.08], fill=crust)
    draw.line([(left, join), (left, bottom), (right, bottom), (right, join)], fill=dark, width=w)
    for ox in (-0.38, 0.0, 0.38):
        draw.arc(
            [cx + (ox - 0.2) * s, join - dome * 0.9, cx + (ox + 0.2) * s, join + s * 0.02],
            200,
            340,
            fill=dark,
            width=max(3, int(s * 0.035)),
        )


def draw_milk(draw, box):
    """Milk as a square carton (gable-top box) — clearer than a bottle."""
    cx, cy, s = center_of(box, 0.82)
    carton = FILLS["item_milk"]
    band = (64, 118, 176)
    dark = _edge((168, 178, 188), 0.45)
    w = _stroke(s)
    left, right = cx - s * 0.55, cx + s * 0.55
    top, bottom = cy - s * 0.28, cy + s * 0.88
    peak = cy - s * 0.95
    draw_shadow(draw, cx, cy + s * 0.35, s * 0.9)
    # Body
    draw.rectangle([left, top, right, bottom], fill=carton, outline=dark, width=w)
    # Gable top
    draw.polygon(
        [(left, top), (cx, peak), (right, top)],
        fill=mix(carton, band, 0.12),
        outline=dark,
        width=w,
    )
    draw.line([(cx, peak), (cx, top)], fill=dark, width=max(2, w - 1))
    # Blue label band
    draw.rectangle(
        [left + w, cy + s * 0.02, right - w, cy + s * 0.42],
        fill=band,
        outline=_edge(band),
        width=max(2, w - 1),
    )
    draw.rectangle(
        [cx - s * 0.28, cy + s * 0.1, cx + s * 0.28, cy + s * 0.34],
        fill=(246, 248, 252),
        outline=dark,
        width=2,
    )


def draw_egg(draw, box):
    cx, cy, s = center_of(box, 0.7)
    fill = FILLS["item_egg"]
    dark = _edge(fill)
    draw_shadow(draw, cx, cy + s * 0.12, s * 0.85)
    draw.ellipse([cx - s * 0.68, cy - s, cx + s * 0.68, cy + s], fill=fill, outline=dark, width=_stroke(s))
    draw.ellipse([cx - s * 0.38, cy - s * 0.58, cx - s * 0.02, cy - s * 0.18], fill=mix(fill, (255, 255, 255), 0.55))


def draw_rice(draw, box):
    cx, cy, s = center_of(box, 0.78)
    bowl = (232, 220, 198)
    dark = _edge(bowl)
    rice = FILLS["item_rice"]
    w = _stroke(s)
    draw.chord([cx - s, cy - s * 0.7, cx + s, cy + s * 0.95], 0, 180, fill=bowl, outline=dark, width=w)
    rim = cy + s * 0.125
    draw.ellipse([cx - s * 0.68, rim - s * 0.2, cx + s * 0.68, rim + s * 0.14], fill=rice, outline=_edge(rice, 0.18), width=3)
    for ox, oy in ((-0.32, -0.08), (0.02, -0.12), (0.32, -0.05), (-0.12, 0.02), (0.2, 0.04)):
        draw.ellipse(
            [cx + ox * s, rim + oy * s, cx + ox * s + s * 0.1, rim + oy * s + s * 0.06],
            fill=mix(rice, INK, 0.14),
        )


def draw_cake(draw, box):
    cx, cy, s = center_of(box, 0.76)
    sponge = (206, 142, 70)
    icing = FILLS["item_cake"]
    dark = _edge(sponge, 0.4)
    w = _stroke(s)
    draw_shadow(draw, cx, cy + s * 0.4, s * 0.85)
    draw.polygon(
        [(cx, cy - s * 0.5), (cx + s * 0.95, cy + s * 0.78), (cx - s * 0.95, cy + s * 0.78)],
        fill=sponge,
        outline=dark,
        width=w,
    )
    draw.polygon(
        [(cx, cy - s * 0.5), (cx + s * 0.5, cy + s * 0.02), (cx - s * 0.5, cy + s * 0.02)],
        fill=icing,
        outline=_edge(icing),
        width=w,
    )
    draw.line([(cx - s * 0.62, cy + s * 0.38), (cx + s * 0.62, cy + s * 0.38)], fill=icing, width=max(6, int(s * 0.07)))
    draw.ellipse([cx - s * 0.13, cy - s * 0.78, cx + s * 0.13, cy - s * 0.48], fill=(196, 40, 56), outline=dark, width=3)
    draw.line([(cx + s * 0.02, cy - s * 0.78), (cx + s * 0.12, cy - s * 0.95)], fill=(40, 120, 64), width=3)


def draw_cookie(draw, box):
    cx, cy, s = center_of(box, 0.78)
    fill = FILLS["item_cookie"]
    dark = _edge(fill)
    chip = (92, 54, 36)
    w = _stroke(s)
    draw_shadow(draw, cx, cy + s * 0.15, s * 0.9)
    draw.ellipse([cx - s, cy - s * 0.9, cx + s, cy + s * 0.9], fill=fill, outline=dark, width=w)
    for ox, oy in ((-0.35, -0.25), (0.2, -0.35), (-0.1, 0.15), (0.35, 0.2), (-0.4, 0.4), (0.15, 0.45)):
        r = s * 0.1
        draw.ellipse([cx + ox * s - r, cy + oy * s - r, cx + ox * s + r, cy + oy * s + r], fill=chip)


def draw_candy(draw, box):
    cx, cy, s = center_of(box, 0.78)
    wrap = FILLS["item_candy"]
    dark = _edge(wrap)
    w = _stroke(s)
    draw_shadow(draw, cx, cy + s * 0.2, s * 0.85)
    draw.polygon(
        [(cx - s * 0.95, cy - s * 0.2), (cx - s * 0.45, cy - s * 0.55), (cx - s * 0.45, cy + s * 0.55)],
        fill=mix(wrap, (255, 255, 255), 0.25),
        outline=dark,
    )
    draw.polygon(
        [(cx + s * 0.95, cy - s * 0.2), (cx + s * 0.45, cy - s * 0.55), (cx + s * 0.45, cy + s * 0.55)],
        fill=mix(wrap, (255, 255, 255), 0.25),
        outline=dark,
    )
    draw.ellipse([cx - s * 0.55, cy - s * 0.48, cx + s * 0.55, cy + s * 0.48], fill=wrap, outline=dark, width=w)
    draw.ellipse([cx - s * 0.22, cy - s * 0.22, cx + s * 0.22, cy + s * 0.22], fill=mix(wrap, (255, 255, 255), 0.35))


def draw_juice(draw, box):
    cx, cy, s = center_of(box, 0.8)
    juice = FILLS["item_juice"]
    glass = (214, 228, 236)
    dark = _edge(glass, 0.5)
    w = _stroke(s)
    glass_pts = [
        (cx - s * 0.42, cy - s * 0.72),
        (cx + s * 0.42, cy - s * 0.72),
        (cx + s * 0.62, cy + s * 0.88),
        (cx - s * 0.62, cy + s * 0.88),
    ]
    draw.polygon(glass_pts, fill=glass)
    draw.polygon(
        [
            (cx - s * 0.48, cy - s * 0.02),
            (cx + s * 0.48, cy - s * 0.02),
            (cx + s * 0.56, cy + s * 0.72),
            (cx - s * 0.56, cy + s * 0.72),
        ],
        fill=juice,
    )
    draw.polygon(glass_pts, outline=dark, width=w)
    draw.line([(cx + s * 0.08, cy - s * 1.05), (cx + s * 0.28, cy + s * 0.4)], fill=(196, 56, 62), width=max(4, int(s * 0.06)))
    draw.line([(cx - s * 0.28, cy - s * 0.45), (cx - s * 0.16, cy + s * 0.45)], fill=(255, 255, 255), width=3)


DRAWERS = {
    "item_bread": draw_bread,
    "item_milk": draw_milk,
    "item_egg": draw_egg,
    "item_rice": draw_rice,
    "item_cake": draw_cake,
    "item_cookie": draw_cookie,
    "item_candy": draw_candy,
    "item_juice": draw_juice,
}
