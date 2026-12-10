#!/usr/bin/env python3
"""Build the Forge Ponder structures from block placements used by the scene code."""

import gzip
import struct
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_VERSION = 3465
BYTE, INT, STRING, LIST, COMPOUND, INT_ARRAY = 1, 3, 8, 9, 10, 11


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
        self.block_entities = {}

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
            fields = [("pos", LIST, int_list(position)), ("state", INT, integer(index))]
            if position in self.block_entities:
                fields.append(("nbt", COMPOUND, compound(self.block_entities[position])))
            block_tags.append(compound(fields))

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


def rotor(scene, center, radius, axis="y"):
    x, y, z = center
    for offset in range(-radius, radius + 1):
        scene.place((x, y, z + offset), "simulated:white_symmetric_sail", axis=axis)
        cross = (x + offset, y, z) if axis == "y" else (x, y + offset, z)
        scene.place(cross, "simulated:white_symmetric_sail", axis=axis)
    scene.place(center, "create:andesite_casing")


def propeller_size():
    scene = Structure((7, 7, 7))
    scene.floor(7, 7)
    scene.fill((3, 1, 3), (5, 1, 3), "create:shaft", axis="x")
    scene.place((6, 1, 3), "create:hand_crank", facing="east")
    scene.place((3, 2, 3), "aeronautics:propeller_bearing", facing="up")
    scene.place((3, 3, 3), "create:andesite_casing")
    for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        for distance in (1, 2):
            scene.place((3 + distance * dx, 3, 3 + distance * dz), "minecraft:birch_fence")
        scene.place((3 + dx, 4, 3 + dz), "create:white_sail", facing="up")
        for distance in (1, 2, 3):
            x, z = 3 + distance * dx + dz, 3 + distance * dz - dx
            scene.place((x, 3, z), "create:white_sail", facing="up")
            scene.place((x, 4, z), "simulated:orange_symmetric_sail", axis="y")
    return scene


def propeller_thrust():
    scene = Structure((56, 12, 12))
    scene.floor(12, 12)
    scene.fill((12, 0, 2), (55, 0, 9), "minecraft:grass_block")
    for x in range(14, 56, 6):
        scene.fill((x, 0, 5), (x + 2, 0, 6), "minecraft:coarse_dirt")
        scene.place((x, 1, 8), "minecraft:cornflower")

    scene.fill((3, 3, 7), (10, 3, 11), "minecraft:spruce_planks")
    scene.fill((4, 4, 7), (9, 4, 7), "minecraft:stripped_spruce_log", axis="x")
    scene.fill((4, 4, 11), (9, 4, 11), "minecraft:stripped_spruce_log", axis="x")
    for x in (4, 8):
        for z in (7, 11):
            scene.fill((x, 5, z), (x, 7, z), "minecraft:spruce_fence")
    for y in range(8, 12):
        for x in range(3, 10):
            for z in range(7, 12):
                sides = y in (9, 10) and (x in (3, 9) or z in (7, 11))
                caps = y in (8, 11) and 4 <= x <= 8 and 8 <= z <= 10
                if sides or caps:
                    color = "cyan" if x in (5, 7) else "light_gray"
                    scene.place((x, y, z), f"aeronautics:{color}_envelope")
    scene.place((3, 4, 9), "aeronautics:propeller_bearing", facing="west")
    scene.place((4, 4, 9), "simulated:red_portable_engine", facing="west", lit="true")
    scene.place((5, 4, 9), "minecraft:redstone_wire")
    scene.place((6, 4, 9), "aeronautics:adjustable_burner")
    scene.place((8, 4, 9), "simulated:physics_assembler", face="floor", facing="east")
    rotor(scene, (2, 4, 9), 2, axis="x")

    scene.fill((3, 3, 1), (7, 3, 3), "minecraft:dark_oak_planks")
    scene.fill((4, 4, 2), (6, 4, 2), "aeronautics:levitite")
    for z, propeller in ((0, "wooden_propeller"), (4, "andesite_propeller")):
        scene.fill((3, 4, z), (7, 4, z), "minecraft:cut_copper")
        scene.place((2, 4, z), f"aeronautics:{propeller}", facing="west")
    scene.place((8, 4, 2), "simulated:red_portable_engine", facing="west", lit="true")
    scene.place((5, 5, 2), "minecraft:barrel", facing="up")
    return scene


def gyro_helicopter():
    scene = Structure((9, 6, 9))
    scene.floor(9, 9)
    scene.fill((2, 1, 2), (6, 1, 6), "minecraft:smooth_stone")
    scene.fill((3, 2, 3), (5, 2, 5), "minecraft:spruce_planks")
    scene.place((3, 3, 3), "minecraft:redstone_lamp")
    scene.place((4, 3, 3), "simulated:physics_assembler", face="floor", facing="east")
    scene.place((3, 3, 4), "simulated:red_portable_engine", facing="south", lit="true")
    scene.place((4, 3, 4), "create:gearbox", axis="y")
    for x in (3, 4):
        scene.place((x, 3, 5), "create:encased_chain_drive", axis="x")
    scene.place((4, 4, 4), "aeronautics:propeller_bearing", facing="up")
    scene.place((5, 4, 4), "aeronautics:gyroscopic_propeller_bearing", facing="up")
    rotor(scene, (4, 5, 4), 3)
    return scene


def gyro_island():
    scene = Structure((9, 11, 9))
    scene.floor(9, 9)
    rotor(scene, (4, 3, 4), 4)
    scene.place((4, 4, 4), "aeronautics:gyroscopic_propeller_bearing", facing="down")
    scene.fill((3, 5, 3), (5, 5, 5), "minecraft:granite")
    scene.fill((1, 6, 1), (7, 7, 7), "minecraft:dirt")
    scene.fill((1, 8, 1), (7, 8, 7), "minecraft:grass_block")
    scene.place((3, 5, 5), "create:gearbox", axis="y")
    scene.place((3, 6, 5), "simulated:red_portable_engine", facing="east", lit="true")
    scene.fill((4, 6, 5), (6, 6, 5), "create:shaft", axis="x")
    scene.fill((1, 6, 2), (2, 6, 4), "minecraft:green_wool")
    scene.fill((4, 9, 2), (6, 9, 6), "minecraft:mangrove_planks")
    scene.fill((4, 10, 2), (6, 10, 6), "minecraft:deepslate_tiles")
    scene.place((5, 9, 2), "minecraft:glass")
    scene.place((2, 8, 3), "simulated:physics_assembler", face="floor", facing="south")
    scene.place((2, 9, 2), "minecraft:azure_bluet")
    return scene


