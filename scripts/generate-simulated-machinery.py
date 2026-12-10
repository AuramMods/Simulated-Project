#!/usr/bin/env python3
"""Generate Auram's Simulated transmission, controls, and suspension meshes."""

from pathlib import Path

from minecraft_model_shapes import box, write_block


MODELS = (Path(__file__).resolve().parents[1]
          / "simulated/forge/src/main/resources/assets/simulated/models")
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
    write_block(MODELS / "block" / f"{name}.json", TEXTURES | (textures or {}), parts)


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


def write_auger():
    core = box((6, 0, 6), (10, 16, 10), "steel")
    flight = []
    # The auger flight climbs one step for each eighth of a turn.
    for quarter, (x, z, right, back) in enumerate((
        (1.5, 6.5, 8.5, 9.5), (6.5, 1.5, 9.5, 8.5),
        (7.5, 6.5, 14.5, 9.5), (6.5, 7.5, 9.5, 14.5),
    )):
        for step, rotation in ((0, None), (1, ("y", -45))):
            y = 0.7 + (quarter * 2 + step) * 1.8
            flight.append(box((x, y, z), (right, y + 2.4, back), "iron", rotation))
    chuck = box((4, 0, 4), (12, 2, 12), "brass")
    shroud = [box((x, 0, z), (x + 2, 16, z + 2), "case") for x in (0, 14) for z in (0, 14)]
    write("auger_shaft/axis_y", core, chuck, *flight)
    write("auger_shaft/axis_y_encased", core, chuck, *flight, *shroud)
    write("auger_shaft/cog_axis_y", core, *cog(11, 14, 7, "steel"))
    write("auger_shaft/cog", core, *cog(2, 5, 9, "brass"))
    write("auger_shaft/block", core, chuck, *flight, *shroud)
    write("auger_shaft/item", core, chuck, *flight)
    write("auger_cog/item", core, *cog(2, 5, 8, "brass"))
    ends = {
        "x": [box((0, 14, 0), (2, 16, 16), "iron"), box((14, 14, 0), (16, 16, 16), "iron")],
        "y": [box((4, 14, 4), (12, 16, 12), "iron")],
        "z": [box((0, 14, 0), (16, 16, 2), "iron"), box((0, 14, 14), (16, 16, 16), "iron")],
    }
    for axis, parts in ends.items():
        write(f"auger_shaft/bracket_top_{axis}", *parts)
    write("auger_shaft/connection_top", box((4, 14, 4), (12, 16, 12), "brass"))
    for state, material in (("off", "dim"), ("on", "signal")):
        write(f"auger_shaft/redstone_top_{state}", box((1, 12.2, 1), (15, 14, 15), material))


def write_directional_gearshift():
    barrel = [box((4, 3, 4), (12, 13, 12), "steel"),
              box((4, 3.5, 2), (12, 12.5, 14), "iron", ("x", 45))]
    axle = box((6.8, 7.8, 6.8), (9.2, 13, 9.2), "brass")
    write("directional_gearshift/barrel", *barrel)
    write("directional_gearshift/barrel_shaft", axle)
    for orientation in ("horizontal", "vertical"):
        horizontal = orientation == "horizontal"
        plates = ([box((0, y, 0), (16, y + 3, 16), "case") for y in (0, 13)] if horizontal
                  else [box((x, 0, 0), (x + 3, 16, 16), "case") for x in (0, 13)])
        write(f"directional_gearshift/{orientation}/middle", *plates)
        for name, z in (("left", 14), ("right", 0)):
            start = (0, 2, z) if horizontal else (2, 0, z)
            end = (16, 14, z + 2) if horizontal else (14, 16, z + 2)
            plate = box(start, end, "steel")
            for state, light in (("", "dim"), ("_powered", "signal")):
                lamps = [box((x, 7, z), (x + 2, 9, z + 2.1), light) for x in (5, 9)]
                write(f"directional_gearshift/{orientation}/{name}{state}", plate, *lamps)
        if horizontal:
            write("directional_gearshift/item", *plates, *barrel, axle)


