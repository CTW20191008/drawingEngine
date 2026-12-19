"""Vehicle recipes composed from Cell primitives and the wheel part."""

from ..colors import FILLS, INK
from ..draw_common import mix
from ..geom.cell import Cell
from ..parts.vehicle import wheel
from ..primitives import blob, poly, rect, round_rect

GLASS = (168, 206, 224)


def _edge(fill):
    return mix(fill, INK, 0.38)


def _ground(draw, cell, cx, cy, s):
    blob(
        draw,
        cell,
        (cx, cy + s * 0.665),
        (s * 0.95, s * 0.115),
        (214, 196, 174),
        outline=False,
    )


def _wheel(draw, cell, center, radius):
    wheel(
        draw,
        cell,
        center,
        radius=radius,
        outline=INK,
        width=cell.radius_stroke(radius, 0.14, minimum=3),
    )


def recipe_car(draw, box):
    """Low, sleek sedan — distinct from the boxy taxi."""
    cell = Cell.from_box(box)
    body = FILLS["item_car"]
    dark = _edge(body)
    cx, cy, s = cell.box_center(0.88)
    w = cell.radius_stroke(s, 0.04)
    _ground(draw, cell, cx, cy, s)
    round_rect(
        draw,
        cell,
        (cx, cy + s * 0.21),
        (s * 2.04, s * 0.38),
        s * 0.14,
        body,
        outline=dark,
        width=w,
    )
    poly(
        draw,
        cell,
        [
            (cx - s * 0.42, cy + s * 0.04),
            (cx - s * 0.18, cy - s * 0.48),
            (cx + s * 0.42, cy - s * 0.48),
            (cx + s * 0.72, cy + s * 0.04),
        ],
        body,
        outline=dark,
        smooth=False,
        width=w,
    )
    poly(
        draw,
        cell,
        [
            (cx - s * 0.28, cy + s * 0.02),
            (cx - s * 0.1, cy - s * 0.38),
            (cx + s * 0.12, cy - s * 0.38),
            (cx + s * 0.18, cy + s * 0.02),
        ],
        GLASS,
        outline=False,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [
            (cx + s * 0.24, cy + s * 0.02),
            (cx + s * 0.24, cy - s * 0.38),
            (cx + s * 0.48, cy - s * 0.38),
            (cx + s * 0.62, cy + s * 0.02),
        ],
        GLASS,
        outline=False,
        smooth=False,
    )
    blob(
        draw,
        cell,
        (cx + s * 0.93, cy + s * 0.20),
        (s * 0.07, s * 0.08),
        (248, 236, 180),
        outline=False,
    )
    _wheel(draw, cell, (cx - s * 0.58, cy + s * 0.4), s * 0.2)
    _wheel(draw, cell, (cx + s * 0.55, cy + s * 0.4), s * 0.2)


def recipe_taxi(draw, box):
    """Boxy cab: taller body, checker stripe, big roof light."""
    cell = Cell.from_box(box)
    body = FILLS["item_taxi"]
    dark = _edge(body)
    cx, cy, s = cell.box_center(0.86)
    w = cell.radius_stroke(s, 0.04)
    check_a, check_b = (36, 34, 32), (248, 244, 232)
    _ground(draw, cell, cx, cy, s)
    round_rect(
        draw,
        cell,
        (cx, cy + s * 0.17),
        (s * 1.90, s * 0.50),
        s * 0.1,
        body,
        outline=dark,
        width=w,
    )
    round_rect(
        draw,
        cell,
        (cx, cy - s * 0.315),
        (s * 1.10, s * 0.53),
        s * 0.08,
        body,
        outline=dark,
        width=w,
    )
    hair = cell.norm_stroke(2)
    rect(draw, cell, cx - s * 0.42, cy - s * 0.48, cx - s * 0.05, cy - s * 0.12, GLASS, outline=dark, width=hair)
    rect(draw, cell, cx + s * 0.05, cy - s * 0.48, cx + s * 0.42, cy - s * 0.12, GLASS, outline=dark, width=hair)
    band_y0, band_y1 = cy + s * 0.08, cy + s * 0.22
    band_left, band_right = cx - s * 0.92, cx + s * 0.92
    rect(draw, cell, band_left, band_y0, band_right, band_y1, check_a, outline=False)
    cell_w = s * 0.14
    x = band_left
    col = 0
    while x < band_right:
        if col % 2 == 0:
            rect(draw, cell, x, band_y0, min(x + cell_w, band_right), band_y1, check_b, outline=False)
        x += cell_w
        col += 1
    light_w = cell.thinner_stroke(w, minimum=2)
    round_rect(
        draw,
        cell,
        (cx, cy - s * 0.715),
        (s * 0.44, s * 0.33),
        s * 0.06,
        (36, 34, 32),
        outline=INK,
        width=light_w,
    )
    rect(draw, cell, cx - s * 0.16, cy - s * 0.82, cx + s * 0.16, cy - s * 0.62, (255, 214, 64), outline=False)
    _wheel(draw, cell, (cx - s * 0.55, cy + s * 0.42), s * 0.2)
    _wheel(draw, cell, (cx + s * 0.55, cy + s * 0.42), s * 0.2)


