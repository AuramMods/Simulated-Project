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
    "copper": "minecraft:block/cut_copper",
    "lens": "minecraft:block/cyan_stained_glass",
    "dial": "minecraft:block/quartz_block_top",
    "dim": "minecraft:block/brown_terracotta",
    "signal": "minecraft:block/redstone_block",
    "particle": "create:block/andesite_casing",
}


def write(name, *parts, textures=None):
    write_block(MODELS / f"{name}.json", TEXTURES | (textures or {}), parts)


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


def write_optics():
    foot = box((1, 0, 2), (15, 3, 14), "case")
    body = box((3, 3, 3), (13, 12, 13), "steel")
    lens = box((5, 5, 1), (11, 11, 3), "lens")
    for name, trim in (("laser_sensor", "brass"), ("optical_sensor", "iron"), ("laser_pointer", "copper")):
        bezel = box((4, 4, 2), (12, 12, 4), trim)
        battery = box((5, 5, 13), (11, 11, 15), "case")
        housing = [foot, body, bezel, battery]
        static_parts = housing if name == "laser_pointer" else [*housing, lens]
        write(f"{name}/block", *static_parts)
        write(f"{name}/block_powered", *static_parts, box((7, 11, 4), (9, 13, 6), "signal"))
        write(f"{name}/item", foot, body, bezel, battery, lens)
        if name == "laser_pointer":
            write(f"{name}/lens_off", lens)
            write(f"{name}/lens_on", box((5, 5, 1), (11, 11, 3), "signal"))
    write("optical_sensor/voxel_shape", foot, body, lens)


def write_receivers():
    deck = box((1, 0, 1), (15, 3, 15), "case")
    housing = box((3, 3, 4), (13, 9, 12), "steel")
    for name, tip in (("directional_linked_receiver", "copper"), ("modulating_linked_receiver", "brass")):
        antenna = [box((x, 8, 6), (x + 2, 14, 8), "iron") for x in (4, 10)]
        antenna += [box((3, 13, 5), (7, 15, 9), tip), box((9, 13, 5), (13, 15, 9), tip)]
        write(f"{name}/block", deck, housing, *antenna)
        write(f"{name}/block_powered", deck, housing, *antenna, box((6, 4, 3), (10, 7, 4), "signal"))
        write(f"{name}/item", deck, housing, *antenna)
    write("modulating_linked_receiver/gold_plate", box((4, 9, 4), (12, 10, 12), "brass"))


def write_gauges():
    base = box((1, 0, 1), (15, 3, 15), "case")
    case = box((3, 3, 7), (13, 12, 13), "steel")
    face = box((2, 3, 5), (14, 14, 8), "brass")
    radial = [face, box((4, 5, 4), (12, 12, 5), "dial")]
    linear = [face, box((5, 4, 4), (11, 13, 5), "dial")]
    needle = box((7.5, 7, 3), (8.5, 12, 4), "signal")
    indicator = box((7, 3, 3), (9, 5, 4), "signal")
    write("altitude_sensor/block", base, case)
    write("altitude_sensor/item", base, case, *radial, needle)
    write("altitude_sensor/radial_case", *radial)
    write("altitude_sensor/linear_case", *linear)
    write("altitude_sensor/radial_hand", needle)
    write("altitude_sensor/linear_hand", box((4, 8, 3), (12, 9, 4), "signal"))
    write("altitude_sensor/indicator", indicator)

    post = box((5, 3, 5), (11, 7, 11), "iron")
    compass = [box((4, 8, 4), (12, 9, 12), "dial"), *rim(8, 10, 5, "brass")]
    hand = box((7, 9, 4), (9, 10, 12), "signal", ("y", 22.5))
    gimbal = rim(7, 9, 7, "copper")
    write("gimbal_sensor/block", base, post)
    write("gimbal_sensor/compass", *compass)
    write("gimbal_sensor/gimbal", *gimbal)
    write("gimbal_sensor/needle", hand)
    write("gimbal_sensor/redstone_indicator", indicator)
    write("gimbal_sensor/item", base, post, *compass, *gimbal, hand)

    table = box((0, 7, 0), (16, 11, 16), "wood")
    chart = box((2, 11, 2), (14, 12, 14), "dial")
    pointer = box((7, 12, 3), (9, 13, 12), "copper", ("y", 45))
    write("navigation_table/block", base, post, table, chart)
    write("navigation_table/nav_table_pointer", pointer)
    write("navigation_table/redstone_indicator", indicator)
    write("navigation_table/item", base, post, table, chart, pointer)

    shell = [base, box((2, 3, 2), (4, 14, 13), "case"), box((12, 3, 2), (14, 14, 13), "case"),
             box((4, 12, 4), (12, 15, 11), "steel")]
    plumb = [box((7.5, 6, 7), (8.5, 13, 9), "iron"), box((6, 4, 6), (10, 7, 10), "brass")]
    write("tilt_sensor/block", *shell)
    write("tilt_sensor/block_powered_1", *shell, box((2, 7, 2), (4, 9, 3), "signal"))
    write("tilt_sensor/block_powered_2", *shell, box((12, 7, 2), (14, 9, 3), "signal"))
    write("tilt_sensor/pendulum", *plumb)
    write("tilt_sensor/item", *shell, *plumb)

    rotor = [box((6, 7, 6), (10, 9, 10), "steel")]
    for angle in (0, 45):
        rotor.extend([box((1, 7.5, 7), (15, 8.5, 9), "brass", ("y", angle)),
                      box((7, 7.5, 1), (9, 8.5, 15), "brass", ("y", angle))])
    horizontal = [base, box((1, 3, 4), (3, 12, 12), "steel"), box((13, 3, 4), (15, 12, 12), "steel")]
    vertical = [base, box((4, 3, 1), (12, 12, 3), "steel"), box((4, 3, 13), (12, 12, 15), "steel")]
    write("velocity_sensor/block_horizontal", *horizontal)
    write("velocity_sensor/block_vertical", *vertical)
    write("velocity_sensor/diode", indicator)
    write("velocity_sensor/fan", *rotor)
    write("velocity_sensor/item", *horizontal, *rotor)


