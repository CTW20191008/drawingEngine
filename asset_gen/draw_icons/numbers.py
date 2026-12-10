from ..colors import FILLS, INK
from ..draw_common import center_of, draw_color

_PATTERN = {
    "item_one": "bc",
    "item_two": "abged",
    "item_three": "abgcd",
    "item_four": "fgbc",
    "item_five": "afgcd",
    "item_six": "afgecd",
    "item_seven": "abc",
    "item_eight": "abcdefg",
}


def _hbar(cx, cy, hw, th):
    return [
        (cx - hw, cy),
        (cx - hw * 0.82, cy - th),
        (cx + hw * 0.82, cy - th),
        (cx + hw, cy),
        (cx + hw * 0.82, cy + th),
        (cx - hw * 0.82, cy + th),
    ]


def _vbar(cx, cy, hh, th):
    return [
        (cx, cy - hh),
        (cx + th, cy - hh * 0.82),
        (cx + th, cy + hh * 0.82),
        (cx, cy + hh),
        (cx - th, cy + hh * 0.82),
        (cx - th, cy - hh * 0.82),
    ]


def _glyph(fill):
    luma = 0.3 * fill[0] + 0.59 * fill[1] + 0.11 * fill[2]
    return INK if luma > 160 else (255, 248, 236)


def draw_number(draw, box, item_id):
    fill = FILLS[item_id]
    draw_color(draw, box, fill)
    cx, cy, s = center_of(box, 0.7)
    ink = _glyph(fill)
    span = s * 0.58
    hw = s * 0.32
    th = s * 0.1
    half = span * 0.42
    left = cx - hw
    right = cx + hw
    mid = cx if item_id == "item_one" else None
    parts = {
        "a": _hbar(cx, cy - span, hw, th),
        "g": _hbar(cx, cy, hw * 0.92, th),
        "d": _hbar(cx, cy + span, hw, th),
        "f": _vbar(left, cy - span / 2, half, th),
        "b": _vbar(cx if mid is not None else right, cy - span / 2, half, th),
        "e": _vbar(left, cy + span / 2, half, th),
        "c": _vbar(cx if mid is not None else right, cy + span / 2, half, th),
    }
    for name in _PATTERN[item_id]:
        draw.polygon(parts[name], fill=ink)


DRAWERS = {
    "item_one": lambda draw, box: draw_number(draw, box, "item_one"),
    "item_two": lambda draw, box: draw_number(draw, box, "item_two"),
    "item_three": lambda draw, box: draw_number(draw, box, "item_three"),
    "item_four": lambda draw, box: draw_number(draw, box, "item_four"),
    "item_five": lambda draw, box: draw_number(draw, box, "item_five"),
    "item_six": lambda draw, box: draw_number(draw, box, "item_six"),
    "item_seven": lambda draw, box: draw_number(draw, box, "item_seven"),
    "item_eight": lambda draw, box: draw_number(draw, box, "item_eight"),
}
