def draw_run(draw, box):
    from ..recipes.actions import recipe_run

    recipe_run(draw, box)


def draw_jump(draw, box):
    from ..recipes.actions import recipe_jump

    recipe_jump(draw, box)


def draw_walk(draw, box):
    from ..recipes.actions import recipe_walk

    recipe_walk(draw, box)


def draw_sit(draw, box):
    from ..recipes.actions import recipe_sit

    recipe_sit(draw, box)


def draw_eat(draw, box):
    from ..recipes.actions import recipe_eat

    recipe_eat(draw, box)


def draw_drink(draw, box):
    from ..recipes.actions import recipe_drink

    recipe_drink(draw, box)


def draw_sleep(draw, box):
    from ..recipes.actions import recipe_sleep

    recipe_sleep(draw, box)


def draw_read(draw, box):
    from ..recipes.actions import recipe_read

    recipe_read(draw, box)


def draw_play(draw, box):
    from ..recipes.actions import recipe_play

    recipe_play(draw, box)


def draw_sing(draw, box):
    from ..recipes.actions import recipe_sing

    recipe_sing(draw, box)


def draw_dance(draw, box):
    from ..recipes.actions import recipe_dance

    recipe_dance(draw, box)


def draw_swim(draw, box):
    from ..recipes.actions import recipe_swim

    recipe_swim(draw, box)


DRAWERS = {
    "item_run": draw_run,
    "item_jump": draw_jump,
    "item_walk": draw_walk,
    "item_sit": draw_sit,
    "item_eat": draw_eat,
    "item_drink": draw_drink,
    "item_sleep": draw_sleep,
    "item_read": draw_read,
    "item_play": draw_play,
    "item_sing": draw_sing,
    "item_dance": draw_dance,
    "item_swim": draw_swim,
}
