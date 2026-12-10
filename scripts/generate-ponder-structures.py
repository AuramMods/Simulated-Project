#!/usr/bin/env python3
"""Build the Forge Ponder structures from block placements used by the scene code."""

import gzip
import struct
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_VERSION = 3465
INT, STRING, LIST, COMPOUND = 3, 8, 9, 10


def integer(value):
    return struct.pack(">i", value)


def string(value):
    encoded = value.encode("utf-8")
    return struct.pack(">H", len(encoded)) + encoded


def compound(entries):
    return b"".join(bytes([kind]) + string(name) + body for name, kind, body in entries) + b"\x00"


def nbt_list(kind, items):
    return bytes([kind]) + integer(len(items)) + b"".join(items)


def int_list(values):
    return nbt_list(INT, [integer(value) for value in values])


class Structure:
    def __init__(self, size):
        self.size = size
        self.blocks = {}

    def place(self, position, name, **properties):
        if any(not 0 <= coordinate < limit for coordinate, limit in zip(position, self.size)):
            raise ValueError(f"{position} exceeds structure size {self.size}")
        self.blocks[position] = (name, tuple(sorted(properties.items())))

    def fill(self, start, end, name, **properties):
        ranges = (range(first, last + 1) for first, last in zip(start, end))
        for position in product(*ranges):
            self.place(position, name, **properties)

    def floor(self, width, depth):
        self.fill((0, 0, 0), (width - 1, 0, depth - 1), "create:andesite_casing")

    def write(self, destination):
        palette = {}
        block_tags = []
        for position, state in sorted(self.blocks.items(), key=lambda entry: entry[0][1]):
            index = palette.setdefault(state, len(palette))
            block_tags.append(compound([("pos", LIST, int_list(position)), ("state", INT, integer(index))]))

        palette_tags = []
        for name, properties in palette:
            fields = [("Name", STRING, string(name))]
            if properties:
                fields.append(("Properties", COMPOUND, compound([
                    (key, STRING, string(value)) for key, value in properties
                ])))
            palette_tags.append(compound(fields))

        structure = compound([
            ("DataVersion", INT, integer(DATA_VERSION)),
            ("size", LIST, int_list(self.size)),
            ("palette", LIST, nbt_list(COMPOUND, palette_tags)),
            ("blocks", LIST, nbt_list(COMPOUND, block_tags)),
            ("entities", LIST, nbt_list(COMPOUND, [])),
        ])
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(gzip.compress(b"\x0a\x00\x00" + structure, mtime=0))


def borehead_intro():
    scene = Structure((6, 16, 5))
    scene.floor(5, 5)
    scene.place((2, 1, 3), "minecraft:cut_copper")
    scene.place((2, 2, 3), "offroad:borehead_bearing", facing="north", axis_along_first="true")
    scene.place((2, 2, 2), "minecraft:barrel", facing="south")
    scene.place((2, 2, 4), "create:andesite_funnel", facing="south")
    for x in (1, 3):
        scene.place((x, 2, 2), "offroad:rockcutting_wheel", facing="up", axis_along_first="true")
    for x in (0, 1, 3, 4):
        scene.place((x, 2, 3), "create:cogwheel", axis="z")
    scene.fill((0, 4, 3), (4, 4, 3), "create:cogwheel", axis="z")
    scene.fill((5, 1, 3), (5, 4, 3), "create:shaft", axis="y")
    for lower, block in enumerate(("stone", "andesite", "tuff", "deepslate")):
        scene.fill((1, 1 + 4 * lower, 1), (3, 3 + 4 * lower, 1), f"minecraft:{block}")
    return scene


def borehead_excavating():
    scene = Structure((9, 9, 13))
    scene.floor(9, 13)
    for x in (0, 1, 7, 8):
        scene.fill((x, 1, 6), (x, 6, 12), "minecraft:stone")
    scene.fill((0, 7, 6), (8, 7, 12), "minecraft:andesite")
    scene.fill((3, 1, 7), (5, 5, 7), "minecraft:stone")
    for x in (2, 6):
        scene.fill((x, 2, 7), (x, 4, 7), "minecraft:copper_ore")
    scene.fill((3, 1, 9), (5, 1, 12), "create:shaft", axis="z")
    scene.place((4, 3, 8), "minecraft:barrel", facing="south")
    for x, y in ((3, 3), (4, 2), (5, 3), (4, 5)):
        scene.place((x, y, 8), "offroad:rockcutting_wheel", facing="up", axis_along_first="true")
    scene.place((4, 3, 9), "offroad:borehead_bearing", facing="north", axis_along_first="true")
    scene.place((4, 2, 9), "simulated:analog_transmission", axis="x")
    scene.place((4, 4, 10), "simulated:physics_assembler", face="floor", facing="south")
    scene.place((4, 3, 10), "create:brass_casing")
    scene.place((4, 2, 10), "create:creative_motor", facing="south")
    scene.place((3, 2, 10), "create:analog_lever", face="floor", facing="south")
    scene.place((3, 2, 12), "minecraft:lever", face="floor", facing="south")
    scene.place((4, 2, 12), "create:gearbox", axis="x")
    return scene


def borehead_efficiency():
    scene = Structure((7, 7, 10))
    scene.floor(7, 7)
    scene.fill((1, 1, 3), (5, 5, 4), "minecraft:cobbled_deepslate")
    scene.fill((1, 1, 0), (5, 5, 1), "minecraft:andesite")
    for x in range(7):
        scene.place((x, 4, 6), "minecraft:barrel" if x % 2 else "offroad:rockcutting_wheel")
        scene.place((x, 4, 7), "create:cogwheel", axis="z")
        scene.place((x, 4, 9), "create:cogwheel", axis="z")
    for x, z in ((3, 7), (1, 9), (5, 9)):
        scene.place((x, 4, z), "offroad:borehead_bearing", facing="north", axis_along_first="true")
        scene.fill((x, 1, z), (x, 3, z), "create:shaft", axis="y")
    scene.fill((2, 6, 5), (4, 6, 7), "create:shaft", axis="z")
    scene.fill((0, 6, 8), (6, 6, 9), "create:shaft", axis="x")
    return scene


