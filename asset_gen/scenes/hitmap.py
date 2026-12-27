from PIL import Image

from ..colors import MAIN_SIZE, RENDER_SCALE
from .layers import compose_scene_layers
from .playground import GRASS, SKY

SCENE_HIT_ITEMS = {
    "card_scene_01": [
        "item_slide", "item_swing", "item_seesaw", "item_climbing_frame",
        "item_sandpit", "item_spring_rider", "item_kid", "item_parent",
        "item_kid_slide", "item_kid_swing", "item_tree", "item_tree_02",
        "item_cloud", "item_cloud_02", "item_grass", "item_sky",
    ],
    "card_scene_02": [
        "item_carousel", "item_roller_coaster", "item_spring_rider_02",
        "item_playground_keeper", "item_kid_02", "item_parent_02",
        "item_tree_03", "item_tree_04", "item_cloud_03", "item_cloud_04",
        "item_grass_02", "item_sky_02",
    ],
}

BACKGROUND_INDEX = {
    "card_scene_01": {"sky": "item_sky", "grass": "item_grass"},
    "card_scene_02": {"sky": "item_sky_02", "grass": "item_grass_02"},
}


def scene_hit_ids(card_id):
    return {index: item_id for index, item_id in enumerate(SCENE_HIT_ITEMS[card_id], start=1)}


def _index_by_item(card_id):
    return {item_id: index for index, item_id in scene_hit_ids(card_id).items()}


def _compose_hi(card_id, size):
    ids = _index_by_item(card_id)
    layers = compose_scene_layers(card_id, size)
    _, backdrop = layers[0]
    hit = Image.new("L", (size, size), 0)
    backdrop_px = backdrop.load()
    hit_px = hit.load()
    sky = ids[BACKGROUND_INDEX[card_id]["sky"]]
    grass = ids[BACKGROUND_INDEX[card_id]["grass"]]
    for y in range(size):
        for x in range(size):
            color = backdrop_px[x, y]
            if color == SKY:
                hit_px[x, y] = sky
            elif color == GRASS:
                hit_px[x, y] = grass
    for item_id, layer in layers[1:]:
        alpha = layer.getchannel("A").load()
        index = ids[item_id]
        for y in range(size):
            for x in range(size):
                if alpha[x, y] > 0:
                    hit_px[x, y] = index
    return hit


def compose_scene_hitmap(card_id, size=MAIN_SIZE):
    hi = _compose_hi(card_id, size * RENDER_SCALE)
    small = hi.resize((size, size), Image.Resampling.NEAREST)
    palette = []
    for index in range(256):
        palette.extend((index, 0, 0) if index else (0, 0, 0))
    out = Image.new("P", (size, size))
    out.putpalette(palette)
    out.putdata(list(small.getdata()))
    frame = int(round(size * 0.022 + size * 0.012))
    px = out.load()
    for y in range(size):
        for x in range(size):
            if x < frame or y < frame or x >= size - frame or y >= size - frame:
                px[x, y] = 0
    return out


def draw_scene_hitmap(card):
    return compose_scene_hitmap(card["cardId"], MAIN_SIZE)


def save_hitmap(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG", optimize=True)
    return path