def write_absorber():
    mount = box((0, 0, 0), (16, 4, 16), "case")
    indicator = box((4, 1, 0), (12, 2.5, 0.5), "dim")
    arm = [box((x, -1.4, 2), (x + 2, 1.4, 14), "brass") for x in (2, 12)]
    hat = [box((1, 0, 1), (15, 2.5, 15), "steel"),
           box((3, -4, 3), (13, 0, 13), "iron")]
    sponge = {
        "dry": "minecraft:block/sponge",
        "wet": "minecraft:block/wet_sponge",
    }
    write("absorber/block", mount, indicator)
    write("absorber/block_powered", mount, box((4, 1, 0), (12, 2.5, 0.5), "signal"))
    write("absorber/arm", *arm)
    write("absorber/hat", *hat)
    write("absorber/pivot", box((0, -1, 7), (16, 1, 9), "steel"))
    for moisture in sponge:
        write(f"absorber/sponge_{moisture}", box((2, 0, 2), (14, 8.5, 14), moisture), textures=sponge)
    write("absorber/item", mount, indicator, box((1.5, 4, 1.5), (14.5, 12.5, 14.5), "dry"),
          box((2, 12.5, 2), (14, 15, 14), "steel"), textures=sponge)


def write_rope_parts():
    materials = {"twine": "minecraft:block/oak_planks", "particle": "minecraft:block/oak_planks"}
    write("rope/rope", box((7, 0, 7), (9, 16, 9), "twine"), textures=materials)
    write("rope/knot", box((6.25, 6.25, 6.25), (9.75, 9.75, 9.75), "twine"), textures=materials)
    housing = [box((2, 2, 4), (14, 14, 6), "steel"),
               box((4, 4, 1), (12, 12, 4), "iron"), box((6, 6, -2), (10, 10, 2), "brass")]
    write("rope_connector/block_horizontal", *housing)
    write("rope_connector/block_vertical", *housing)
    write("rope_connector/knot", box((5, 5, 6), (11, 11, 10), "twine"), textures=materials)
    write("rope_connector/item", box((3, 0, 3), (13, 2, 13), "steel"),
          box((4, 2, 4), (12, 5, 12), "iron"), box((6, 5, 6), (10, 7, 10), "brass"))

    floor = box((1, 2, 1), (15, 4, 14), "case")
    case = [box((x, 4, 2), (x + 2, 14, 13), "steel") for x in (1, 13)]
    winding_material = {"rope": "simulated:block/rope_winch/winch_coil"}
    windings = [box((x, 4, 4), (x + 1.4, 12, 12), "rope", ("x", 45)) for x in (4, 6, 8, 10)]
    spindle = box((0, 6, 6), (16, 10, 10), "iron")
    write("rope_winch/block_horizontal", floor, *case)
    write("rope_winch/block_vertical", box((2, 0, 1), (14, 2, 14), "case"), *case)
    write("rope_winch/rope_coil", *windings, textures=winding_material)
    write("rope_winch/shaft", spindle)
    write("rope_winch/item", floor, *case, *windings, spindle, textures=winding_material)


def write_throttle_lever():
    base = box((3.5, -1.5, 3), (12.5, 3, 13), "case")
    rack = [box((x, 2, 4), (x + 1.2, 5, 12), "brass") for x in (4, 10.8)]
    rod = box((7.25, 0, 6.8), (8.75, 18.5, 9.2), "iron")
    grip = box((6.75, 17, 5.5), (9.25, 20.5, 10.5), "wood")
    latch = box((7.7, 16.5, 9.6), (8.3, 20, 11.3), "brass")
    diode = box((6, 2.8, 3), (10, 3.4, 4), "signal")
    write("throttle_lever/block", base, *rack)
    write("throttle_lever/handle", rod, grip)
    write("throttle_lever/button", latch)
    write("throttle_lever/diode", diode)
    write("throttle_lever/item", base, *rack, diode, rod, grip, latch)


def write_handles_and_nameplates():
    metals = {"0": "simulated:block/handle/iron_handle", "particle": "minecraft:block/iron_block"}
    horizontal = [box((x, 6, 1), (x + 3, 10, 6), "0") for x in (0, 13)]
    horizontal.append(box((1.5, 6.6, -1.2), (14.5, 9.4, 1.5), "0"))
    vertical = [box((6, y, 1), (10, y + 3, 6), "0") for y in (0, 13)]
    vertical.append(box((6.6, 1.5, -1.2), (9.4, 14.5, 1.5), "0"))
    write("handle/block_horizontal", *horizontal, textures=metals)
    write("handle/block_vertical", *vertical, textures=metals)
    write("handle/item", *horizontal, textures=metals)

    finish = {"0": "simulated:block/nameplate/white_nameplate"}
    for name in ("left", "middle", "right", "single", "item"):
        left = int(name in ("left", "single", "item"))
        right = 16 - int(name in ("right", "single", "item"))
        plate = box((left, 3, 13.5), (right, 13, 16), "0")
        edges = [box((left, y, 13), (right, y + 0.8, 14), "brass") for y in (3, 12.2)]
        write(f"nameplate/{'item' if name == 'item' else 'block_' + name}", plate, *edges, textures=finish)


