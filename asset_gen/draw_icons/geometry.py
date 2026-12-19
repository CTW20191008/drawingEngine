from ..recipes.geometry import recipe_line, recipe_point, recipe_solid, recipe_surface

DRAWERS = {
    "item_point": recipe_point,
    "item_line": recipe_line,
    "item_surface": recipe_surface,
    "item_solid": recipe_solid,
}