def recipe_bus(draw, box):
    cell = Cell.from_box(box)
    body = FILLS["item_bus"]
    dark = _edge(body)
    cx, cy, s = cell.box_center(0.88)
    w = cell.radius_stroke(s, 0.04)
    _ground(draw, cell, cx, cy, s)
    round_rect(
        draw,
        cell,
        (cx, cy - s * 0.07),
        (s * 2.0, s * 0.90),
        s * 0.08,
        body,
        outline=dark,
        width=w,
    )
    rect(draw, cell, cx - s, cy - s * 0.08, cx + s, cy + s * 0.06, mix(body, INK, 0.18), outline=False)
    hair = cell.norm_stroke(2)
    for ox in (-0.78, -0.42, -0.06, 0.3, 0.66):
        rect(
            draw,
            cell,
            cx + ox * s,
            cy - s * 0.38,
            cx + (ox + 0.24) * s,
            cy - s * 0.08,
            GLASS,
            outline=dark,
            width=hair,
        )
    _wheel(draw, cell, (cx - s * 0.58, cy + s * 0.4), s * 0.18)
    _wheel(draw, cell, (cx + s * 0.62, cy + s * 0.4), s * 0.18)


def recipe_bike(draw, box):
    cell = Cell.from_box(box)
    frame = FILLS["item_bike"]
    cx, cy, s = cell.box_center(0.9)
    thick = cell.radius_stroke(s, 0.07, minimum=5)
    _ground(draw, cell, cx, cy + s * 0.08, s)
    _wheel(draw, cell, (cx - s * 0.55, cy + s * 0.32), s * 0.38)
    _wheel(draw, cell, (cx + s * 0.55, cy + s * 0.32), s * 0.38)
    poly(
        draw,
        cell,
        [
            (cx - s * 0.55, cy + s * 0.32),
            (cx - s * 0.02, cy - s * 0.22),
            (cx + s * 0.55, cy + s * 0.32),
            (cx - s * 0.28, cy + s * 0.32),
            (cx - s * 0.02, cy - s * 0.22),
        ],
        frame,
        closed=False,
        outline=False,
        smooth=False,
        width=thick,
    )
    poly(
        draw,
        cell,
        [(cx - s * 0.28, cy - s * 0.32), (cx + s * 0.08, cy - s * 0.32)],
        INK,
        closed=False,
        outline=False,
        smooth=False,
        width=thick,
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.22, cy - s * 0.48), (cx + s * 0.42, cy - s * 0.05)],
        frame,
        closed=False,
        outline=False,
        smooth=False,
        width=thick,
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.12, cy - s * 0.52), (cx + s * 0.4, cy - s * 0.4)],
        INK,
        closed=False,
        outline=False,
        smooth=False,
        width=cell.thinner_stroke(thick, minimum=4),
    )


def recipe_train(draw, box):
    cell = Cell.from_box(box)
    body = FILLS["item_train"]
    dark = _edge(body)
    cx, cy, s = cell.box_center(0.86)
    w = cell.radius_stroke(s, 0.04)
    _ground(draw, cell, cx, cy, s)
    round_rect(
        draw,
        cell,
        (cx - s * 0.35, cy + s * 0.08),
        (s * 1.26, s * 0.60),
        s * 0.1,
        body,
        outline=dark,
        width=w,
    )
    rect(draw, cell, cx + s * 0.15, cy - s * 0.62, cx + s * 0.98, cy + s * 0.38, body, outline=dark, width=w)
    rect(
        draw,
        cell,
        cx + s * 0.32,
        cy - s * 0.46,
        cx + s * 0.8,
        cy - s * 0.1,
        GLASS,
        outline=dark,
        width=cell.norm_stroke(3),
    )
    rect(draw, cell, cx - s * 0.72, cy - s * 0.62, cx - s * 0.46, cy - s * 0.18, dark, outline=False)
    blob(
        draw,
        cell,
        (cx - s * 0.59, cy - s * 0.68),
        (s * 0.19, s * 0.10),
        (176, 176, 172),
        outline=False,
    )
    _wheel(draw, cell, (cx - s * 0.58, cy + s * 0.4), s * 0.18)
    _wheel(draw, cell, (cx - s * 0.12, cy + s * 0.4), s * 0.18)
    _wheel(draw, cell, (cx + s * 0.55, cy + s * 0.4), s * 0.16)


