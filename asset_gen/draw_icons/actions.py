from ..recipes.actions import (
    recipe_dance,
    recipe_drink,
    recipe_eat,
    recipe_jump,
    recipe_play,
    recipe_read,
    recipe_run,
    recipe_sing,
    recipe_sit,
    recipe_sleep,
    recipe_swim,
    recipe_walk,
)

DRAWERS = {
    "item_run": recipe_run,
    "item_jump": recipe_jump,
    "item_walk": recipe_walk,
    "item_sit": recipe_sit,
    "item_eat": recipe_eat,
    "item_drink": recipe_drink,
    "item_sleep": recipe_sleep,
    "item_read": recipe_read,
    "item_play": recipe_play,
    "item_sing": recipe_sing,
    "item_dance": recipe_dance,
    "item_swim": recipe_swim,
}
