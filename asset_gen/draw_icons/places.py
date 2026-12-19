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


def draw_school(draw, box):
    from ..recipes.places import recipe_school

    recipe_school(draw, box)


def draw_library(draw, box):
    from ..recipes.places import recipe_library

    recipe_library(draw, box)


def draw_bank(draw, box):
    from ..recipes.places import recipe_bank

    recipe_bank(draw, box)


def draw_house(draw, box):
    from ..recipes.places import recipe_house

    recipe_house(draw, box)


def draw_church(draw, box):
    from ..recipes.places import recipe_church

    recipe_church(draw, box)


def draw_tower(draw, box):
    from ..recipes.places import recipe_tower

    recipe_tower(draw, box)


def draw_castle(draw, box):
    from ..recipes.places import recipe_castle

    recipe_castle(draw, box)


def draw_factory(draw, box):
    from ..recipes.places import recipe_factory

    recipe_factory(draw, box)


def draw_stadium(draw, box):
    from ..recipes.places import recipe_stadium

    recipe_stadium(draw, box)


def draw_cinema(draw, box):
    from ..recipes.places import recipe_cinema

    recipe_cinema(draw, box)


def draw_theater(draw, box):
    from ..recipes.places import recipe_theater

    recipe_theater(draw, box)


def draw_zoo(draw, box):
    from ..recipes.places import recipe_zoo

    recipe_zoo(draw, box)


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
    "item_school": draw_school,
    "item_library": draw_library,
    "item_bank": draw_bank,
    "item_house": draw_house,
    "item_church": draw_church,
    "item_tower": draw_tower,
    "item_castle": draw_castle,
    "item_factory": draw_factory,
    "item_stadium": draw_stadium,
    "item_cinema": draw_cinema,
    "item_theater": draw_theater,
    "item_zoo": draw_zoo,
}
