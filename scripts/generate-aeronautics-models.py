#!/usr/bin/env python3
"""Generate Auram's flight machinery models using vanilla and Create materials."""

import json
from pathlib import Path


MODELS = (Path(__file__).resolve().parents[1]
          / "aeronautics/forge/src/main/resources/assets/aeronautics/models/block")
TEXTURES = {
    "case": "create:block/andesite_casing",
    "brass": "create:block/brass_block",
    "copper": "minecraft:block/cut_copper",
    "steel": "minecraft:block/polished_deepslate",
    "iron": "minecraft:block/iron_block",
    "wood": "minecraft:block/spruce_planks",
    "webbing": "minecraft:block/gray_wool",
    "coal": "minecraft:block/coal_block",
    "fire": "minecraft:block/magma",
    "signal": "minecraft:block/redstone_block",
    "soul": "minecraft:block/warped_wart_block",
    "light": "minecraft:block/glowstone",
    "0": "minecraft:block/white_wool",
    "particle": "create:block/andesite_casing",
}
FACES = ("down", "up", "north", "south", "west", "east")


def box(start, end, texture, rotation=None):
    model = {"from": start, "to": end,
             "faces": {face: {"texture": "#" + texture, "uv": (0, 0, 16, 16)} for face in FACES}}
    if rotation is not None:
        axis, angle = rotation
        model["rotation"] = {"axis": axis, "angle": angle, "origin": (8, 8, 8)}
    return model


def write(model_name, *parts):
    path = MODELS / f"{model_name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    materials = {face["texture"][1:] for part in parts for face in part["faces"].values()}
    textures = {key: value for key, value in TEXTURES.items() if key in materials or key == "particle"}
    path.write_text(json.dumps({"parent": "minecraft:block/block", "textures": textures,
                                "elements": parts}, indent=2) + "\n", encoding="utf-8")


def write_burner():
    foot = box((0, 0, 0), (16, 4, 16), "case")
    hearth = box((1, 4, 1), (15, 7, 15), "steel")
    rails = [box((x, 7, z), (x + 2, 15, z + 2), "iron") for x in (3, 11) for z in (3, 11)]
    rim = [box((3, 14, z), (13, 16, z + 2), "copper") for z in (3, 11)]
    rim += [box((x, 14, 5), (x + 2, 16, 11), "copper") for x in (3, 11)]
    base = [foot, hearth, *rails, *rim]
    for variant, fuel in (("fire", "fire"), ("soulful", "soul"), ("powered", "light")):
        write(f"adjustable_burner/block_{variant}", *base, box((5, 7, 5), (11, 11, 11), fuel))
    write("adjustable_burner/fire", box((5, 7, 5), (11, 11, 11), "fire"))
    write("adjustable_burner/item", *base, box((5, 7, 5), (11, 11, 11), "fire"))
    write("adjustable_burner/redstone_indicator", box((7, 4, 0), (9, 6, 1), "signal"))


def write_bearings():
    base = box((0, 0, 0), (16, 3, 16), "case")
    post = box((4, 3, 4), (12, 12, 12), "steel")
    flange = box((2, 12, 2), (14, 14, 14), "brass")
    wood_plate = box((1, 14, 1), (15, 16, 15), "wood")
    write("propeller_bearing/block", base, post, flange)
    write("propeller_bearing/bearing_plate", wood_plate)
    write("propeller_bearing/item", base, post, flange, wood_plate)

    seat = box((3, 3, 3), (13, 11, 13), "copper")
    plate = box((1, 13, 1), (15, 16, 15), "iron")
    write("gyroscopic_propeller_bearing/block", base, seat)
    write("gyroscopic_propeller_bearing/metal_bearing_plate", plate)
    write("gyroscopic_propeller_bearing/item", base, seat, plate)
    write("gyroscopic_propeller_bearing/piston_head", box((6, 5, 6), (10, 9, 10), "iron"))
    write("gyroscopic_propeller_bearing/piston_pole", box((7, 3, 7), (9, 13, 9), "brass"))


