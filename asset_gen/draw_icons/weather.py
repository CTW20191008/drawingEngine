def draw_sun(draw, box):
    from ..recipes.weather import recipe_sun

    recipe_sun(draw, box)


def draw_cloud(draw, box):
    from ..recipes.weather import recipe_cloud

    recipe_cloud(draw, box)


def draw_rain(draw, box):
    from ..recipes.weather import recipe_rain

    recipe_rain(draw, box)


def draw_snow(draw, box):
    from ..recipes.weather import recipe_snow

    recipe_snow(draw, box)


DRAWERS = {
    "item_sun": draw_sun,
    "item_cloud": draw_cloud,
    "item_rain": draw_rain,
    "item_snow": draw_snow,
}