def gyro_redstone():
    scene = Structure((9, 5, 9))
    scene.floor(9, 9)
    scene.fill((2, 1, 1), (7, 1, 7), "minecraft:dark_oak_planks")
    for z in (1, 7):
        scene.fill((2, 2, z), (6, 2, z), "aeronautics:levitite")
    scene.place((7, 2, 4), "minecraft:barrel")
    scene.place((6, 2, 4), "simulated:red_portable_engine", facing="east", lit="true")
    scene.place((5, 2, 4), "create:gearbox", axis="x")
    scene.place((4, 2, 5), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((4, 2, 3), "create:copper_valve_handle", facing="up")
    scene.fill((4, 1, 3), (4, 1, 5), "create:shaft", axis="z")
    scene.place((3, 1, 5), "simulated:swivel_bearing", facing="north", powered="true")
    scene.fill((3, 1, 4), (3, 3, 4), "create:shaft", axis="y")
    scene.place((4, 2, 4), "create:gearbox", axis="y")
    scene.place((4, 3, 4), "aeronautics:gyroscopic_propeller_bearing", facing="up")
    scene.fill((1, 1, 2), (1, 1, 3), "minecraft:cut_copper")
    scene.place((1, 2, 2), "minecraft:lever", face="floor", facing="east")
    scene.place((1, 2, 3), "minecraft:redstone_wire")
    rotor(scene, (4, 4, 4), 2)
    return scene


def levitite_blend():
    scene = Structure((7, 6, 7))
    scene.fill((1, 0, 1), (5, 0, 5), "minecraft:smooth_basalt")
    scene.fill((1, 1, 1), (5, 1, 5), "aeronautics:levitite_blend", level="0")
    for x in (1, 3, 5):
        scene.place((x, 2, 3), "aeronautics:levitite_blend", level="0")
    scene.place((3, 3, 3), "aeronautics:levitite_blend", level="0")
    scene.place((1, 3, 4), "minecraft:campfire", lit="true", facing="north")
    scene.place((4, 3, 4), "minecraft:lava", level="0")
    scene.place((5, 3, 4), "create:blaze_burner", blaze="kindled")
    scene.fill((2, 2, 6), (2, 5, 6), "minecraft:stripped_dark_oak_log", axis="y")
    scene.place((3, 5, 6), "create:shaft", axis="z")
    scene.place((3, 5, 5), "create:hose_pulley", facing="south")
    return scene


def levitite_flight():
    scene = Structure((40, 6, 9))
    scene.floor(9, 9)
    scene.fill((9, 0, 2), (39, 0, 6), "minecraft:grass_block")
    for x in range(10, 40, 4):
        scene.place((x, 1, 3), "minecraft:allium")
        scene.place((x + 1, 1, 5), "minecraft:blue_orchid")
    scene.fill((2, 2, 2), (7, 2, 6), "minecraft:birch_planks")
    scene.place((2, 3, 4), "aeronautics:propeller_bearing", facing="west")
    scene.place((3, 3, 4), "create:gearshift", axis="x")
    scene.place((3, 4, 4), "minecraft:lever", face="floor", facing="north")
    scene.place((4, 3, 4), "simulated:red_portable_engine", facing="west", lit="true")
    scene.place((5, 3, 4), "create:shaft", axis="x")
    scene.place((7, 3, 4), "simulated:physics_assembler", face="floor", facing="east")
    scene.place((4, 4, 4), "create:gearbox", axis="y")
    scene.place((4, 5, 4), "aeronautics:andesite_propeller", facing="up")
    for z in (2, 6):
        scene.fill((3, 3, z), (5, 3, z), "aeronautics:levitite_blend", level="0")
        for x in (2, 6):
            scene.place((x, 3, z), "aeronautics:levitite")
            scene.place((x, 4, z), "minecraft:birch_stairs", facing="east")
    rotor(scene, (1, 3, 4), 1, axis="x")
    return scene


def mounted_potato_cannon():
    scene = Structure((6, 3, 6))
    scene.floor(5, 5)
    scene.fill((2, 1, 2), (2, 1, 3), "minecraft:cut_copper")
    scene.place((2, 2, 3), "minecraft:cut_copper")
    scene.place((2, 2, 2), "aeronautics:mounted_potato_cannon", facing="north", axis_along_first="true")
    scene.place((1, 2, 3), "minecraft:lever", face="wall", facing="west")
    for index, part in enumerate(("start", "end")):
        position = (index, 1, 3)
        scene.place(position, "create:belt", facing="east", slope="horizontal", part=part)
        scene.block_entities[position] = [
            ("id", STRING, string("create:belt")),
            ("IsController", BYTE, bytes([index == 0])),
            ("Controller", INT_ARRAY, integer(3) + integer(0) + integer(1) + integer(3)),
            ("Length", INT, integer(2)),
            ("Index", INT, integer(index)),
        ]
    scene.place((1, 2, 2), "create:andesite_funnel", facing="south")
    scene.place((2, 0, 5), "create:creative_motor", facing="west")
    scene.fill((3, 2, 2), (4, 2, 2), "create:shaft", axis="x")
    scene.place((5, 2, 2), "create:gearbox", axis="y")
    scene.place((5, 1, 2), "create:shaft", axis="y")
    scene.place((5, 0, 2), "create:creative_motor", facing="up")
    return scene


def assembler_intro(depth=5):
    scene = Structure((5, 5, depth))
    scene.floor(5, 5)
    scene.fill((3, 1, 1), (3, 1, 3), "minecraft:cut_copper")
    scene.fill((3, 2, 3), (3, 4, 3), "minecraft:oxidized_cut_copper")
    scene.fill((1, 2, 3), (2, 3, 3), "minecraft:spruce_planks")
    scene.place((2, 3, 3), "minecraft:barrel", facing="north")
    scene.place((1, 2, 3), "create:brass_casing")
    scene.place((3, 2, 1), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((1, 2, 2), "simulated:physics_assembler", face="wall", facing="north")
    return scene


def assembler_scale():
    scene = Structure((5, 4, 5))
    scene.floor(5, 5)
    scene.fill((2, 1, 0), (2, 1, 4), "create:andesite_casing")
    scene.place((2, 1, 2), "create:mechanical_bearing", facing="up")
    scene.fill((0, 2, 2), (4, 2, 2), "minecraft:spruce_slab", type="top")
    scene.place((2, 3, 2), "simulated:physics_assembler", face="floor", facing="west")
    for x in (0, 4):
        scene.place((x, 3, 2), "minecraft:polished_andesite")
    return scene


def assembler_raft():
    scene = Structure((9, 9, 9))
    scene.floor(9, 9)
    scene.fill((1, 1, 8), (8, 8, 8), "minecraft:prismarine_bricks")
    scene.fill((8, 1, 1), (8, 8, 8), "minecraft:prismarine_bricks")
    scene.fill((1, 7, 1), (7, 7, 7), "minecraft:water", level="0")
    scene.fill((2, 2, 2), (6, 2, 6), "minecraft:stripped_spruce_log", axis="z")
    scene.fill((4, 2, 2), (4, 2, 6), "minecraft:stripped_oak_log", axis="z")
    for x, z in product((2, 6), (2, 6)):
        scene.place((x, 3, z), "minecraft:spruce_fence")
    scene.place((6, 3, 4), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((2, 3, 4), "minecraft:barrel", facing="up")
    return scene


def assembler_showcase():
    scene = Structure((15, 14, 15))
    scene.floor(15, 15)
    for x in (4, 7, 10):
        scene.place((x, 1, 4), "create:depot")
    scene.fill((5, 1, 6), (10, 1, 10), "minecraft:packed_ice")
    scene.fill((6, 2, 7), (9, 2, 9), "minecraft:polished_andesite")
    scene.place((6, 2, 8), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((7, 3, 8), "simulated:blue_portable_engine", facing="east")
    for z in (7, 9):
        scene.place((9, 2, z), "simulated:directional_gearshift", facing="north", axis_along_first="true")
        scene.place((9, 3, z), "minecraft:lever", face="floor", facing="west")
        scene.place((10, 2, z), "create:encased_fan", facing="east")

    scene.fill((6, 5, 6), (8, 5, 10), "minecraft:stripped_dark_oak_log", axis="z")
    scene.place((7, 6, 6), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((7, 6, 10), "simulated:red_portable_engine", facing="north")
    scene.place((7, 6, 8), "create:brown_seat")
    for x, z in product((6, 8), (6, 10)):
        facing = "west" if x == 6 else "east"
        scene.place((x, 5, z), "create:mechanical_bearing", facing=facing)
        wheel_x = 5 if x == 6 else 9
        for y, wheel_z in ((4, z), (5, z - 1), (5, z + 1), (6, z)):
            scene.place((wheel_x, y, wheel_z), "minecraft:black_wool")
        scene.place((wheel_x, 5, z), "create:brass_casing")

    scene.fill((5, 9, 4), (9, 9, 10), "minecraft:stripped_spruce_log", axis="z")
    scene.place((8, 9, 9), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((8, 10, 8), "simulated:yellow_portable_engine", facing="north")
    scene.place((8, 10, 3), "create:mechanical_press", facing="north")
    scene.fill((8, 10, 4), (8, 10, 7), "create:shaft", axis="z")
    for x in (5, 9):
        scene.fill((x, 8, 5), (x, 8, 10), "minecraft:gray_wool")

    scene.fill((3, 11, 5), (7, 11, 9), "minecraft:birch_planks")
    scene.fill((7, 11, 7), (12, 11, 7), "minecraft:stripped_birch_log", axis="x")
    scene.place((6, 12, 7), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((9, 12, 7), "simulated:white_portable_engine", facing="east")
    scene.place((10, 12, 6), "minecraft:lever", face="floor", facing="west")
    scene.place((10, 12, 7), "create:gearshift", axis="x")
    scene.place((11, 12, 7), "create:encased_fan", facing="east")
    for z in (4, 10):
        scene.fill((4, 11, z), (6, 11, z), "simulated:cyan_symmetric_sail", axis="y")
    return scene


def swivel_intro():
    scene = Structure((6, 5, 5))
    scene.floor(5, 5)
    scene.place((2, 1, 2), "simulated:swivel_bearing", facing="up")
    scene.fill((0, 2, 2), (4, 2, 2), "minecraft:cut_copper")
    scene.fill((0, 3, 2), (4, 3, 2), "minecraft:spruce_planks")
    scene.place((0, 4, 2), "minecraft:lever", face="floor", facing="west")
    scene.fill((1, 4, 2), (3, 4, 2), "minecraft:redstone_wire", east="side", west="side")
    scene.place((4, 4, 2), "minecraft:redstone_lamp")
    for x, z in ((3, 2), (4, 3)):
        scene.place((x, 1, z), "create:cogwheel", axis="y")
    scene.place((5, 0, 3), "create:large_cogwheel", axis="y")
    scene.place((3, 3, 0), "minecraft:lever", face="wall", facing="north")
    return scene


def swivel_unlock():
    scene = Structure((5, 5, 6))
    scene.floor(5, 5)
    scene.fill((2, 1, 2), (2, 1, 5), "create:shaft", axis="z")
    scene.place((2, 2, 2), "create:gearbox", axis="x")
    scene.place((2, 3, 2), "create:shaft", axis="y")
    scene.place((1, 3, 2), "minecraft:lever", face="wall", facing="west")
    scene.place((2, 4, 2), "simulated:swivel_bearing", facing="north")
    scene.place((2, 4, 1), "create:brass_casing")
    scene.fill((2, 3, 0), (2, 4, 0), "minecraft:dark_oak_fence")
    scene.place((2, 2, 0), "minecraft:copper_block")
    scene.place((1, 0, 5), "create:large_cogwheel", axis="z")
    return scene


def swivel_passthrough():
    scene = Structure((6, 4, 5))
    scene.floor(5, 5)
    scene.fill((0, 1, 2), (5, 1, 2), "create:shaft", axis="x")
    scene.place((0, 1, 2), "create:speedometer", facing="west")
    scene.fill((1, 3, 2), (5, 3, 2), "create:shaft", axis="x")
    scene.place((1, 3, 2), "create:andesite_casing")
    scene.place((2, 3, 2), "simulated:swivel_bearing", facing="west")
    scene.place((5, 2, 2), "create:gearbox", axis="y")
    scene.fill((0, 3, 0), (0, 3, 1), "create:shaft", axis="z")
    scene.place((0, 3, 2), "create:gearbox", axis="y")
    scene.fill((2, 2, 3), (5, 2, 3), "create:shaft", axis="x")
    scene.place((5, 1, 3), "create:cogwheel", axis="z")
    return scene


def rope_training():
    scene = Structure((7, 16, 11))
    scene.fill((1, 0, 3), (5, 0, 7), "create:andesite_casing")
    for x, z, top, direction in ((6, 0, 15, "south"), (0, 10, 12, "north")):
        scene.fill((x, 0, z), (x, top - 1, z), "minecraft:stripped_spruce_log", axis="y")
        scene.place((x, top - 1, z), "create:brass_casing")
        scene.place((x, top, z), "simulated:rope_connector", facing=direction)
    for z, top in ((4, 2), (5, 3), (6, 3)):
        scene.fill((4, 1, z), (4, top - 1, z), "minecraft:cut_copper")
        scene.fill((5, 1, z), (5, top - 1, z), "minecraft:polished_andesite")
    scene.place((4, 3, 5), "simulated:rope_winch", facing="west")
    scene.place((4, 3, 4), "create:creative_motor", facing="south")
    scene.place((4, 2, 4), "simulated:rope_winch", facing="south")
    scene.place((4, 3, 6), "simulated:rope_connector", facing="north")
    scene.place((1, 1, 4), "simulated:rope_winch", facing="south")
    scene.place((1, 1, 5), "simulated:rope_connector", facing="up")
    scene.place((1, 1, 6), "simulated:rope_connector", facing="north")
    return scene


def docking_station():
    scene = Structure((13, 5, 12))
    scene.floor(12, 12)
    scene.fill((8, 1, 4), (8, 2, 6), "minecraft:polished_andesite")
    scene.place((8, 2, 4), "minecraft:lever", face="floor", facing="west")
    scene.place((8, 3, 5), "simulated:docking_connector", facing="west")
    scene.fill((2, 2, 5), (5, 2, 5), "minecraft:stripped_dark_oak_log", axis="x")
    scene.fill((2, 3, 5), (5, 3, 5), "create:brass_casing")
    scene.place((2, 3, 5), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((4, 3, 5), "minecraft:lever", face="floor", facing="north")
    scene.place((5, 3, 5), "simulated:docking_connector", facing="east")
    for z in (3, 7):
        scene.fill((2, 2, z), (5, 2, z), "minecraft:dark_oak_slab")
        for x in (2, 5):
            scene.place((x, 1, z), "minecraft:black_wool")
    scene.fill((2, 4, 4), (2, 4, 6), "minecraft:spruce_fence")
    scene.fill((3, 4, 4), (4, 4, 4), "minecraft:spruce_fence")
    for start, length in (((2, 2, 4), 4), ((2, 2, 6), 5), ((9, 2, 5), 3), ((9, 2, 6), 3)):
        for index in range(length):
            x, y, z = start
            position = (x + index, y, z)
            part = "start" if index == 0 else "end" if index == length - 1 else "middle"
            scene.place(position, "create:belt", facing="east", slope="horizontal", part=part)
            scene.block_entities[position] = [
                ("id", STRING, string("create:belt")),
                ("IsController", BYTE, bytes([index == 0])),
                ("Controller", INT_ARRAY, integer(3) + b"".join(map(integer, start))),
                ("Length", INT, integer(length)),
                ("Index", INT, integer(index)),
            ]
    for position in ((5, 3, 4), (4, 3, 6), (9, 3, 5), (9, 3, 6)):
        scene.place(position, "create:andesite_funnel", facing="east")
    scene.place((11, 1, 4), "create:fluid_tank")
    scene.place((11, 2, 4), "create:fluid_pipe")
    scene.fill((9, 1, 7), (12, 1, 7), "create:cogwheel", axis="x")
    scene.place((12, 0, 8), "create:large_cogwheel", axis="x")
    scene.place((9, 3, 4), "minecraft:comparator", facing="west")
    scene.place((10, 3, 4), "minecraft:redstone_wire", east="side", west="side")
    return scene


def portable_engine():
    scene = Structure((5, 3, 5))
    scene.floor(5, 5)
    scene.fill((2, 1, 1), (2, 1, 3), "minecraft:cut_copper")
    scene.place((2, 2, 1), "simulated:red_portable_engine", facing="south")
    scene.place((2, 2, 2), "create:shaft", axis="z")
    scene.place((2, 2, 3), "create:speedometer", facing="south")
    return scene


def directional_gearshift():
    scene = Structure((6, 2, 5))
    scene.floor(6, 5)
    scene.fill((1, 1, 2), (5, 1, 2), "create:shaft", axis="x")
    for x in (1, 5):
        scene.place((x, 1, 2), "create:cogwheel", axis="x")
    scene.place((3, 1, 2), "simulated:directional_gearshift", facing="north", axis_along_first="true")
    for z, direction in ((0, "south"), (4, "north")):
        scene.place((3, 1, z), "minecraft:lever", face="floor", facing=direction)
    for z in (1, 3):
        scene.place((3, 1, z), "minecraft:redstone_wire", north="side", south="side")
    return scene


def analog_transmission():
    scene = Structure((6, 3, 6))
    scene.floor(6, 5)
    scene.place((2, 1, 0), "create:analog_lever", face="floor", facing="south")
    scene.place((2, 1, 1), "minecraft:redstone_wire", north="side", south="side")
    scene.place((2, 1, 2), "simulated:analog_transmission", axis="x")
    scene.place((2, 2, 2), "create:cogwheel", axis="x")
    for y in (1, 2):
        scene.place((0, y, 2), "create:speedometer", facing="west")
        scene.place((1, y, 2), "create:shaft", axis="x")
        scene.place((0, y, 0), "simulated:analog_transmission" if y == 2 else "create:cogwheel", axis="x")
    scene.fill((3, 1, 2), (4, 1, 2), "create:shaft", axis="x")
    scene.place((5, 1, 2), "create:creative_motor", facing="west")
    scene.fill((3, 1, 0), (3, 1, 1), "create:brass_casing")
    scene.fill((2, 1, 3), (2, 1, 5), "create:shaft", axis="z")
    scene.fill((3, 1, 5), (4, 1, 5), "create:shaft", axis="x")
    scene.place((2, 1, 5), "create:gearbox", axis="y")
    scene.place((4, 0, 5), "create:large_cogwheel", axis="x")
    return scene


def steering_intro():
    scene = Structure((5, 6, 5))
    scene.floor(5, 5)
    scene.place((2, 2, 2), "simulated:steering_wheel", facing="north", on_floor="true")
    scene.place((2, 2, 1), "create:brown_seat")
    scene.place((2, 1, 2), "create:gearbox", axis="y")
    scene.place((2, 1, 3), "create:gearbox", axis="y")
    scene.place((2, 2, 3), "create:mechanical_bearing", facing="up")
    scene.fill((2, 3, 2), (2, 4, 4), "simulated:white_symmetric_sail", axis="x")
    scene.place((2, 3, 3), "create:brass_casing")
    scene.place((2, 5, 4), "simulated:yellow_symmetric_sail", axis="x")
    return scene


def steering_comparator():
    scene = Structure((5, 2, 5))
    scene.floor(5, 5)
    scene.place((2, 1, 2), "simulated:steering_wheel", facing="north", on_floor="true")
    for x, comparison, display, color in ((1, "east", 0, "blue"), (3, "west", 4, "yellow")):
        scene.place((x, 1, 2), "minecraft:comparator", facing=comparison)
        scene.place((display, 1, 2), f"create:{color}_nixie_tube", facing="north")
    scene.place((2, 1, 3), "minecraft:redstone_wire", north="side", south="side")
    scene.place((2, 1, 4), "minecraft:redstone_lamp")
    return scene


def torsion_spring():
    scene = Structure((7, 4, 5))
    scene.fill((1, 0, 0), (5, 0, 4), "create:andesite_casing")
    scene.fill((4, 1, 2), (6, 1, 2), "create:shaft", axis="x")
    scene.place((6, 1, 2), "create:cogwheel", axis="x")
    scene.place((6, 0, 3), "create:large_cogwheel", axis="x")
    scene.place((3, 1, 2), "simulated:torsion_spring", facing="west")
    scene.place((2, 1, 2), "create:shaft", axis="x")
    scene.place((1, 1, 2), "create:mechanical_bearing", facing="west")
    scene.fill((0, 1, 2), (0, 3, 2), "minecraft:stripped_birch_log", axis="y")
    scene.place((0, 3, 2), "minecraft:cut_copper")
    for x, z in ((3, 0), (5, 0), (4, 4)):
        scene.place((x, 1, z), "minecraft:lever", face="floor", facing="north")
    for x, z in ((2, 0), (2, 1), (3, 1), (5, 1), (3, 3), (4, 3), (3, 4)):
        scene.place((x, 1, z), "minecraft:redstone_wire", east="side", west="side")
    return scene


def auger_intro():
    scene = Structure((5, 4, 6))
    scene.floor(5, 5)
    scene.fill((2, 1, 1), (2, 1, 4), "create:andesite_casing")
    for z, section in enumerate(("end", "middle", "middle", "front"), 1):
        scene.place((2, 2, z), "simulated:auger_shaft", axis="z", section=section)
    scene.place((2, 1, 5), "create:cogwheel", axis="z")
    scene.place((2, 2, 5), "create:cogwheel", axis="z")
    scene.place((1, 0, 5), "create:large_cogwheel", axis="z")
    scene.place((1, 1, 4), "create:depot")
    return scene


def auger_extracting():
    scene = Structure((8, 3, 7))
    scene.floor(7, 7)
    scene.fill((2, 1, 1), (4, 2, 1), "minecraft:warped_planks")
    for y in (1, 2):
        scene.place((2, y, 2), "create:deployer", facing="south")
        scene.place((3, y, 2), "create:mechanical_harvester", facing="south")
        scene.place((4, y, 2), "create:deployer", facing="south")
        scene.place((2, y, 3), "create:cogwheel", axis="z")
        scene.place((4, y, 3), "create:cogwheel", axis="z")
        for z, section in enumerate(("end", "middle", "front"), 3):
            scene.place((3, y, z), "simulated:auger_shaft", axis="z", section=section)
    scene.place((2, 1, 5), "create:depot")
    scene.fill((5, 1, 3), (7, 1, 3), "create:shaft", axis="x")
    scene.place((7, 1, 4), "create:cogwheel", axis="z")
    scene.place((7, 0, 3), "create:large_cogwheel", axis="x")
    return scene


def nozzle_hovercraft():
    scene = Structure((15, 5, 9))
    scene.fill((5, 0, 0), (13, 0, 8), "minecraft:smooth_stone")
    scene.fill((0, 0, 0), (4, 0, 8), "minecraft:water", level="0")
    scene.fill((14, 0, 0), (14, 4, 8), "minecraft:prismarine_bricks")
    scene.fill((7, 3, 3), (12, 3, 5), "minecraft:stripped_dark_oak_log", axis="x")
    for x, z in product((7, 13), (2, 6)):
        scene.place((x, 2, z), "create:nozzle", facing="down")
        scene.place((x, 3, z), "create:encased_fan", facing="down")
    for x in (6, 12):
        for z in (3, 5):
            scene.place((x, 3, z), "create:large_cogwheel", axis="y")
        for z in (2, 6):
            scene.place((x, 4, z), "create:cogwheel", axis="x")
    scene.fill((6, 3, 4), (12, 3, 4), "create:shaft", axis="x")
    scene.fill((9, 4, 3), (10, 4, 3), "create:shaft", axis="x")
    scene.place((8, 4, 3), "simulated:orange_portable_engine", facing="east")
    scene.place((8, 4, 5), "simulated:physics_assembler", face="floor", facing="west")
    return scene


def symmetric_sail_windmill():
    scene = Structure((5, 5, 5))
    scene.floor(5, 5)
    scene.place((2, 1, 2), "create:windmill_bearing", facing="up")
    scene.place((2, 2, 2), "minecraft:stripped_spruce_log", axis="y")
    for y in range(2, 5):
        for x, z in ((1, 2), (2, 1), (3, 2), (2, 3)):
            scene.place((x, y, z), "simulated:white_symmetric_sail", axis="x" if x == 2 else "z")
    return scene


def symmetric_sail_glider():
    scene = Structure((98, 5, 9))
    scene.fill((0, 0, 0), (95, 0, 8), "minecraft:grass_block")
    scene.fill((87, 0, 2), (95, 0, 6), "minecraft:smooth_stone")
    scene.fill((1, 1, 0), (80, 1, 7), "minecraft:grass_block")
    for x in range(2, 78, 5):
        scene.place((x, 1, 1), "minecraft:moss_block")
        scene.place((x + 2, 1, 6), "minecraft:coarse_dirt")
    scene.fill((86, 2, 4), (94, 2, 4), "minecraft:stripped_birch_log", axis="x")
    scene.fill((90, 2, 1), (92, 2, 7), "create:white_sail", facing="up")
    for z in (0, 8):
        scene.place((91, 2, z), "create:white_sail", facing="up")
    scene.place((88, 3, 4), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((86, 3, 4), "create:blue_seat")
    scene.place((92, 3, 4), "simulated:blue_portable_engine", facing="east")
    scene.place((93, 3, 4), "create:shaft", axis="x")
    scene.place((94, 3, 4), "create:mechanical_bearing", facing="down")
    scene.place((94, 4, 4), "simulated:steering_wheel", facing="west", on_floor="true")
    scene.place((94, 2, 4), "create:brass_casing")
    scene.fill((95, 2, 4), (96, 4, 4), "simulated:blue_symmetric_sail", axis="z")
    scene.place((93, 2, 4), "create:gearbox", axis="y")
    for z in (3, 5):
        scene.place((93, 2, z), "simulated:analog_transmission", axis="z")
    scene.fill((93, 2, 6), (93, 2, 7), "create:shaft", axis="z")
    scene.fill((94, 2, 5), (94, 2, 7), "create:cogwheel", axis="z")
    return scene


def honey_glue_intro():
    scene = assembler_intro(depth=6)
    scene.blocks.pop((1, 2, 2))
    scene.place((1, 1, 2), "create:mechanical_piston", facing="east")
    scene.fill((1, 1, 3), (1, 1, 5), "create:shaft", axis="z")
    scene.place((2, 0, 5), "create:large_cogwheel", axis="z")
    scene.fill((1, 2, 2), (2, 2, 2), "create:piston_extension_pole", facing="east")
    scene.place((3, 1, 2), "minecraft:bricks")
    scene.place((3, 2, 2), "create:mechanical_piston_head", facing="east")
    return scene


def honey_glue_vehicle():
    scene = Structure((9, 8, 9))
    scene.floor(9, 9)
    scene.fill((3, 3, 1), (5, 3, 7), "minecraft:stripped_mangrove_log", axis="z")
    scene.place((4, 4, 2), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((4, 4, 4), "create:gearbox", axis="y")
    scene.place((4, 4, 5), "create:clutch", axis="z", powered="true")
    scene.place((4, 4, 6), "simulated:red_portable_engine", facing="north")
    scene.place((4, 5, 5), "minecraft:lever", face="floor", facing="north", powered="true")
    for x, z in product((2, 6), (2, 6)):
        for y, wheel_z in ((2, z), (3, z - 1), (3, z + 1), (4, z)):
            scene.place((x, y, wheel_z), "minecraft:black_wool")
        scene.place((x, 3, z), "create:brass_casing")
    for left, right in ((1, 3), (5, 7)):
        scene.fill((left, 6, 2), (right, 6, 6), "minecraft:spruce_planks")
        scene.fill((left, 7, 2), (left, 7, 4), "minecraft:oak_fence")
        scene.place((right, 7, 3), "minecraft:barrel", facing="up")
    return scene


def linked_receivers(directional):
    scene = Structure((7, 3, 7))
    scene.floor(7, 7)
    if directional:
        scene.place((4, 1, 3), "simulated:directional_linked_receiver", facing="west")
        scene.fill((5, 1, 2), (5, 1, 4), "create:brass_casing")
        scene.place((5, 2, 3), "create:blue_nixie_tube", facing="west")
        stations = ((1, 1, 3), (2, 1, 5), (3, 1, 1), (5, 1, 0))
    else:
        scene.place((1, 1, 3), "simulated:modulating_linked_receiver", facing="up")
        scene.place((0, 1, 3), "minecraft:redstone_wire", north="side", east="side", south="side")
        scene.place((0, 1, 4), "create:blue_nixie_tube", facing="north")
        stations = ((1, 1, 1), (4, 1, 3), (3, 1, 5), (6, 1, 5))
    for index, position in enumerate(stations):
        x, y, z = position
        scene.place(position, "create:redstone_link", facing="up")
        if index < 2 or directional:
            switch_x = x - 1 if directional else x + 1
            scene.place((switch_x, y, z), "minecraft:lever", face="floor", facing="north")
        else:
            scene.place((x, y, z + 1), "create:brass_casing")
            scene.place((x, y + 1, z + 1), "create:analog_lever", face="floor", facing="north")
    return scene


def redstone_storage(inductor):
    scene = Structure((5, 2, 5))
    scene.floor(5, 5)
    scene.place((2, 1, 0), "create:analog_lever", face="floor", facing="south")
    scene.place((2, 1, 1), "minecraft:redstone_wire", north="side", south="side", east="side")
    scene.place((2, 1, 3), "minecraft:redstone_wire", north="side", south="side")
    scene.place((2, 1, 4), "create:blue_nixie_tube", facing="north")
    if inductor:
        scene.place((2, 1, 2), "simulated:redstone_inductor", facing="south")
        scene.place((3, 1, 1), "create:yellow_nixie_tube", facing="south")
    else:
        scene.place((2, 1, 2), "simulated:redstone_accumulator", facing="south")
        scene.place((1, 1, 2), "minecraft:redstone_wire", west="side", east="side")
        scene.place((0, 1, 2), "create:analog_lever", face="floor", facing="east")
    return scene


def throttle_lever():
    scene = Structure((5, 3, 5))
    scene.floor(5, 5)
    scene.place((2, 1, 2), "create:brass_casing")
    scene.place((2, 2, 2), "simulated:throttle_lever", face="floor", facing="north")
    scene.place((2, 1, 1), "minecraft:redstone_wire", north="side", south="side")
    for x in range(1, 4):
        scene.place((x, 1, 4), "minecraft:redstone_wire", east="side", west="side")
    for x in range(2, 4):
        scene.place((x, 1, 0), "minecraft:redstone_wire", east="side", west="side", south="side" if x == 2 else "none")
    for z in range(1, 4):
        for x in (0, 4):
            scene.place((x, 1, z), "minecraft:redstone_wire", north="side", south="side")
    for x, z, facing in ((4, 0, "south"), (4, 4, "north"), (0, 4, "north")):
        scene.place((x, 1, z), "minecraft:redstone_wire", **{facing: "side", "west" if x == 4 else "east": "side"})
    scene.place((0, 1, 0), "minecraft:redstone_lamp")
    return scene


def redstone_magnet():
    scene = Structure((9, 4, 9))
    scene.floor(9, 9)
    scene.fill((7, 1, 3), (8, 2, 5), "minecraft:polished_andesite")
    scene.place((7, 2, 3), "minecraft:lever", face="wall", facing="north")
    scene.place((7, 3, 4), "simulated:redstone_magnet", facing="west")
    scene.fill((1, 2, 3), (4, 2, 5), "minecraft:stripped_oak_log", axis="x")
    for x, z in product((1, 4), (3, 5)):
        scene.place((x, 1, z), "minecraft:black_wool")
    for z in (3, 5):
        scene.fill((1, 3, z), (3, 3, z), "minecraft:oak_trapdoor", half="top", facing="north")
    scene.place((1, 3, 4), "simulated:physics_assembler", face="floor", facing="west")
    scene.place((2, 3, 4), "minecraft:cut_copper")
    scene.place((3, 3, 4), "minecraft:lever", face="floor", facing="east")
    scene.place((4, 3, 4), "simulated:redstone_magnet", facing="east")
    return scene


def altitude_sensor():
    scene = Structure((8, 6, 9))
    scene.fill((1, 0, 1), (5, 0, 5), "minecraft:smooth_stone")
    scene.fill((2, 0, 2), (4, 0, 4), "create:brass_casing")
    scene.place((2, 1, 3), "simulated:altitude_sensor", face="floor", facing="east")
    scene.place((3, 1, 3), "minecraft:redstone_wire", east="side", west="side")
    scene.place((4, 1, 3), "create:blue_nixie_tube", facing="north")
    for start, end in (((0, 2, 1), (2, 2, 2)), ((5, 3, 6), (7, 3, 7)), ((1, 5, 6), (3, 5, 8))):
        scene.fill(start, end, "minecraft:white_wool")
    return scene


def optical_sensor():
    scene = Structure((5, 3, 5))
    scene.floor(5, 5)
    scene.place((3, 1, 1), "simulated:optical_sensor", facing="west", target="wall")
    scene.place((1, 1, 1), "minecraft:iron_trapdoor", facing="east")
    scene.place((3, 1, 2), "minecraft:redstone_wire", north="side", south="side")
    scene.place((3, 1, 0), "minecraft:redstone_lamp")
    for x in (1, 3):
        scene.place((x, 1, 3), "simulated:optical_sensor", facing="north", target="wall")
        scene.place((x, 2, 3), "create:blue_nixie_tube", facing="north")
    return scene


def laser_pointer():
    scene = Structure((5, 2, 5))
    scene.floor(5, 5)
    scene.place((3, 1, 4), "simulated:laser_pointer", facing="north")
    scene.place((2, 1, 4), "minecraft:redstone_wire", east="side", west="side")
    scene.place((1, 1, 4), "create:analog_lever", face="floor", facing="east")
    scene.place((0, 1, 4), "create:yellow_nixie_tube", facing="north")
    scene.place((3, 1, 0), "simulated:laser_sensor", facing="south", target="wall")
    scene.place((2, 1, 0), "minecraft:redstone_wire", east="side", west="side")
    scene.place((1, 1, 0), "create:blue_nixie_tube", facing="south")
    scene.place((3, 1, 2), "minecraft:iron_block")
    return scene


def sensor_compass_platform(scene, center, sensor, properties):
    x, y, z = center
    scene.fill((x - 1, y - 1, z - 1), (x + 1, y - 1, z + 1), "minecraft:cut_copper")
    scene.place(center, sensor, **properties)
    for dx, dz in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        wire = (x + dx, y, z + dz)
        links = {"east": "side", "west": "side"} if dx else {"north": "side", "south": "side"}
        scene.place(wire, "minecraft:redstone_wire", **links)
        scene.place((x + 2 * dx, y - 1, z + 2 * dz), "minecraft:redstone_lamp")
        scene.place((x + 2 * dx, y, z + 2 * dz), "create:blue_nixie_tube", facing="north")


def gimbal_sensor():
    scene = Structure((5, 4, 5))
    scene.floor(5, 5)
    sensor_compass_platform(scene, (2, 3, 2), "simulated:gimbal_sensor", {"axis": "x"})
    scene.place((2, 1, 2), "create:brass_casing")
    return scene


def navigation_table():
    scene = Structure((8, 5, 8))
    scene.floor(7, 7)
    sensor_compass_platform(scene, (3, 3, 3), "simulated:navigation_table", {"facing": "up"})
    scene.place((3, 1, 3), "simulated:swivel_bearing", facing="up")
    scene.fill((4, 1, 3), (6, 1, 3), "create:shaft", axis="x")
    scene.place((6, 1, 2), "create:cogwheel", axis="x")
    scene.place((7, 0, 2), "create:large_cogwheel", axis="x")
    scene.fill((3, 0, 7), (3, 3, 7), "minecraft:polished_andesite")
    scene.place((3, 4, 7), "minecraft:lodestone")
    scene.place((5, 1, 1), "minecraft:polished_andesite")
    scene.place((5, 2, 1), "minecraft:lodestone")
    scene.place((1, 1, 1), "simulated:navigation_table", facing="up")
    scene.place((2, 1, 1), "minecraft:redstone_wire", east="side", west="side")
    scene.place((1, 1, 2), "minecraft:redstone_wire", north="side", south="side")
    scene.place((3, 1, 1), "minecraft:redstone_lamp")
    scene.place((1, 1, 3), "minecraft:redstone_lamp")
    scene.place((4, 1, 4), "minecraft:cyan_banner", rotation="8")
    scene.fill((2, 1, 6), (3, 1, 6), "minecraft:stone_bricks")
    scene.place((2, 2, 6), "minecraft:stone_brick_wall")
    return scene


def velocity_sensor():
    scene = Structure((9, 5, 43))
    scene.fill((0, 0, 1), (4, 0, 42), "minecraft:polished_andesite")
    for z in range(7, 43):
        scene.fill((1, 0, z), (3, 0, z), "minecraft:blue_ice" if z % 2 else "minecraft:packed_ice")
    scene.fill((1, 1, 3), (3, 1, 5), "minecraft:stripped_birch_log", axis="z")
    scene.place((2, 2, 4), "simulated:velocity_sensor", facing="up")
    for z in (3, 5):
        scene.place((2, 2, z), "create:blue_nixie_tube", facing="north")
    scene.fill((1, 2, 1), (6, 2, 1), "minecraft:stripped_spruce_log", axis="x")
    scene.fill((0, 2, 1), (1, 4, 2), "minecraft:cut_copper")
    scene.place((7, 1, 1), "create:mechanical_bearing", facing="up")
    scene.place((7, 2, 1), "create:brass_casing")
    scene.place((6, 1, 1), "create:cogwheel", axis="y")
    scene.place((5, 0, 2), "create:large_cogwheel", axis="y")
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
    for name, build in (
        ("propeller_bearing/size", propeller_size),
        ("propeller_bearing/thrust", propeller_thrust),
        ("gyroscopic_propeller_bearing/helicopter", gyro_helicopter),
        ("gyroscopic_propeller_bearing/island", gyro_island),
        ("gyroscopic_propeller_bearing/redstone", gyro_redstone),
        ("levitite/blend", levitite_blend),
        ("levitite/levitite", levitite_flight),
        ("mounted_potato_cannon/intro", mounted_potato_cannon),
    ):
        build().write(forge / f"{name}.nbt")

    forge = ROOT / "simulated/forge/src/main/resources/assets/simulated/ponder"
    for name, build in (
        ("physics_assembler/intro", assembler_intro),
        ("physics_assembler/block_properties", assembler_scale),
        ("physics_assembler/sub_level_splitting", assembler_raft),
        ("physics_assembler/simulated_contraptions", assembler_showcase),
        ("swivel_bearing/intro", swivel_intro),
        ("swivel_bearing/unlocking", swivel_unlock),
        ("swivel_bearing/passthrough", swivel_passthrough),
        ("rope", rope_training),
        ("docking_connector", docking_station),
        ("portable_engine", portable_engine),
        ("directional_gearshift", directional_gearshift),
        ("analog_transmission", analog_transmission),
        ("steering_wheel/intro", steering_intro),
        ("steering_wheel/comparator", steering_comparator),
        ("torsion_spring", torsion_spring),
        ("auger_shaft/intro", auger_intro),
        ("auger_shaft/extracting", auger_extracting),
        ("nozzle", nozzle_hovercraft),
        ("symmetric_sail/windmill", symmetric_sail_windmill),
        ("symmetric_sail/main", symmetric_sail_glider),
        ("honey_glue/intro", honey_glue_intro),
        ("honey_glue/super_glue", honey_glue_vehicle),
        ("redstone/directional_receiver", lambda: linked_receivers(directional=True)),
        ("redstone/modulating_receiver", lambda: linked_receivers(directional=False)),
        ("redstone/redstone_accumulator", lambda: redstone_storage(inductor=False)),
        ("redstone/redstone_inductor", lambda: redstone_storage(inductor=True)),
        ("redstone/redstone_magnet", redstone_magnet),
        ("redstone/throttle_lever", throttle_lever),
        ("sensor/altitude_sensor", altitude_sensor),
        ("sensor/gimbal_sensor", gimbal_sensor),
        ("sensor/lasers/laser_pointer", laser_pointer),
        ("sensor/lasers/optical_sensor", optical_sensor),
        ("sensor/navigation_table", navigation_table),
        ("sensor/velocity_sensor", velocity_sensor),
    ):
        build().write(forge / f"{name}.nbt")


if __name__ == "__main__":
    main()
