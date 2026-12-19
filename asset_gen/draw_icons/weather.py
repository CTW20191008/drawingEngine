from ..recipes.weather import recipe_cloud, recipe_rain, recipe_snow, recipe_sun

DRAWERS = {
    "item_sun": recipe_sun,
    "item_cloud": recipe_cloud,
    "item_rain": recipe_rain,
    "item_snow": recipe_snow,
}
