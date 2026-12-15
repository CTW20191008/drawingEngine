def draw_hotel(draw, box):
    from ..recipes.places import recipe_hotel

    recipe_hotel(draw, box)


def draw_airport(draw, box):
    from ..recipes.places import recipe_airport

    recipe_airport(draw, box)


def draw_station(draw, box):
    from ..recipes.places import recipe_station

    recipe_station(draw, box)


def draw_hospital(draw, box):
    from ..recipes.places import recipe_hospital

    recipe_hospital(draw, box)


def draw_restaurant(draw, box):
    from ..recipes.places import recipe_restaurant

    recipe_restaurant(draw, box)


def draw_cafe(draw, box):
    from ..recipes.places import recipe_cafe

    recipe_cafe(draw, box)


def draw_mall(draw, box):
    from ..recipes.places import recipe_mall

    recipe_mall(draw, box)


def draw_shop(draw, box):
    from ..recipes.places import recipe_shop

    recipe_shop(draw, box)


def draw_park(draw, box):
    from ..recipes.places import recipe_park

    recipe_park(draw, box)


def draw_museum(draw, box):
    from ..recipes.places import recipe_museum

    recipe_museum(draw, box)


def draw_beach(draw, box):
    from ..recipes.places import recipe_beach

    recipe_beach(draw, box)


def draw_bridge(draw, box):
    from ..recipes.places import recipe_bridge

    recipe_bridge(draw, box)


DRAWERS = {
    "item_hotel": draw_hotel,
    "item_airport": draw_airport,
    "item_station": draw_station,
    "item_hospital": draw_hospital,
    "item_restaurant": draw_restaurant,
    "item_cafe": draw_cafe,
    "item_mall": draw_mall,
    "item_shop": draw_shop,
    "item_park": draw_park,
    "item_museum": draw_museum,
    "item_beach": draw_beach,
    "item_bridge": draw_bridge,
}
