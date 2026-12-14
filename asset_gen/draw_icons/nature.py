def draw_tree(draw, box):
    from ..recipes.nature import recipe_tree

    recipe_tree(draw, box)


def draw_flower(draw, box):
    from ..recipes.nature import recipe_flower

    recipe_flower(draw, box)


def draw_leaf(draw, box):
    from ..recipes.nature import recipe_leaf

    recipe_leaf(draw, box)


def draw_grass(draw, box):
    from ..recipes.nature import recipe_grass

    recipe_grass(draw, box)


DRAWERS = {
    "item_tree": draw_tree,
    "item_flower": draw_flower,
    "item_leaf": draw_leaf,
    "item_grass": draw_grass,
}
