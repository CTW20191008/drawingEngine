def draw_cup(draw, box):
    from ..recipes.kitchen import recipe_cup

    recipe_cup(draw, box)


def draw_bowl(draw, box):
    from ..recipes.kitchen import recipe_bowl

    recipe_bowl(draw, box)


def draw_spoon(draw, box):
    from ..recipes.kitchen import recipe_spoon

    recipe_spoon(draw, box)


def draw_fork(draw, box):
    from ..recipes.kitchen import recipe_fork

    recipe_fork(draw, box)


DRAWERS = {
    "item_cup": draw_cup,
    "item_bowl": draw_bowl,
    "item_spoon": draw_spoon,
    "item_fork": draw_fork,
}
