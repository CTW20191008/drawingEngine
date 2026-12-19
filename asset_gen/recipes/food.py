"""Food recipes composed from Cell primitives.

Each leftover drawer is placed with ``Cell.box_center`` so square hotspots
and the non-square cover hero box keep the old min-side layout.
"""

from ..colors import FILLS, INK
from ..draw_common import mix
from ..geom.cell import Cell
from ..parts.sticker import sticker_shadow
from ..primitives import arc, blob, chord, poly, rect


def _edge(fill, t=0.36):
    return mix(fill, INK, t)


def recipe_bread(draw, box):
    cell = Cell.from_box(box)
    crust = FILLS["item_bread"]
    dark = _edge(crust)
    cx, cy, s = cell.box_center(0.74)
    w = cell.radius_stroke(s, 0.045)
    px = cell.norm_stroke(1)
    left, right = cx - s * 0.95, cx + s * 0.95
    join, bottom = cy - s * 0.08, cy + s * 0.68
    dome = s * 0.52
    sticker_shadow(draw, cell, (cx, cy + s * 0.25), s * 0.9)
    rect(draw, cell, left, join, right, bottom, crust, outline=False)
    chord(
        draw,
        cell,
        left,
        join - dome,
        right,
        join + dome,
        180,
        360,
        crust,
        outline=dark,
        width=w,
    )
    rect(draw, cell, left + w, join - px, right - w, join + s * 0.08, crust, outline=False)
    stroke = w
    poly(
        draw,
        cell,
        [(left, join), (left, bottom), (right, bottom), (right, join)],
        dark,
        closed=False,
        outline=False,
        smooth=False,
        width=stroke,
    )
    score = cell.radius_stroke(s, 0.035, minimum=3)
    for ox in (-0.38, 0.0, 0.38):
        arc(
            draw,
            cell,
            cx + (ox - 0.2) * s,
            join - dome * 0.9,
            cx + (ox + 0.2) * s,
            join + s * 0.02,
            200,
            340,
            dark,
            width=score,
        )


def recipe_milk(draw, box):
    """Milk as a square carton (gable-top box) — clearer than a bottle."""
    cell = Cell.from_box(box)
    carton = FILLS["item_milk"]
    band = (64, 118, 176)
    dark = _edge((168, 178, 188), 0.45)
    cx, cy, s = cell.box_center(0.82)
    w = cell.radius_stroke(s, 0.045)
    left, right = cx - s * 0.55, cx + s * 0.55
    top, bottom = cy - s * 0.28, cy + s * 0.88
    peak = cy - s * 0.95
    sticker_shadow(draw, cell, (cx, cy + s * 0.35), s * 0.9)
    rect(draw, cell, left, top, right, bottom, carton, outline=dark, width=w)
    poly(
        draw,
        cell,
        [(left, top), (cx, peak), (right, top)],
        mix(carton, band, 0.12),
        outline=dark,
        smooth=False,
        width=w,
    )
    seam = cell.thinner_stroke(w, minimum=2)
    poly(
        draw,
        cell,
        [(cx, peak), (cx, top)],
        dark,
        closed=False,
        outline=False,
        smooth=False,
        width=seam,
    )
    band_w = seam
    rect(
        draw,
        cell,
        left + w,
        cy + s * 0.02,
        right - w,
        cy + s * 0.42,
        band,
        outline=_edge(band),
        width=band_w,
    )
    rect(
        draw,
        cell,
        cx - s * 0.28,
        cy + s * 0.1,
        cx + s * 0.28,
        cy + s * 0.34,
        (246, 248, 252),
        outline=dark,
        width=cell.norm_stroke(2),
    )


