"""Common primitives for the generated Forge block models."""

import json


FACES = ("down", "up", "north", "south", "west", "east")


def box(start, end, texture, rotation=None):
    model = {"from": start, "to": end,
             "faces": {face: {"texture": "#" + texture, "uv": (0, 0, 16, 16)} for face in FACES}}
    if rotation is not None:
        axis, angle = rotation
        model["rotation"] = {"axis": axis, "angle": angle, "origin": (8, 8, 8)}
    return model


def write_block(path, textures, parts, *, display=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    materials = {face["texture"][1:] for part in parts for face in part["faces"].values()}
    selected = {key: value for key, value in textures.items() if key in materials or key == "particle"}
    model = {"parent": "minecraft:block/block", "textures": selected, "elements": parts}
    if display is not None:
        model["display"] = display
    path.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
