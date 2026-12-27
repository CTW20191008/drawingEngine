from PIL import Image, ImageDraw

from ..colors import PAPER
from .layout import SCENE_PLACEMENTS, placement_box
from .playground import (
    SCENE_DRAWERS,
    paint_carousel_canopy,
    paint_playground_backdrop,
)

BACKGROUND_IDS = {"item_grass", "item_grass_02", "item_sky", "item_sky_02"}
BACKDROP_ID = "backdrop"


def paint_item_layer(card_id, item_id, size):
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    SCENE_DRAWERS[item_id](
        ImageDraw.Draw(layer),
        placement_box(SCENE_PLACEMENTS[card_id][item_id], size),
    )
    return layer


def _paint_canopy_layer(card_id, size):
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    paint_carousel_canopy(
        ImageDraw.Draw(layer),
        placement_box(SCENE_PLACEMENTS[card_id]["item_carousel"], size),
    )
    return layer


def _paint_backdrop_layer(size):
    image = Image.new("RGB", (size, size), PAPER)
    paint_playground_backdrop(ImageDraw.Draw(image), size)
    return image


def compose_scene_layers(card_id, size):
    layers = [(BACKDROP_ID, _paint_backdrop_layer(size))]
    jobs = []
    for item_id, placement in SCENE_PLACEMENTS[card_id].items():
        if item_id in BACKGROUND_IDS:
            continue
        jobs.append((placement["base"], item_id))
    for _, item_id in sorted(jobs, key=lambda job: job[0]):
        layers.append((item_id, paint_item_layer(card_id, item_id, size)))
    if card_id == "card_scene_02":
        layers.append(("item_carousel", _paint_canopy_layer(card_id, size)))
    return layers


def _destination_image(draw):
    image = getattr(draw, "_image", None)
    if image is None:
        raise RuntimeError("scene compose needs the destination image")
    return image


def _paste_rgba(image, layer):
    # Copy drawn sticker pixels; blending would soften edges versus painting on the RGB park.
    image.paste(layer.convert("RGB"), mask=layer.getchannel("A"))


def paint_scene_from_layers(draw, size, card_id):
    image = _destination_image(draw)
    paint_playground_backdrop(draw, size)
    for item_id, layer in compose_scene_layers(card_id, size)[1:]:
        _paste_rgba(image, layer)
