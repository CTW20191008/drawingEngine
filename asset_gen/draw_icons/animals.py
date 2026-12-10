from ..colors import FILLS, INK
from ..draw_common import center_of, mix


def draw_cat(draw, box):
    cx, cy, s = center_of(box, 0.78)
    fur = FILLS["item_cat"]
    dark = mix(fur, INK, 0.25)
    inner = (244, 176, 166)
    draw.polygon(
        [(cx - s * 0.55, cy - s * 0.05), (cx - s * 0.32, cy - s * 0.95), (cx - s * 0.02, cy - s * 0.18)],
        fill=fur,
        outline=dark,
    )
    draw.polygon(
        [(cx + s * 0.55, cy - s * 0.05), (cx + s * 0.32, cy - s * 0.95), (cx + s * 0.02, cy - s * 0.18)],
        fill=fur,
        outline=dark,
    )
    draw.polygon(
        [(cx - s * 0.42, cy - s * 0.08), (cx - s * 0.28, cy - s * 0.62), (cx - s * 0.12, cy - s * 0.16)],
        fill=inner,
    )
    draw.polygon(
        [(cx + s * 0.42, cy - s * 0.08), (cx + s * 0.28, cy - s * 0.62), (cx + s * 0.12, cy - s * 0.16)],
        fill=inner,
    )
    draw.ellipse([cx - s * 0.62, cy - s * 0.42, cx + s * 0.62, cy + s * 0.62], fill=fur, outline=dark, width=4)
    draw.ellipse([cx - s * 0.34, cy - s * 0.08, cx - s * 0.08, cy + s * 0.22], fill=INK)
    draw.ellipse([cx + s * 0.08, cy - s * 0.08, cx + s * 0.34, cy + s * 0.22], fill=INK)
    draw.ellipse([cx - s * 0.26, cy - s * 0.02, cx - s * 0.16, cy + s * 0.1], fill=(255, 248, 240))
    draw.ellipse([cx + s * 0.16, cy - s * 0.02, cx + s * 0.26, cy + s * 0.1], fill=(255, 248, 240))
    draw.polygon(
        [(cx, cy + s * 0.18), (cx - s * 0.1, cy + s * 0.32), (cx + s * 0.1, cy + s * 0.32)],
        fill=(214, 112, 122),
    )
    for side in (-1, 1):
        for offset in (0.08, 0.2, 0.32):
            draw.line(
                [(cx + side * s * 0.12, cy + s * offset), (cx + side * s * 0.72, cy + s * (offset - 0.08))],
                fill=INK,
                width=3,
            )

def draw_dog(draw, box):
    cx, cy, s = center_of(box, 0.8)
    fur = FILLS["item_dog"]
    dark = mix(fur, INK, 0.28)
    draw.ellipse([cx - s * 0.95, cy - s * 0.15, cx - s * 0.25, cy + s * 0.72], fill=fur, outline=dark, width=4)
    draw.ellipse([cx + s * 0.25, cy - s * 0.15, cx + s * 0.95, cy + s * 0.72], fill=fur, outline=dark, width=4)
    draw.ellipse([cx - s * 0.58, cy - s * 0.48, cx + s * 0.58, cy + s * 0.62], fill=fur, outline=dark, width=4)
    draw.ellipse([cx - s * 0.28, cy + s * 0.02, cx + s * 0.28, cy + s * 0.48], fill=(244, 214, 186))
    draw.ellipse([cx - s * 0.22, cy - s * 0.12, cx - s * 0.02, cy + s * 0.12], fill=INK)
    draw.ellipse([cx + s * 0.02, cy - s * 0.12, cx + s * 0.22, cy + s * 0.12], fill=INK)
    draw.ellipse([cx - s * 0.08, cy + s * 0.16, cx + s * 0.08, cy + s * 0.32], fill=INK)
    draw.ellipse([cx - s * 0.16, cy + s * 0.3, cx + s * 0.16, cy + s * 0.5], fill=(214, 96, 110))

