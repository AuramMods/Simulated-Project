#!/usr/bin/env python3
"""Generate Auram's Simulated transmission, controls, and suspension meshes."""

from pathlib import Path

from minecraft_model_shapes import box, write_block


MODELS = (Path(__file__).resolve().parents[1]
          / "simulated/forge/src/main/resources/assets/simulated/models/block")
TEXTURES = {
    "case": "create:block/andesite_casing",
    "steel": "minecraft:block/polished_deepslate",
    "iron": "minecraft:block/iron_block",
    "brass": "create:block/brass_block",
    "wood": "minecraft:block/oak_planks",
    "signal": "minecraft:block/redstone_block",
    "particle": "create:block/andesite_casing",
}


def write(name, *parts):
    write_block(MODELS / f"{name}.json", TEXTURES, parts)


def cog(y_min, y_max, radius, metal):
    core = box((8 - radius + 2, y_min, 8 - radius + 2), (8 + radius - 2, y_max, 8 + radius - 2), metal)
    tooth_sets = []
    for angle in (0, 22.5, 45, -22.5):
        tooth_sets.append(box((8 - radius, y_min, 7), (8 + radius, y_max, 9), metal, ("y", angle)))
        tooth_sets.append(box((7, y_min, 8 - radius), (9, y_max, 8 + radius), metal, ("y", angle)))
    return [core, *tooth_sets]


def rim(low, high, radius, metal):
    inner = radius - 1.45
    half_length = radius * 0.414
    sections = []
    for angle in (0, 45):
        sections.extend([
            box((8 - half_length, low, 8 - radius), (8 + half_length, high, 8 - inner), metal, ("y", angle)),
            box((8 - half_length, low, 8 + inner), (8 + half_length, high, 8 + radius), metal, ("y", angle)),
            box((8 - radius, low, 8 - half_length), (8 - inner, high, 8 + half_length), metal, ("y", angle)),
            box((8 + inner, low, 8 - half_length), (8 + radius, high, 8 + half_length), metal, ("y", angle)),
        ])
    return sections


def write_assembler():
    platform = box((0, 0, 0), (16, 3, 16), "case")
    tray = box((2, 3, 2), (14, 6, 14), "steel")
    guards = [box((x, 6, 2), (x + 2, 12, 14), "brass") for x in (2, 12)]
    pivots = [box((x, 6, 6), (x + 3, 8, 10), "iron") for x in (4, 9)]
    lever = [box((6, 6, 7), (10, 11, 9), "iron"), box((5, 11, 6), (11, 13, 10), "wood")]
    block = [platform, tray, *guards, *pivots]
    write("physics_assembler/block", *block)
    write("physics_assembler/lever", *lever)
    write("physics_assembler/item", *block, *lever)


def write_steering_wheel():
    stand = box((3, 0, 2), (13, 3, 14), "case")
    column = box((6, 3, 3), (10, 13, 7), "iron")
    gearbox = box((5, 5, 5), (11, 10, 12), "steel")
    wheel = rim(7, 9, 9, "wood")
    wheel.extend([box((0, 7.5, 7.3), (16, 8.5, 8.7), "brass"),
                  box((7.3, 7.5, 0), (8.7, 8.5, 16), "brass"),
                  box((6, 7, 6), (10, 9, 10), "steel")])
    write("steering_wheel/block", stand, column, gearbox)
    write("steering_wheel/block_up", box((3, 13, 2), (13, 16, 14), "case"),
          box((6, 3, 3), (10, 13, 7), "iron"), gearbox)
    write("steering_wheel/wheel", *wheel)
    item_wheel = [{**part, "from": (part["from"][0], part["from"][1] + 6, part["from"][2]),
                   "to": (part["to"][0], part["to"][1] + 6, part["to"][2])} for part in wheel]
    write("steering_wheel/item", stand, column, gearbox, *item_wheel)


def write_bearing():
    foot = box((0, 0, 0), (16, 3, 16), "case")
    drum = box((3, 3, 3), (13, 11, 13), "steel")
    collar = box((2, 11, 2), (14, 13, 14), "brass")
    plate = box((0, 13, 0), (16, 16, 16), "wood")
    write("swivel_bearing/block_assembled", foot, drum, collar)
    write("swivel_bearing/block", foot, drum, collar, plate)
    write("swivel_bearing/item", foot, drum, collar, plate)
    write("swivel_bearing/bearing_plate", plate)
    write("swivel_bearing/ironcog", *cog(6, 10, 7, "iron"))


def write_transmission():
    case = [box((0, 0, 0), (16, 4, 16), "case"), box((0, 12, 0), (16, 16, 16), "case")]
    case += [box((x, 4, 2), (x + 3, 12, 14), "steel") for x in (0, 13)]
    teeth = cog(6, 10, 6, "brass")
    write("analog_transmission/block", *case, box((6, 12, 0), (10, 14, 1), "iron"))
    write("analog_transmission/block_on", *case, box((6, 12, 0), (10, 14, 1), "signal"))
    write("analog_transmission/gear", *teeth)
    write("analog_transmission/item", *case, *teeth)


def write_springs():
    base = box((0, 0, 0), (16, 4, 16), "case")
    spindle = box((5, 4, 5), (11, 13, 11), "steel")
    coil = rim(5, 7, 6, "brass") + rim(9, 11, 6, "brass") + rim(13, 15, 6, "brass")
    write("torsion_spring/block", base, spindle)
    write("torsion_spring/spring", *coil)
    write("torsion_spring/item", base, spindle, *coil)
    for prefix, radius in (("small_", 3), ("", 4), ("large_", 5)):
        write(f"spring/{prefix}block", box((8 - radius, 0, 8 - radius), (8 + radius, 4, 8 + radius), "iron"))
        write(f"spring/{prefix}middle", *rim(5, 7, radius, "brass"), *rim(9, 11, radius, "brass"),
              box((7, 4, 7), (9, 12, 9), "steel"))
    write("spring/suspension_mount", box((2, 0, 2), (14, 3, 14), "case"),
          box((5, 3, 5), (11, 6, 11), "iron"))


if __name__ == "__main__":
    write_assembler()
    write_steering_wheel()
    write_bearing()
    write_transmission()
    write_springs()