def write_redstone():
    plinth = box((0, 0, 1), (16, 3, 15), "case")
    rack = box((2, 3, 2), (14, 10, 14), "steel")
    coil = rim(8, 11, 6, "copper")
    for style, light in (("block", "dim"), ("block_powered", "signal"), ("block_discharging", "brass"),
                         ("block_inverted", "iron"), ("block_inverted_powered", "signal")):
        write(f"redstone_inductor/{style}", plinth, rack, *coil, box((5, 5, 0), (11, 8, 2), light))
    write("redstone_inductor/redstone_indicator", box((7, 9, 0), (9, 11, 1), "signal"))
    write("redstone_inductor/item", plinth, rack, *coil, box((5, 5, 0), (11, 8, 2), "dim"))

    panel = box((2, 3, 2), (14, 9, 14), "steel")
    for side in ("back", "middle"):
        for mode, material in (("off", "dim"), ("on", "signal")):
            write(f"redstone_accumulator/block_{side}_{mode}", plinth, panel,
                  box((3, 8, 4), (13, 10, 12), material))
    write("redstone_accumulator/block_front", plinth, panel, box((3, 8, 4), (13, 10, 12), "copper"))
    write("redstone_accumulator/item", plinth, panel, box((3, 8, 4), (13, 10, 12), "copper"))
    write("redstone_accumulator/diode", box((7, 8, 2), (9, 10, 3), "signal"))
    for mode, material in (("off", "dim"), ("on", "signal")):
        write(f"redstone_accumulator/torch_{mode}", box((7, 9, 7), (9, 14, 9), material))

    magnet = [plinth, box((3, 3, 4), (6, 13, 12), "iron"), box((10, 3, 4), (13, 13, 12), "iron"),
              box((6, 3, 4), (10, 7, 12), "copper")]
    write("redstone_magnet/block", *magnet)
    write("redstone_magnet/block_powered", *magnet, box((6, 7, 5), (10, 10, 11), "signal"))
    write("redstone_magnet/item", *magnet)


