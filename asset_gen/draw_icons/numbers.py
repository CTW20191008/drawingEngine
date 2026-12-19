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
    "item_nine": "abcdfg",
}

_DIGIT = {
    0: "abcdef",
    1: "bc",
    2: "abged",
    3: "abgcd",
    4: "fgbc",
    5: "afgcd",
    6: "afgecd",
    7: "abc",
    8: "abcdefg",
    9: "abcdfg",
}

_VALUE = {
    "item_nine": 9,
    "item_ten": 10,
    "item_eleven": 11,
    "item_twelve": 12,
    "item_thirteen": 13,
    "item_fourteen": 14,
    "item_fifteen": 15,
    "item_sixteen": 16,
    "item_seventeen": 17,
    "item_eighteen": 18,
    "item_nineteen": 19,
    "item_twenty": 20,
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


def _digit_x_extent(digit, scale, center_one):
    hw = scale * 0.32
    th = scale * 0.1
    if digit == 1 and center_one:
        return -th, th
    return -(hw + th), hw + th


def _draw_digit(draw, cx, cy, s, pattern, ink, center_one=False):
    span = s * 0.58
    hw = s * 0.32
    th = s * 0.1
    half = span * 0.42
    left = cx - hw
    right = cx + hw
    mid = cx if center_one else None
    parts = {
        "a": _hbar(cx, cy - span, hw, th),
        "g": _hbar(cx, cy, hw * 0.92, th),
        "d": _hbar(cx, cy + span, hw, th),
        "f": _vbar(left, cy - span / 2, half, th),
        "b": _vbar(cx if mid is not None else right, cy - span / 2, half, th),
        "e": _vbar(left, cy + span / 2, half, th),
        "c": _vbar(cx if mid is not None else right, cy + span / 2, half, th),
    }
    for name in pattern:
        draw.polygon(parts[name], fill=ink)


def draw_number(draw, box, item_id):
    fill = FILLS[item_id]
    draw_color(draw, box, fill)
    cx, cy, s = center_of(box, 0.7)
    ink = _glyph(fill)
    if item_id in _PATTERN and item_id not in _VALUE:
        _draw_digit(draw, cx, cy, s, _PATTERN[item_id], ink, center_one=item_id == "item_one")
        return
    value = _VALUE[item_id]
    digits = [int(ch) for ch in str(value)]
    if len(digits) == 1:
        _draw_digit(draw, cx, cy, s, _DIGIT[digits[0]], ink)
        return
    # Two-digit numbers sit side by side inside the same sticker circle.
    # A centered 1 is narrower than the other digits, so shift the pair until
    # the ink bounds land on the circle center.
    scale = s * 0.72
    gap = s * 0.38
    left_lo, _left_hi = _digit_x_extent(digits[0], scale, digits[0] == 1)
    _right_lo, right_hi = _digit_x_extent(digits[1], scale, digits[1] == 1)
    ink_left = -gap + left_lo
    ink_right = gap + right_hi
    shift = -(ink_left + ink_right) / 2
    _draw_digit(draw, cx - gap + shift, cy, scale, _DIGIT[digits[0]], ink, center_one=digits[0] == 1)
    _draw_digit(draw, cx + gap + shift, cy, scale, _DIGIT[digits[1]], ink, center_one=digits[1] == 1)


DRAWERS = {
    "item_one": lambda draw, box: draw_number(draw, box, "item_one"),
    "item_two": lambda draw, box: draw_number(draw, box, "item_two"),
    "item_three": lambda draw, box: draw_number(draw, box, "item_three"),
    "item_four": lambda draw, box: draw_number(draw, box, "item_four"),
    "item_five": lambda draw, box: draw_number(draw, box, "item_five"),
    "item_six": lambda draw, box: draw_number(draw, box, "item_six"),
    "item_seven": lambda draw, box: draw_number(draw, box, "item_seven"),
    "item_eight": lambda draw, box: draw_number(draw, box, "item_eight"),
    "item_nine": lambda draw, box: draw_number(draw, box, "item_nine"),
    "item_ten": lambda draw, box: draw_number(draw, box, "item_ten"),
    "item_eleven": lambda draw, box: draw_number(draw, box, "item_eleven"),
    "item_twelve": lambda draw, box: draw_number(draw, box, "item_twelve"),
    "item_thirteen": lambda draw, box: draw_number(draw, box, "item_thirteen"),
    "item_fourteen": lambda draw, box: draw_number(draw, box, "item_fourteen"),
    "item_fifteen": lambda draw, box: draw_number(draw, box, "item_fifteen"),
    "item_sixteen": lambda draw, box: draw_number(draw, box, "item_sixteen"),
    "item_seventeen": lambda draw, box: draw_number(draw, box, "item_seventeen"),
    "item_eighteen": lambda draw, box: draw_number(draw, box, "item_eighteen"),
    "item_nineteen": lambda draw, box: draw_number(draw, box, "item_nineteen"),
    "item_twenty": lambda draw, box: draw_number(draw, box, "item_twenty"),
}