def pressure_demo(kind):
    scene = Structure((10, 8, 10))
    scene.fill((2, 0, 2), (6, 0, 6), "minecraft:grass_block")
    scene.fill((3, 0, 3), (5, 0, 5), "create:brass_casing")
    for start, end in (((1, 1, 8), (5, 1, 8)), ((4, 0, 7), (6, 0, 9)),
                       ((7, 1, 1), (9, 1, 4)), ((8, 2, 2), (8, 2, 5))):
        scene.fill(start, end, "minecraft:white_wool")
    if kind in ("burner", "vent"):
        scene.place((4, 1, 3), "simulated:altitude_sensor", face="floor", facing="south")
        scene.place((4, 1, 4), f"aeronautics:{'steam_vent' if kind == 'vent' else 'adjustable_burner'}")
        scene.place((3, 1, 4), "minecraft:lever", face="floor", facing="west")
        for x in (3, 5):
            for z in (3, 5):
                scene.fill((x, 2, z), (x, 3, z), "minecraft:oak_fence")
        for x in range(2, 7):
            for y in range(4, 8):
                for z in range(2, 7):
                    if x in (2, 6) or y in (4, 7) or z in (2, 6):
                        if (x, y, z) != (4, 4, 4):
                            scene.place((x, y, z), "aeronautics:white_envelope" if y in (4, 7) else "aeronautics:cyan_envelope")
    else:
        scene.place((3, 1, 3), "simulated:altitude_sensor", face="floor", facing="south")
        scene.place((4, 1, 4), "create:creative_motor", facing="up")
        if kind == "miniprop":
            scene.place((3, 1, 5), "create:creative_motor", facing="up")
            scene.place((5, 1, 3), "create:creative_motor", facing="up")
            scene.place((3, 2, 5), "aeronautics:wooden_propeller", facing="up")
            scene.place((5, 2, 3), "aeronautics:andesite_propeller", facing="up")
        else:
            bearing = "gyroscopic_propeller_bearing" if kind == "gyro" else "propeller_bearing"
            scene.place((4, 2, 4), f"aeronautics:{bearing}", facing="up")
            scene.place((4, 3, 4), "create:andesite_casing")
            for x, z in ((2, 4), (3, 4), (5, 4), (6, 4), (4, 2), (4, 3), (4, 5), (4, 6)):
                scene.place((x, 3, z), "create:white_sail", facing="up")
            for x in (3, 5):
                scene.place((x, 1, 4), "create:shaft", axis="x")
                scene.place((x, 2, 4), "minecraft:oak_fence")
            scene.place((5, 1, 5), "create:gearbox", axis="y")
    return scene


def hot_air_demo(kind):
    scene = Structure((9, 9, 9))
    scene.floor(9, 9)
    deck_y = 1 if kind == "envelope" else 2
    machine_y = deck_y + 1
    scene.fill((1, deck_y, 3), (7, deck_y, 6), "minecraft:dark_oak_planks")
    scene.fill((2, deck_y, 2), (6, deck_y, 2), "minecraft:cut_copper")
    for x in (1, 7):
        for z in (2, 6):
            scene.fill((x, machine_y + 1, z), (x, 5, z), "minecraft:spruce_fence")
    for x in range(1, 8):
        for y in range(5 if kind == "envelope" else 6, 9):
            for z in range(2, 7):
                if (x in (1, 7) or y in (5, 8) or z in (2, 6)) and (x, y, z) != (4, 5, 4):
                    skin = "cyan" if y % 2 else "white"
                    scene.place((x, y, z), f"aeronautics:{skin}_envelope")
    burner = "steam_vent" if kind == "steam_vent" else "adjustable_burner"
    scene.place((4, machine_y, 4), f"aeronautics:{burner}")
    if kind != "envelope":
        scene.place((5, machine_y, 4), f"aeronautics:{burner}")
    scene.place((6, machine_y, 4), "simulated:physics_assembler", face="floor", facing="south")
    scene.place((3, machine_y, 4), "minecraft:lever", face="floor", facing="west")
    scene.place((2, machine_y, 4), "minecraft:barrel", facing="south")
    if kind == "steam_vent":
        scene.fill((3, 1, 3), (5, 1, 3), "create:blaze_burner", blaze="smouldering")
        scene.place((7, 3, 5), "create:creative_motor", facing="west")
    if kind == "envelope":
        scene.place((0, 7, 4), "create:shaft", axis="x")
        scene.place((1, 7, 0), "aeronautics:white_envelope_encased_shaft", axis="x")
    return scene


def main():
    forge = ROOT / "offroad/forge/src/main/resources/assets/offroad/ponder/borehead_bearing"
    for name, build in (
        ("intro", borehead_intro), ("excavating", borehead_excavating), ("efficiency", borehead_efficiency),
    ):
        build().write(forge / f"{name}.nbt")

    forge = ROOT / "aeronautics/forge/src/main/resources/assets/aeronautics/ponder"
    for name in ("burner", "vent", "propeller", "gyro", "miniprop"):
        pressure_demo(name).write(forge / f"airpressure/{name}.nbt")
    for name in ("adjustable_burner", "steam_vent", "envelope"):
        hot_air_demo(name).write(forge / f"hot_air/{name}.nbt")


if __name__ == "__main__":
    main()
