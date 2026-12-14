def draw_hat(draw, box):
    from ..recipes.clothes import recipe_hat

    recipe_hat(draw, box)


def draw_shirt(draw, box):
    from ..recipes.clothes import recipe_shirt

    recipe_shirt(draw, box)


def draw_shoe(draw, box):
    from ..recipes.clothes import recipe_shoe

    recipe_shoe(draw, box)


def draw_sock(draw, box):
    from ..recipes.clothes import recipe_sock

    recipe_sock(draw, box)


DRAWERS = {
    "item_hat": draw_hat,
    "item_shirt": draw_shirt,
    "item_shoe": draw_shoe,
    "item_sock": draw_sock,
}