def recipe_egg(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_egg"]
    dark = _edge(fill)
    cx, cy, s = cell.box_center(0.7)
    sticker_shadow(draw, cell, (cx, cy + s * 0.12), s * 0.85)
    blob(
        draw,
        cell,
        (cx, cy),
        (s * 0.68, s),
        fill,
        outline=dark,
        width=cell.radius_stroke(s, 0.045),
    )
    blob(
        draw,
        cell,
        (cx - s * 0.20, cy - s * 0.38),
        (s * 0.18, s * 0.20),
        mix(fill, (255, 255, 255), 0.55),
        outline=False,
    )


def recipe_rice(draw, box):
    cell = Cell.from_box(box)
    bowl = (232, 220, 198)
    dark = _edge(bowl)
    rice = FILLS["item_rice"]
    cx, cy, s = cell.box_center(0.78)
    w = cell.radius_stroke(s, 0.045)
    chord(
        draw,
        cell,
        cx - s,
        cy - s * 0.7,
        cx + s,
        cy + s * 0.95,
        0,
        180,
        bowl,
        outline=dark,
        width=w,
    )
    rim = cy + s * 0.125
    blob(
        draw,
        cell,
        (cx, rim - s * 0.03),
        (s * 0.68, s * 0.17),
        rice,
        outline=_edge(rice, 0.18),
        width=cell.norm_stroke(3),
    )
    grain = mix(rice, INK, 0.14)
    for ox, oy in ((-0.32, -0.08), (0.02, -0.12), (0.32, -0.05), (-0.12, 0.02), (0.2, 0.04)):
        blob(
            draw,
            cell,
            (cx + ox * s + s * 0.05, rim + oy * s + s * 0.03),
            (s * 0.05, s * 0.03),
            grain,
            outline=False,
        )


def recipe_cake(draw, box):
    cell = Cell.from_box(box)
    sponge = (206, 142, 70)
    icing = FILLS["item_cake"]
    dark = _edge(sponge, 0.4)
    cx, cy, s = cell.box_center(0.76)
    w = cell.radius_stroke(s, 0.045)
    sticker_shadow(draw, cell, (cx, cy + s * 0.4), s * 0.85)
    poly(
        draw,
        cell,
        [(cx, cy - s * 0.5), (cx + s * 0.95, cy + s * 0.78), (cx - s * 0.95, cy + s * 0.78)],
        sponge,
        outline=dark,
        smooth=False,
        width=w,
    )
    poly(
        draw,
        cell,
        [(cx, cy - s * 0.5), (cx + s * 0.5, cy + s * 0.02), (cx - s * 0.5, cy + s * 0.02)],
        icing,
        outline=_edge(icing),
        smooth=False,
        width=w,
    )
    poly(
        draw,
        cell,
        [(cx - s * 0.62, cy + s * 0.38), (cx + s * 0.62, cy + s * 0.38)],
        icing,
        closed=False,
        outline=False,
        smooth=False,
        width=cell.radius_stroke(s, 0.07, minimum=6),
    )
    blob(
        draw,
        cell,
        (cx, cy - s * 0.63),
        (s * 0.13, s * 0.15),
        (196, 40, 56),
        outline=dark,
        width=cell.norm_stroke(3),
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.02, cy - s * 0.78), (cx + s * 0.12, cy - s * 0.95)],
        (40, 120, 64),
        closed=False,
        outline=False,
        smooth=False,
        width=cell.norm_stroke(3),
    )


def recipe_cookie(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_cookie"]
    dark = _edge(fill)
    chip = (92, 54, 36)
    cx, cy, s = cell.box_center(0.78)
    w = cell.radius_stroke(s, 0.045)
    sticker_shadow(draw, cell, (cx, cy + s * 0.15), s * 0.9)
    blob(draw, cell, (cx, cy), (s, s * 0.9), fill, outline=dark, width=w)
    for ox, oy in ((-0.35, -0.25), (0.2, -0.35), (-0.1, 0.15), (0.35, 0.2), (-0.4, 0.4), (0.15, 0.45)):
        blob(draw, cell, (cx + ox * s, cy + oy * s), s * 0.1, chip, outline=False)


def recipe_candy(draw, box):
    cell = Cell.from_box(box)
    wrap = FILLS["item_candy"]
    dark = _edge(wrap)
    cx, cy, s = cell.box_center(0.78)
    w = cell.radius_stroke(s, 0.045)
    hairline = cell.norm_stroke(1)
    sticker_shadow(draw, cell, (cx, cy + s * 0.2), s * 0.85)
    poly(
        draw,
        cell,
        [(cx - s * 0.95, cy - s * 0.2), (cx - s * 0.45, cy - s * 0.55), (cx - s * 0.45, cy + s * 0.55)],
        mix(wrap, (255, 255, 255), 0.25),
        outline=dark,
        smooth=False,
        width=hairline,
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.95, cy - s * 0.2), (cx + s * 0.45, cy - s * 0.55), (cx + s * 0.45, cy + s * 0.55)],
        mix(wrap, (255, 255, 255), 0.25),
        outline=dark,
        smooth=False,
        width=hairline,
    )
    blob(draw, cell, (cx, cy), (s * 0.55, s * 0.48), wrap, outline=dark, width=w)
    blob(
        draw,
        cell,
        (cx, cy),
        s * 0.22,
        mix(wrap, (255, 255, 255), 0.35),
        outline=False,
    )


def recipe_juice(draw, box):
    cell = Cell.from_box(box)
    juice = FILLS["item_juice"]
    glass = (214, 228, 236)
    dark = _edge(glass, 0.5)
    cx, cy, s = cell.box_center(0.8)
    w = cell.radius_stroke(s, 0.045)
    glass_pts = [
        (cx - s * 0.42, cy - s * 0.72),
        (cx + s * 0.42, cy - s * 0.72),
        (cx + s * 0.62, cy + s * 0.88),
        (cx - s * 0.62, cy + s * 0.88),
    ]
    poly(draw, cell, glass_pts, glass, outline=False, smooth=False)
    poly(
        draw,
        cell,
        [
            (cx - s * 0.48, cy - s * 0.02),
            (cx + s * 0.48, cy - s * 0.02),
            (cx + s * 0.56, cy + s * 0.72),
            (cx - s * 0.56, cy + s * 0.72),
        ],
        juice,
        outline=False,
        smooth=False,
    )
    poly(
        draw,
        cell,
        glass_pts,
        dark,
        outline=dark,
        smooth=False,
        width=w,
        stroke_only=True,
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.08, cy - s * 1.05), (cx + s * 0.28, cy + s * 0.4)],
        (196, 56, 62),
        closed=False,
        outline=False,
        smooth=False,
        width=cell.radius_stroke(s, 0.06),
    )
    poly(
        draw,
        cell,
        [(cx - s * 0.28, cy - s * 0.45), (cx - s * 0.16, cy + s * 0.45)],
        (255, 255, 255),
        closed=False,
        outline=False,
        smooth=False,
        width=cell.norm_stroke(3),
    )
