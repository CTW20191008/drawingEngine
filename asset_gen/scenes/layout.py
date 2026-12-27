SCENE_PLACEMENTS = {
    "card_scene_01": {
        "item_climbing_frame": {"cx": 0.50, "base": 0.46, "scale": 0.28},
        "item_swing": {"cx": 0.74, "base": 0.48, "scale": 0.30},
        "item_slide": {"cx": 0.285, "base": 0.62, "scale": 0.40},
        "item_seesaw": {"cx": 0.44, "base": 0.72, "scale": 0.30},
        "item_sandpit": {"cx": 0.70, "base": 0.68, "scale": 0.30},
        "item_spring_rider": {"cx": 0.82, "base": 0.88, "scale": 0.32},
        "item_kid": {"cx": 0.68, "base": 0.74, "scale": 0.22},
        "item_kid_slide": {"cx": 0.305, "base": 0.66, "scale": 0.20},
        "item_kid_swing": {"cx": 0.74, "base": 0.54, "scale": 0.23},
        "item_parent": {"cx": 0.28, "base": 0.90, "scale": 0.34},
        "item_tree": {"cx": 0.09, "base": 0.38, "scale": 0.18},
        "item_tree_02": {"cx": 0.925, "base": 0.36, "scale": 0.155},
        "item_cloud": {"cx": 0.26, "base": 0.16, "scale": 0.22},
        "item_cloud_02": {"cx": 0.70, "base": 0.15, "scale": 0.24},
        "item_grass": {"cx": 0.50, "base": 0.98, "scale": 0.96},
        "item_sky": {"cx": 0.50, "base": 0.30, "scale": 0.96},
    },
    "card_scene_02": {
        "item_roller_coaster": {"cx": 0.30, "base": 0.62, "scale": 0.48},
        "item_carousel": {"cx": 0.74, "base": 0.58, "scale": 0.38},
        "item_spring_rider_02": {"cx": 0.80, "base": 0.88, "scale": 0.34},
        "item_kid_02": {"cx": 0.79, "base": 0.66, "scale": 0.22},
        "item_parent_02": {"cx": 0.22, "base": 0.90, "scale": 0.34},
        "item_playground_keeper": {"cx": 0.52, "base": 0.84, "scale": 0.32},
        "item_tree_03": {"cx": 0.09, "base": 0.38, "scale": 0.18},
        "item_tree_04": {"cx": 0.925, "base": 0.36, "scale": 0.155},
        "item_cloud_03": {"cx": 0.26, "base": 0.16, "scale": 0.22},
        "item_cloud_04": {"cx": 0.70, "base": 0.15, "scale": 0.24},
        "item_grass_02": {"cx": 0.50, "base": 0.98, "scale": 0.96},
        "item_sky_02": {"cx": 0.50, "base": 0.30, "scale": 0.96},
    },
}


def placement_box(placement, size):
    scale = placement["scale"]
    side = size * scale
    cx = size * placement["cx"]
    base = size * placement["base"]
    return (cx - side / 2, base - side, side, side)