def draw_bird(draw, box):
    cx, cy, s = center_of(box, 0.82)
    body = FILLS["item_bird"]
    dark = mix(body, INK, 0.3)
    belly = mix(body, (255, 248, 236), 0.72)
    draw.polygon(
        [(cx - s * 0.15, cy - s * 0.05), (cx - s * 0.85, cy - s * 0.28), (cx - s * 0.72, cy + s * 0.08), (cx - s * 0.2, cy + s * 0.12)],
        fill=dark,
    )
    draw.ellipse([cx - s * 0.42, cy - s * 0.28, cx + s * 0.62, cy + s * 0.48], fill=body, outline=dark, width=4)
    draw.ellipse([cx - s * 0.05, cy - s * 0.02, cx + s * 0.48, cy + s * 0.42], fill=belly)
    draw.ellipse([cx + s * 0.28, cy - s * 0.72, cx + s * 0.78, cy - s * 0.12], fill=body, outline=dark, width=4)
    draw.polygon(
        [(cx + s * 0.7, cy - s * 0.48), (cx + s * 1.05, cy - s * 0.38), (cx + s * 0.7, cy - s * 0.28)],
        fill=(232, 164, 54),
    )
    draw.ellipse([cx + s * 0.48, cy - s * 0.58, cx + s * 0.62, cy - s * 0.42], fill=INK)
    draw.ellipse([cx + s * 0.52, cy - s * 0.55, cx + s * 0.57, cy - s * 0.48], fill=(255, 248, 240))
    draw.ellipse([cx - s * 0.05, cy - s * 0.22, cx + s * 0.38, cy + s * 0.12], fill=mix(body, (255, 255, 255), 0.25))
    draw.line([(cx + s * 0.42, cy + s * 0.48), (cx + s * 0.32, cy + s * 0.78)], fill=dark, width=4)
    draw.line([(cx + s * 0.55, cy + s * 0.46), (cx + s * 0.62, cy + s * 0.78)], fill=dark, width=4)

def draw_fish(draw, box):
    cx, cy, s = center_of(box, 0.86)
    body = FILLS["item_fish"]
    dark = mix(body, INK, 0.28)
    draw.polygon(
        [(cx - s * 0.35, cy), (cx - s * 0.95, cy - s * 0.38), (cx - s * 0.95, cy + s * 0.38)],
        fill=dark,
    )
    draw.ellipse([cx - s * 0.55, cy - s * 0.38, cx + s * 0.72, cy + s * 0.38], fill=body, outline=dark, width=4)
    draw.polygon([(cx + s * 0.05, cy - s * 0.36), (cx + s * 0.28, cy - s * 0.68), (cx + s * 0.42, cy - s * 0.2)], fill=dark)
    draw.polygon([(cx - s * 0.05, cy + s * 0.28), (cx + s * 0.18, cy + s * 0.58), (cx + s * 0.32, cy + s * 0.22)], fill=dark)
    draw.ellipse([cx + s * 0.28, cy - s * 0.12, cx + s * 0.48, cy + s * 0.1], fill=(255, 248, 240))
    draw.ellipse([cx + s * 0.36, cy - s * 0.04, cx + s * 0.46, cy + s * 0.06], fill=INK)
    draw.arc([cx - s * 0.2, cy - s * 0.22, cx + s * 0.15, cy + s * 0.28], 300, 70, fill=mix(body, (255, 255, 255), 0.45), width=6)

def draw_rabbit(draw, box):
    cx, cy, s = center_of(box, 0.72)
    fur = FILLS["item_rabbit"]
    dark = mix(fur, INK, 0.28)
    inner = (244, 176, 186)
    for side in (-1, 1):
        draw.ellipse(
            [cx + side * s * 0.28 - s * 0.16, cy - s * 1.15, cx + side * s * 0.28 + s * 0.16, cy - s * 0.05],
            fill=fur,
            outline=dark,
            width=4,
        )
        draw.ellipse(
            [cx + side * s * 0.28 - s * 0.08, cy - s * 0.95, cx + side * s * 0.28 + s * 0.08, cy - s * 0.18],
            fill=inner,
        )
    draw.ellipse([cx - s * 0.58, cy - s * 0.42, cx + s * 0.58, cy + s * 0.62], fill=fur, outline=dark, width=4)
    draw.ellipse([cx - s * 0.28, cy - s * 0.08, cx - s * 0.08, cy + s * 0.16], fill=INK)
    draw.ellipse([cx + s * 0.08, cy - s * 0.08, cx + s * 0.28, cy + s * 0.16], fill=INK)
    draw.ellipse([cx - s * 0.1, cy + s * 0.18, cx + s * 0.1, cy + s * 0.34], fill=(214, 112, 122))
    draw.arc([cx - s * 0.22, cy + s * 0.28, cx + s * 0.22, cy + s * 0.52], 20, 160, fill=INK, width=3)

def draw_bear(draw, box):
    cx, cy, s = center_of(box, 0.78)
    fur = FILLS["item_bear"]
    dark = mix(fur, INK, 0.28)
    snout = (232, 206, 172)
    draw.ellipse([cx - s * 0.72, cy - s * 0.78, cx - s * 0.22, cy - s * 0.22], fill=fur, outline=dark, width=4)
    draw.ellipse([cx + s * 0.22, cy - s * 0.78, cx + s * 0.72, cy - s * 0.22], fill=fur, outline=dark, width=4)
    draw.ellipse([cx - s * 0.62, cy - s * 0.42, cx + s * 0.62, cy + s * 0.62], fill=fur, outline=dark, width=4)
    draw.ellipse([cx - s * 0.32, cy + s * 0.02, cx + s * 0.32, cy + s * 0.48], fill=snout, outline=dark, width=3)
    draw.ellipse([cx - s * 0.22, cy - s * 0.08, cx - s * 0.02, cy + s * 0.14], fill=INK)
    draw.ellipse([cx + s * 0.02, cy - s * 0.08, cx + s * 0.22, cy + s * 0.14], fill=INK)
    draw.ellipse([cx - s * 0.1, cy + s * 0.16, cx + s * 0.1, cy + s * 0.32], fill=INK)

