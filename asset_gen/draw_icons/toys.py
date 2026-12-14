def draw_ball(draw, box):
    from ..recipes.toys import recipe_ball

    recipe_ball(draw, box)


def draw_kite(draw, box):
    from ..recipes.toys import recipe_kite

    recipe_kite(draw, box)


def draw_balloon(draw, box):
    from ..recipes.toys import recipe_balloon

    recipe_balloon(draw, box)


def draw_robot(draw, box):
    from ..recipes.toys import recipe_robot

    recipe_robot(draw, box)


DRAWERS = {
    "item_ball": draw_ball,
    "item_kite": draw_kite,
    "item_balloon": draw_balloon,
    "item_robot": draw_robot,
}