def write_propellers():
    for name, housing, blade in (("wooden", "wood", "wood"), ("andesite", "case", "iron"),
                                  ("smart", "brass", "copper")):
        path = name + "_propeller"
        skirt = box((0, 0, 0), (16, 3, 16), housing)
        pin = box((6, 3, 6), (10, 9, 10), "steel")
        hub = box((5, 7, 5), (11, 11, 11), "brass")
        write(f"{path}/block", skirt, pin)
        for suffix, angle in (("", 22.5), ("_reversed", -22.5)):
            parts = (
                box((-6, 7, 6), (5, 9, 11), blade, ("x", angle)),
                box((11, 7, 5), (22, 9, 10), blade, ("x", -angle)),
                box((6, 7, -6), (11, 9, 5), blade, ("z", -angle)),
                box((5, 7, 11), (10, 9, 22), blade, ("z", angle)),
            )
            write(f"{path}/propeller{suffix}", hub, *parts)
            if not suffix:
                write(f"{path}/item", skirt, pin, hub, *parts)
    write("smart_propeller/hinge", box((2, 4, 6), (14, 9, 10), "steel"),
          box((2, 5, 5), (4, 10, 11), "brass"), box((12, 5, 5), (14, 10, 11), "brass"))


def write_steam_vent():
    foot = box((0, 0, 0), (16, 3, 16), "copper")
    neck = box((4, 3, 4), (12, 12, 12), "steel")
    for name, metal in (("iron", "iron"), ("gold", "brass")):
        rim = box((2, 12, 2), (14, 15, 14), metal)
        outlet = box((5, 15, 5), (11, 16, 11), "coal")
        write(f"steam_vent/block_{name}", foot, neck, rim, outlet)
        if name == "gold":
            write("steam_vent/item", foot, neck, rim, outlet)
    write("steam_vent/redstone", box((7, 4, 3), (9, 6, 4), "signal"))
    write("steam_vent/steam_base", box((6, 15, 6), (10, 16, 10), "iron"))
    write("steam_vent/steam_jet", box((7, 16, 7), (9, 20, 9), "webbing"))


def write_cannon():
    mount = box((0, 0, 0), (16, 6, 16), "case")
    pivot = box((2, 6, 2), (14, 10, 14), "brass")
    for orientation, axis in (("horizontal", "x"), ("vertical", "z")):
        brace = box((3, 3, 3), (13, 8, 13), "steel", (axis, 22.5))
        write(f"mounted_potato_cannon/block_{orientation}", mount, pivot, brace)
        write(f"mounted_potato_cannon/block_{orientation}_powered", mount, pivot, brace,
              box((7, 2, 0), (9, 4, 1), "signal"))
    barrel = [box((x, 11, 5), (x + 1, 27, 11), "copper") for x in (5, 10)]
    barrel += [box((6, 11, z), (10, 27, z + 1), "copper") for z in (5, 10)]
    bellow = box((3, 8, 3), (13, 13, 13), "webbing")
    write("mounted_potato_cannon/partials/barrel", *barrel)
    write("mounted_potato_cannon/partials/bellow", bellow)
    write("mounted_potato_cannon/partials/cog", box((4, 1, 4), (12, 5, 12), "brass"))
    write("mounted_potato_cannon/item", mount, pivot, bellow, *barrel)


def write_encased_shaft():
    wrap = [box((0, 0, 0), (16, 16, 16), "0")]
    for y in (0, 15):
        wrap += [box((5, y, 5), (11, y + 1, 11), "steel"),
                 box((6, y - 0.01, 6), (10, y + 1.01, 10), "iron")]
    write("envelope_encased_shaft/block", *wrap)
    write("envelope_encased_shaft/item", *wrap)


if __name__ == "__main__":
    write_burner()
    write_bearings()
    write_propellers()
    write_steam_vent()
    write_cannon()
    write_encased_shaft()
