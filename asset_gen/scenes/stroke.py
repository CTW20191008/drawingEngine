from ..primitives.capsule import capsule_between as _capsule_between


def scene_capsule_between(draw, cell, p0, p1, thickness, fill, outline=True):
    _capsule_between(draw, cell, p0, p1, thickness, fill, outline=outline, outward=True)