def recipe_plane(draw, box):
    cell = Cell.from_box(box)
    body = FILLS["item_plane"]
    dark = _edge(body)
    cx, cy, s = cell.box_center(0.84)
    w = cell.radius_stroke(s, 0.04)
    poly(
        draw,
        cell,
        [
            (cx - s * 0.15, cy - s * 0.02),
            (cx + s * 0.42, cy - s * 0.02),
            (cx + s * 0.05, cy + s * 0.62),
            (cx - s * 0.48, cy + s * 0.62),
        ],
        body,
        outline=dark,
        smooth=False,
        width=w,
    )
    poly(
        draw,
        cell,
        [(cx - s * 0.95, cy - s * 0.18), (cx - s * 0.62, cy - s * 0.18), (cx - s * 0.95, cy - s * 0.68)],
        body,
        outline=dark,
        smooth=False,
        width=w,
    )
    round_rect(
        draw,
        cell,
        (cx - s * 0.115, cy + s * 0.03),
        (s * 1.67, s * 0.38),
        s * 0.12,
        body,
        outline=dark,
        width=w,
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.62, cy - s * 0.16), (cx + s * 1.05, cy + s * 0.03), (cx + s * 0.62, cy + s * 0.22)],
        body,
        outline=dark,
        smooth=False,
        width=w,
    )
    for ox in (-0.45, -0.15, 0.15, 0.42):
        blob(
            draw,
            cell,
            (cx + ox * s + s * 0.06, cy + s * 0.01),
            (s * 0.06, s * 0.07),
            GLASS,
            outline=False,
        )


def recipe_ship(draw, box):
    cell = Cell.from_box(box)
    hull = FILLS["item_ship"]
    dark = _edge(hull)
    cx, cy, s = cell.box_center(0.82)
    w = cell.radius_stroke(s, 0.04)
    rect(draw, cell, cx - s * 1.05, cy + s * 0.42, cx + s * 1.05, cy + s * 0.62, (64, 132, 168), outline=False)
    poly(
        draw,
        cell,
        [
            (cx - s, cy + s * 0.02),
            (cx + s, cy + s * 0.02),
            (cx + s * 0.62, cy + s * 0.55),
            (cx - s * 0.62, cy + s * 0.55),
        ],
        hull,
        outline=dark,
        smooth=False,
        width=w,
    )
    rect(
        draw,
        cell,
        cx - s * 0.22,
        cy - s * 0.48,
        cx + s * 0.48,
        cy + s * 0.05,
        (236, 230, 214),
        outline=dark,
        width=w,
    )
    rect(
        draw,
        cell,
        cx + s * 0.08,
        cy - s * 0.82,
        cx + s * 0.3,
        cy - s * 0.45,
        (168, 64, 52),
        outline=dark,
        width=cell.norm_stroke(3),
    )
    for ox in (-0.1, 0.12, 0.34):
        rect(
            draw,
            cell,
            cx + ox * s,
            cy - s * 0.32,
            cx + ox * s + s * 0.12,
            cy - s * 0.1,
            GLASS,
            outline=False,
        )


def recipe_truck(draw, box):
    cell = Cell.from_box(box)
    cab = FILLS["item_truck"]
    dark = _edge(cab)
    cx, cy, s = cell.box_center(0.88)
    w = cell.radius_stroke(s, 0.04)
    _ground(draw, cell, cx, cy, s)
    rect(
        draw,
        cell,
        cx - s,
        cy - s * 0.48,
        cx + s * 0.12,
        cy + s * 0.32,
        mix(cab, (255, 236, 214), 0.35),
        outline=dark,
        width=w,
    )
    poly(
        draw,
        cell,
        [
            (cx + s * 0.12, cy - s * 0.12),
            (cx + s * 0.28, cy - s * 0.5),
            (cx + s * 0.98, cy - s * 0.5),
            (cx + s * 0.98, cy + s * 0.32),
            (cx + s * 0.12, cy + s * 0.32),
        ],
        cab,
        outline=dark,
        smooth=False,
        width=w,
    )
    rect(
        draw,
        cell,
        cx + s * 0.38,
        cy - s * 0.38,
        cx + s * 0.82,
        cy - s * 0.05,
        GLASS,
        outline=dark,
        width=cell.norm_stroke(3),
    )
    _wheel(draw, cell, (cx - s * 0.62, cy + s * 0.38), s * 0.18)
    _wheel(draw, cell, (cx - s * 0.18, cy + s * 0.38), s * 0.18)
    _wheel(draw, cell, (cx + s * 0.64, cy + s * 0.38), s * 0.2)