def write_sails_and_glue():
    sail_materials = {"0": "create:block/sail/canvas_white", "1": "simulated:block/symmetric_sail/side_white",
                      "particle": "create:block/sail/canvas_white"}
    cloth = box((1, 7.6, 1), (15, 8.4, 15), "0")
    frame = [box((0, 6.8, z), (16, 9.2, z + 1), "1") for z in (0, 15)]
    frame += [box((x, 6.8, 1), (x + 1, 9.2, 15), "1") for x in (0, 15)]
    for name in ("block", "item"):
        write(f"symmetric_sail/{name}", cloth, *frame, textures=sail_materials)

    gel = box((0, 0.15, 0), (16, 0.15, 16), "gel")
    gel["faces"] = {face: gel["faces"][face] for face in ("up", "down")}
    write("merging_glue/block", gel, textures={"gel": "simulated:block/merging_glue/merging_glue"})
    write("pedal_shaft/shaft_sixteenth", box((6, 6, 15), (10, 10, 16), "iron"))
    write("quarter_shaft", box((6, 6, 12), (10, 10, 16), "steel"))


def write_diagrams():
    for name, tip in (("small", 0), ("medium", -8), ("large", -16)):
        paper = f"simulated:entity/diagram_{name}"
        board = box((tip, 0, tip), (16 - tip, 1, 16 - tip), "wood")
        board["faces"]["up"]["texture"] = "#paper"
        write_block(MODELS / "entity" / f"contraption_diagram_{name}.json",
                    TEXTURES | {"paper": paper, "particle": paper}, [board])


def write_tools():
    shaft = box((7, -15, 7), (9, 12.5, 9), "steel")
    grip = box((6.5, -13, 6.5), (9.5, -2, 9.5), "wood")
    jewel = box((7, 9, 7), (9, 15, 9), "lens")
    halo = rim(7.6, 8.4, 2.8, "brass")
    inner = box((7.1, 7.1, 7.1), (8.9, 8.9, 8.9), "lens")
    outer = [box((x, y, 6.6), (x + 0.5, y + 0.5, 9.4), "copper")
             for x in (6.6, 8.9) for y in (6.6, 8.9)]
    staff = {
        "core": [jewel],
        "core_glow": [box((6.8, 8.9, 6.8), (9.2, 15.2, 9.2), "lens")],
        "ring": halo,
        "sigma": [box((8, 8, 7.85), (9.5, 13, 8.15), "brass")],
        "inner_cube": [inner],
        "outer_cube": outer,
        "item": [shaft, grip, jewel, *halo, *outer],
    }
    tool_display = {
        "gui": {"rotation": [15, -35, -38], "translation": [-1, 4, 0], "scale": [0.58, 0.58, 0.58]},
        "firstperson_righthand": {"rotation": [0, -15, -18], "scale": [0.65, 0.65, 0.65]},
        "thirdperson_righthand": {"rotation": [0, 0, -24], "scale": [0.65, 0.65, 0.65]},
    }
    for name, parts in staff.items():
        write_block(MODELS / "item/creative_physics_staff" / f"{name}.json", TEXTURES, parts,
                    display=tool_display if name == "item" else None)

    launcher = {
        "item": [
            box((4, 4, 3), (12, 7.5, 12), "copper"),
            box((6, 5, 1.5), (10, 7, 14.5), "iron"),
            box((6, 1.5, 9), (10, 5, 12), "wood"),
            box((5, 3.5, 12), (11, 8.5, 15.5), "steel"),
        ],
        "plunger_tether": [
            box((-2, -2, -2.7), (2, 2, -1.5), "dim"),
            box((-0.6, -0.6, -1.5), (0.6, 0.6, 0.6), "iron"),
        ],
        "spool_joint": [box((-1, -1, 0), (1, 1, 3.4), "brass")],
        "tether_spool": [
            box((-1.3, -1.5, -1.5), (-0.6, 1.5, 1.5), "steel"),
            box((0.6, -1.5, -1.5), (1.3, 1.5, 1.5), "steel"),
            box((-0.6, -1.2, -1.2), (0.6, 1.2, 1.2), "wood"),
        ],
    }
    for name, parts in launcher.items():
        write_block(MODELS / "item/plunger_launcher" / f"{name}.json", TEXTURES, parts,
                    display={"gui": {"rotation": [25, 125, 0], "scale": [0.9, 0.9, 0.9]}} if name == "item" else None)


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
    write_auger()
    write_directional_gearshift()
    write_absorber()
    write_rope_parts()
    write_throttle_lever()
    write_handles_and_nameplates()
    write_sails_and_glue()
    write_diagrams()
    write_tools()
