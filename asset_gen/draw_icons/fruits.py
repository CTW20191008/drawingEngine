import random

from ..colors import FILLS, INK
from ..draw_common import center_of, draw_shadow, mix, sticker_circle


def draw_apple(draw, box):
    cx, cy, s = center_of(box, 0.64)
    fill = FILLS["item_apple"]
    dark = mix(fill, INK, 0.28)
    draw_shadow(draw, cx, cy + s * 0.08, s * 0.92)
    draw.ellipse([cx - s, cy - s * 0.82, cx + s, cy + s], fill=fill, outline=dark, width=5)
    draw.ellipse(
        [cx - s * 0.72, cy - s * 0.5, cx - s * 0.16, cy + s * 0.02],
        fill=mix(fill, (255, 255, 255), 0.48),
    )
    stem_top = (cx + s * 0.1, cy - s * 1.18)
    draw.line([(cx, cy - s * 0.78), stem_top], fill=(110, 68, 40), width=max(4, int(s * 0.07)))
    draw.polygon(
        [
            (cx + s * 0.02, cy - s * 1.02),
            (cx + s * 0.62, cy - s * 1.22),
            (cx + s * 0.46, cy - s * 0.7),
        ],
        fill=(46, 140, 78),
        outline=(24, 90, 50),
    )
    draw.line(
        [(cx + s * 0.08, cy - s * 0.98), (cx + s * 0.5, cy - s * 0.96)],
        fill=(24, 90, 50),
        width=max(2, int(s * 0.03)),
    )

def draw_banana(draw, box):
    from ..recipes.fruits import recipe_banana
    recipe_banana(draw, box)

def draw_orange(draw, box):
    cx, cy, s = center_of(box, 0.7)
    fill = FILLS["item_orange"]
    draw_shadow(draw, cx, cy, s)
    sticker_circle(draw, cx, cy, s, fill)
    leaf = (46, 140, 78)
    draw.polygon(
        [
            (cx - s * 0.02, cy - s * 0.92),
            (cx + s * 0.42, cy - s * 1.18),
            (cx + s * 0.28, cy - s * 0.7),
        ],
        fill=leaf,
        outline=(28, 92, 54),
    )
    rng = random.Random(3)
    for _ in range(8):
        ox = cx + rng.uniform(-s * 0.45, s * 0.45)
        oy = cy + rng.uniform(-s * 0.4, s * 0.45)
        dot = mix(fill, INK, 0.18)
        draw.ellipse([ox, oy, ox + s * 0.06, oy + s * 0.06], fill=dot)

def draw_grape(draw, box):
    cx, cy, s = center_of(box, 0.86)
    fill = FILLS["item_grape"]
    dark = mix(fill, INK, 0.25)
    points = [
        (0, 0.42),
        (-0.28, 0.18),
        (0.28, 0.18),
        (-0.48, -0.08),
        (0, -0.08),
        (0.48, -0.08),
        (-0.22, -0.36),
        (0.22, -0.36),
        (0, -0.58),
    ]
    radius = s * 0.24
    for px, py in points:
        sticker_circle(draw, cx + px * s, cy + py * s, radius, fill if (px + py) > -0.2 else dark)
    draw.line([(cx, cy - s * 0.78), (cx, cy - s * 1.05)], fill=(92, 58, 36), width=4)
    draw.ellipse([cx, cy - s * 1.12, cx + s * 0.32, cy - s * 0.78], fill=(46, 140, 78))

def draw_strawberry(draw, box):
    from ..recipes.fruits import recipe_strawberry
    recipe_strawberry(draw, box)

def draw_watermelon(draw, box):
    from ..recipes.fruits import recipe_watermelon
    recipe_watermelon(draw, box)

def draw_peach(draw, box):
    from ..recipes.fruits import recipe_peach
    recipe_peach(draw, box)

def draw_pear(draw, box):
    from ..recipes.fruits import recipe_pear
    recipe_pear(draw, box)

def draw_cherry(draw, box):
    from ..recipes.fruits import recipe_cherry
    recipe_cherry(draw, box)

def draw_lemon(draw, box):
    from ..recipes.fruits import recipe_lemon
    recipe_lemon(draw, box)

def draw_mango(draw, box):
    from ..recipes.fruits import recipe_mango
    recipe_mango(draw, box)

def draw_pineapple(draw, box):
    from ..recipes.fruits import recipe_pineapple
    recipe_pineapple(draw, box)

def draw_kiwi(draw, box):
    from ..recipes.fruits import recipe_kiwi
    recipe_kiwi(draw, box)

def draw_plum(draw, box):
    from ..recipes.fruits import recipe_plum
    recipe_plum(draw, box)

def draw_berry(draw, box):
    from ..recipes.fruits import recipe_berry
    recipe_berry(draw, box)

def draw_coconut(draw, box):
    from ..recipes.fruits import recipe_coconut
    recipe_coconut(draw, box)

DRAWERS = {
    "item_apple": draw_apple,
    "item_banana": draw_banana,
    "item_orange": draw_orange,
    "item_grape": draw_grape,
    "item_strawberry": draw_strawberry,
    "item_watermelon": draw_watermelon,
    "item_peach": draw_peach,
    "item_pear": draw_pear,
    "item_cherry": draw_cherry,
    "item_lemon": draw_lemon,
    "item_mango": draw_mango,
    "item_pineapple": draw_pineapple,
    "item_kiwi": draw_kiwi,
    "item_plum": draw_plum,
    "item_berry": draw_berry,
    "item_coconut": draw_coconut,
}
