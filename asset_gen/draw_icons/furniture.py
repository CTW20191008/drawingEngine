def draw_chair(draw, box):
    from ..recipes.furniture import recipe_chair

    recipe_chair(draw, box)


def draw_table(draw, box):
    from ..recipes.furniture import recipe_table

    recipe_table(draw, box)


def draw_bed(draw, box):
    from ..recipes.furniture import recipe_bed

    recipe_bed(draw, box)


def draw_lamp(draw, box):
    from ..recipes.furniture import recipe_lamp

    recipe_lamp(draw, box)


def draw_sofa(draw, box):
    from ..recipes.furniture import recipe_sofa

    recipe_sofa(draw, box)


def draw_desk(draw, box):
    from ..recipes.furniture import recipe_desk

    recipe_desk(draw, box)


def draw_door(draw, box):
    from ..recipes.furniture import recipe_door

    recipe_door(draw, box)


def draw_window(draw, box):
    from ..recipes.furniture import recipe_window

    recipe_window(draw, box)


DRAWERS = {
    "item_chair": draw_chair,
    "item_table": draw_table,
    "item_bed": draw_bed,
    "item_lamp": draw_lamp,
    "item_sofa": draw_sofa,
    "item_desk": draw_desk,
    "item_door": draw_door,
    "item_window": draw_window,
}
