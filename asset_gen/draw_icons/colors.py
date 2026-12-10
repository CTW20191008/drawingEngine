from ..colors import FILLS
from ..draw_common import draw_color

DRAWERS = {
    "item_red": lambda draw, box: draw_color(draw, box, FILLS["item_red"]),
    "item_blue": lambda draw, box: draw_color(draw, box, FILLS["item_blue"]),
    "item_yellow": lambda draw, box: draw_color(draw, box, FILLS["item_yellow"]),
    "item_green": lambda draw, box: draw_color(draw, box, FILLS["item_green"]),
    "item_purple": lambda draw, box: draw_color(draw, box, FILLS["item_purple"]),
    "item_pink": lambda draw, box: draw_color(draw, box, FILLS["item_pink"]),
    "item_gray": lambda draw, box: draw_color(draw, box, FILLS["item_gray"]),
    "item_brown": lambda draw, box: draw_color(draw, box, FILLS["item_brown"]),
}