def draw_lion(draw, box):
    cx, cy, s = center_of(box, 0.7)
    mane = (186, 112, 36)
    face = FILLS["item_lion"]
    dark = mix(face, INK, 0.28)
    draw.ellipse([cx - s * 1.05, cy - s * 1.0, cx + s * 1.05, cy + s * 1.0], fill=mane, outline=dark, width=4)
    draw.ellipse([cx - s * 0.58, cy - s * 0.48, cx + s * 0.58, cy + s * 0.58], fill=face, outline=dark, width=4)
    draw.ellipse([cx - s * 0.26, cy - s * 0.08, cx - s * 0.04, cy + s * 0.16], fill=INK)
    draw.ellipse([cx + s * 0.04, cy - s * 0.08, cx + s * 0.26, cy + s * 0.16], fill=INK)
    draw.polygon([(cx, cy + s * 0.18), (cx - s * 0.1, cy + s * 0.32), (cx + s * 0.1, cy + s * 0.32)], fill=(196, 96, 72))
    draw.arc([cx - s * 0.28, cy + s * 0.22, cx + s * 0.28, cy + s * 0.5], 15, 165, fill=INK, width=3)

def draw_elephant(draw, box):
    cx, cy, s = center_of(box, 0.78)
    hide = FILLS["item_elephant"]
    dark = mix(hide, INK, 0.3)
    draw.ellipse([cx - s * 0.7, cy - s * 0.55, cx + s * 0.7, cy + s * 0.55], fill=hide, outline=dark, width=4)
    draw.ellipse([cx - s * 0.95, cy - s * 0.35, cx - s * 0.45, cy + s * 0.25], fill=hide, outline=dark, width=4)
    draw.ellipse([cx + s * 0.45, cy - s * 0.35, cx + s * 0.95, cy + s * 0.25], fill=hide, outline=dark, width=4)
    draw.polygon(
        [
            (cx - s * 0.08, cy + s * 0.2),
            (cx + s * 0.12, cy + s * 0.15),
            (cx + s * 0.05, cy + s * 0.95),
            (cx - s * 0.18, cy + s * 0.9),
        ],
        fill=hide,
        outline=dark,
    )
    draw.ellipse([cx - s * 0.22, cy - s * 0.12, cx - s * 0.02, cy + s * 0.12], fill=INK)
    draw.ellipse([cx + s * 0.02, cy - s * 0.12, cx + s * 0.22, cy + s * 0.12], fill=INK)

def draw_cow(draw, box):
    from ..recipes.animals import recipe_cow
    recipe_cow(draw, box)

def draw_pig(draw, box):
    from ..recipes.animals import recipe_pig
    recipe_pig(draw, box)

def draw_horse(draw, box):
    from ..recipes.animals import recipe_horse
    recipe_horse(draw, box)

def draw_duck(draw, box):
    from ..recipes.animals import recipe_duck
    recipe_duck(draw, box)

def draw_whale(draw, box):
    from ..recipes.animals import recipe_whale
    recipe_whale(draw, box)

def draw_shark(draw, box):
    from ..recipes.animals import recipe_shark
    recipe_shark(draw, box)

def draw_dolphin(draw, box):
    from ..recipes.animals import recipe_dolphin
    recipe_dolphin(draw, box)

def draw_seal(draw, box):
    from ..recipes.animals import recipe_seal
    recipe_seal(draw, box)

def draw_crab(draw, box):
    from ..recipes.animals import recipe_crab
    recipe_crab(draw, box)

def draw_turtle(draw, box):
    from ..recipes.animals import recipe_turtle
    recipe_turtle(draw, box)

def draw_octopus(draw, box):
    from ..recipes.animals import recipe_octopus
    recipe_octopus(draw, box)

def draw_starfish(draw, box):
    from ..recipes.animals import recipe_starfish
    recipe_starfish(draw, box)

DRAWERS = {
    "item_cat": draw_cat,
    "item_dog": draw_dog,
    "item_bird": draw_bird,
    "item_fish": draw_fish,
    "item_rabbit": draw_rabbit,
    "item_bear": draw_bear,
    "item_lion": draw_lion,
    "item_elephant": draw_elephant,
    "item_cow": draw_cow,
    "item_pig": draw_pig,
    "item_horse": draw_horse,
    "item_duck": draw_duck,
    "item_whale": draw_whale,
    "item_shark": draw_shark,
    "item_dolphin": draw_dolphin,
    "item_seal": draw_seal,
    "item_crab": draw_crab,
    "item_turtle": draw_turtle,
    "item_octopus": draw_octopus,
    "item_starfish": draw_starfish,
}
