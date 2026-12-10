from ..colors import FILLS, INK
from ..draw_common import center_of, draw_shadow, mix


def _edge(fill):
    return mix(fill, INK, 0.36)


def _stroke(s):
    return max(4, int(s * 0.045))


def draw_eye(draw, box):
    cx, cy, s = center_of(box, 0.78)
    iris = FILLS["item_eye"]
    dark = _edge(iris)
    white = (252, 248, 242)
    draw_shadow(draw, cx, cy + s * 0.08, s * 0.9)
    draw.ellipse([cx - s, cy - s * 0.58, cx + s, cy + s * 0.58], fill=white, outline=dark, width=_stroke(s))
    draw.ellipse([cx - s * 0.42, cy - s * 0.42, cx + s * 0.42, cy + s * 0.42], fill=iris, outline=dark, width=4)
    draw.ellipse([cx - s * 0.18, cy - s * 0.18, cx + s * 0.18, cy + s * 0.18], fill=INK)
    draw.ellipse([cx - s * 0.02, cy - s * 0.22, cx + s * 0.14, cy - s * 0.04], fill=white)


def draw_ear(draw, box):
    cx, cy, s = center_of(box, 0.8)
    fill = FILLS["item_ear"]
    dark = _edge(fill)
    canal = (196, 108, 104)
    w = _stroke(s)
    draw.arc([cx - s * 0.7, cy - s, cx + s * 0.55, cy + s * 0.95], 60, 300, fill=dark, width=max(14, int(s * 0.42)))
    draw.arc([cx - s * 0.48, cy - s * 0.72, cx + s * 0.32, cy + s * 0.68], 70, 290, fill=fill, width=max(10, int(s * 0.22)))
    draw.arc([cx - s * 0.22, cy - s * 0.35, cx + s * 0.28, cy + s * 0.42], 80, 280, fill=canal, width=max(6, int(s * 0.1)))
    draw.ellipse([cx - s * 0.08, cy + s * 0.38, cx + s * 0.38, cy + s * 0.82], fill=fill, outline=dark, width=w)


def draw_hand(draw, box):
    from ..recipes.body import recipe_hand

    recipe_hand(draw, box)


def draw_foot(draw, box):
    from ..recipes.body import recipe_foot

    recipe_foot(draw, box)


def draw_nose(draw, box):
    cx, cy, s = center_of(box, 0.72)
    fill = FILLS["item_nose"]
    dark = _edge(fill)
    w = _stroke(s)
    draw.polygon(
        [(cx, cy - s), (cx + s * 0.62, cy + s * 0.42), (cx - s * 0.62, cy + s * 0.42)],
        fill=fill,
        outline=dark,
        width=w,
    )
    draw.ellipse([cx - s * 0.5, cy + s * 0.18, cx - s * 0.08, cy + s * 0.62], fill=dark)
    draw.ellipse([cx + s * 0.08, cy + s * 0.18, cx + s * 0.5, cy + s * 0.62], fill=dark)
    draw.line([(cx - s * 0.06, cy - s * 0.55), (cx - s * 0.16, cy + s * 0.15)], fill=mix(fill, (255, 255, 255), 0.45), width=4)


def draw_mouth(draw, box):
    cx, cy, s = center_of(box, 0.78)
    lip = FILLS["item_mouth"]
    dark = _edge(lip)
    w = _stroke(s)
    draw_shadow(draw, cx, cy + s * 0.15, s * 0.9)
    draw.ellipse([cx - s, cy - s * 0.42, cx + s, cy + s * 0.55], fill=lip, outline=dark, width=w)
    draw.ellipse([cx - s * 0.62, cy - s * 0.02, cx + s * 0.62, cy + s * 0.4], fill=(92, 36, 44))
    draw.arc([cx - s * 0.72, cy - s * 0.48, cx + s * 0.72, cy + s * 0.12], 200, 340, fill=mix(lip, (255, 255, 255), 0.4), width=5)


def draw_arm(draw, box):
    from ..recipes.body import recipe_arm

    recipe_arm(draw, box)


def draw_leg(draw, box):
    from ..recipes.body import recipe_leg

    recipe_leg(draw, box)


DRAWERS = {
    "item_eye": draw_eye,
    "item_ear": draw_ear,
    "item_hand": draw_hand,
    "item_foot": draw_foot,
    "item_nose": draw_nose,
    "item_mouth": draw_mouth,
    "item_arm": draw_arm,
    "item_leg": draw_leg,
}
