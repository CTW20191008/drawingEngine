def draw_book(draw, box):
    from ..recipes.school import recipe_book

    recipe_book(draw, box)


def draw_pencil(draw, box):
    from ..recipes.school import recipe_pencil

    recipe_pencil(draw, box)


def draw_bag(draw, box):
    from ..recipes.school import recipe_bag

    recipe_bag(draw, box)


def draw_ruler(draw, box):
    from ..recipes.school import recipe_ruler

    recipe_ruler(draw, box)


DRAWERS = {
    "item_book": draw_book,
    "item_pencil": draw_pencil,
    "item_bag": draw_bag,
    "item_ruler": draw_ruler,
}
