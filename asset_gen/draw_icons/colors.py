from ..recipes.colors import recipe_color

DRAWERS = {
    "item_red": lambda draw, box: recipe_color(draw, box, "item_red"),
    "item_blue": lambda draw, box: recipe_color(draw, box, "item_blue"),
    "item_yellow": lambda draw, box: recipe_color(draw, box, "item_yellow"),
    "item_green": lambda draw, box: recipe_color(draw, box, "item_green"),
    "item_purple": lambda draw, box: recipe_color(draw, box, "item_purple"),
    "item_pink": lambda draw, box: recipe_color(draw, box, "item_pink"),
    "item_gray": lambda draw, box: recipe_color(draw, box, "item_gray"),
    "item_brown": lambda draw, box: recipe_color(draw, box, "item_brown"),
}