def write_portable_engine():
    materials = {
        "0": "simulated:block/portable_engine/red",
        "warm": "simulated:block/portable_engine/heated_overlay",
        "superheated": "simulated:block/portable_engine/superheated_overlay",
        "particle": "simulated:block/custom_break_particles/portable_engine/red",
    }
    chassis = [
        box((1, 0, 1), (15, 3, 15), "steel"),
        box((3, 3, 4), (13, 13, 13), "0"),
        box((4, 13, 5), (12, 15, 12), "iron"),
        box((5, 5, 13), (11, 12, 15), "steel"),
        box((6, 6, 14), (10, 10, 16), "brass"),
        box((2, 4, 3), (14, 12, 4), "0"),
    ]
    for x in (4, 7, 10):
        chassis.append(box((x, 14, 8), (x + 1.2, 15.4, 11), "steel"))
    write("portable_engine/block", *chassis, textures=materials)

    def fittings(base, trim, mouth):
        result = {
            "hatch_bottom": box((4, 3.4, 2.7), (12, 5.2, 4.0), base),
            "hatch_top": box((4, 9.3, 2.7), (12, 10.4, 4.0), base),
            "mouth": box((5.2, 5.2, 12.0), (10.8, 9.5, 12.9), mouth),
        }
        for name, x in (("left", 2.1), ("right", 13.9)):
            result[f"exhaust_pipe_{name}"] = box((x - 0.8, 8.8, 4.4), (x + 0.8, 10.5, 11.5), base)
            result[f"exhaust_outlet_{name}"] = box((x - 1.0, 8.4, 10.9), (x + 1.0, 10.9, 13), trim)
        return result

    standard = fittings("iron", "brass", "steel")
    for prefix, parts in (
        ("", standard),
        ("heated/", fittings("warm", "warm", "warm")),
        ("superheated/", fittings("superheated", "superheated", "superheated")),
    ):
        for name, element in parts.items():
            write(f"portable_engine/{prefix}{name}", element, textures=materials)
    write("portable_engine/item", *chassis, *standard.values(), textures=materials)


def write_docking_connector():
    base = [box((1, 0, 1), (15, 2.5, 15), "case"), box((3, 2.5, 3), (13, 6, 13), "steel"),
            box((3.3, 6, 3.3), (12.7, 12.5, 12.7), "steel")]
    collar = box((4, 3, 4), (12, 13, 12), "iron")
    probe = [box((6, 4, 6), (10, 15, 10), "steel"), box((4.5, 14, 4.5), (11.5, 16, 11.5), "brass")]
    write("docking_connector/block", *base, box((6, 3, 1.8), (10, 4.5, 3), "dim"))
    write("docking_connector/block_powered", *base, box((6, 3, 1.8), (10, 4.5, 3), "signal"))
    write("docking_connector/main_piston_1", collar)
    write("docking_connector/main_piston_2", *probe)
    write("docking_connector/side_piston_1", box((-1.4, -0.5, -1.4), (1.4, 8.5, 1.4), "steel"))
    write("docking_connector/side_piston_2", box((-0.7, -14, -0.7), (0.7, 0.5, 0.7), "iron"))
    write("docking_connector/foot", box((-2.7, -1.8, -1.2), (2.7, 0.8, 1.2), "brass"),
          box((-2.1, -3.6, -0.8), (2.1, -1.8, 0.8), "steel"))
    write("docking_connector/item", *base, collar, *probe,
          *(box((x, 12, z), (x + 2, 15, z + 2), "brass")
            for x in (2, 12) for z in (2, 12)))


def write_linked_typewriter():
    housing = [box((1, 0, 1), (15, 2, 15), "case"),
               box((2, 2, 2), (14, 6, 9), "steel"),
               box((2, 2, 9), (14, 4.5, 14), "brass"),
               box((1, 6, 3), (15, 7, 8), "wood")]
    dim = box((6, 6.9, 3.2), (10, 7.7, 4.4), "dim")
    lit = box((6, 6.9, 3.2), (10, 7.7, 4.4), "signal")
    key = box((-0.7, 0, -0.7), (0.7, 0.8, 0.7), "dial")
    space = box((-3.8, 0, -0.65), (3.8, 0.8, 0.65), "dial")
    write("linked_typewriter/block", *housing, dim)
    write("linked_typewriter/block_powered", *housing, lit)
    write("linked_typewriter/carriage", box((-6, 0, -1.5), (6, 2.5, 1.5), "iron"),
          box((-4.8, 2.5, -0.8), (4.8, 4.8, 0.8), "dial"))
    write("linked_typewriter/key", key)
    write("linked_typewriter/key_spacebar", space)
    caps = [box((x - 0.65, y, z - 0.65), (x + 0.65, y + 0.85, z + 0.65), "dial")
            for y, z, xs in ((5, 10, range(3, 14, 2)), (4, 12, range(2, 15, 2))) for x in xs]
    write("linked_typewriter/item", *housing, dim, *caps, box((4, 3.6, 13.4), (12, 4.6, 14.6), "dial"))


if __name__ == "__main__":
    write_assembler()
    write_steering_wheel()
    write_bearing()
    write_transmission()
    write_springs()
    write_optics()
    write_receivers()
    write_gauges()
    write_redstone()
    write_portable_engine()
    write_docking_connector()
    write_linked_typewriter()
