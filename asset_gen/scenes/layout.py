SCENE_LAYOUTS = {
    "card_scene_01": {
        "item_slide": {"shape": "rect", "x": 7, "y": 8, "width": 28, "height": 34},
        "item_climbing_frame": {"shape": "rect", "x": 37, "y": 8, "width": 28, "height": 34},
        "item_swing": {"shape": "rect", "x": 67, "y": 8, "width": 26, "height": 34},
        "item_seesaw": {"shape": "rect", "x": 7, "y": 45, "width": 28, "height": 26},
        "item_sandpit": {"shape": "rect", "x": 37, "y": 45, "width": 28, "height": 26},
        "item_spring_rider": {"shape": "rect", "x": 67, "y": 45, "width": 26, "height": 26},
        "item_kid": {"shape": "rect", "x": 10, "y": 74, "width": 20, "height": 18},
        "item_parent": {"shape": "rect", "x": 70, "y": 74, "width": 20, "height": 18},
    },
    "card_scene_02": {
        "item_roller_coaster": {"shape": "rect", "x": 7, "y": 8, "width": 52, "height": 32},
        "item_carousel": {"shape": "rect", "x": 62, "y": 8, "width": 31, "height": 36},
        "item_spring_rider_02": {"shape": "rect", "x": 7, "y": 44, "width": 22, "height": 26},
        "item_kid_02": {"shape": "rect", "x": 32, "y": 44, "width": 18, "height": 24},
        "item_parent_02": {"shape": "rect", "x": 52, "y": 46, "width": 18, "height": 22},
        "item_playground_keeper": {"shape": "rect", "x": 73, "y": 46, "width": 20, "height": 24},
    },
}


def scene_hotspots(card_id):
    return {item_id: dict(box) for item_id, box in SCENE_LAYOUTS[card_id].items()}
