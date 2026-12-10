#!/usr/bin/env python3
"""Generate Auram's Offroad machine and tire models."""

import json
import math
from pathlib import Path


MODELS = (
    ("small_tire", 9, 4),
    ("tire", 15.5, 6),
    ("large_tire", 20, 8),
    ("monstrous_tire", 30, 12),
)
SEGMENTS = 20
MODEL_ROOT = (
    Path(__file__).resolve().parents[1]
    / "offroad/forge/src/main/resources/assets/offroad/models"
)
TEXTURES = {
    "sidewall": "minecraft:block/black_concrete",
    "tread": "minecraft:block/polished_blackstone",
    "groove": "minecraft:block/polished_deepslate",
    "rim": "minecraft:block/iron_block",
    "hub": "create:block/brass_block",
}
MACHINE_TEXTURES = {
    "case": "create:block/andesite_casing",
    "plate": "minecraft:block/iron_block",
    "steel": "minecraft:block/polished_deepslate",
    "brass": "create:block/brass_block",
    "lamp": "minecraft:block/white_concrete",
    "particle": "create:block/andesite_casing",
}
FACES = ("down", "up", "north", "south", "west", "east")


def cuboid(start: tuple, end: tuple, texture: str) -> dict:
    return {
        "from": start,
        "to": end,
        "faces": {face: {"texture": f"#{texture}", "uv": (0, 0, 16, 16)} for face in FACES},
    }


def write_model(path: str, model: dict) -> None:
    destination = MODEL_ROOT / f"{path}.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")


def write_block(path: str, *elements: dict) -> None:
    write_model(f"block/{path}", {
        "parent": "minecraft:block/block",
        "textures": MACHINE_TEXTURES,
        "elements": elements,
    })


def make_mesh(radius: float, width: float) -> str:
    vertices = []
    faces = []

    def ring(distance: float, height: float) -> list[int]:
        indices = []
        for segment in range(SEGMENTS):
            angle = math.tau * segment / SEGMENTS
            vertices.append(
                (
                    0.5 + distance * math.cos(angle),
                    height,
                    0.5 + distance * math.sin(angle),
                )
            )
            indices.append(len(vertices))
        return indices

    shoulder = radius * 0.91
    sidewall = radius * 0.57
    rim = radius * 0.46
    hub = radius * 0.22
    rings = [
        ring(hub, -width * 0.41),
        ring(rim, -width * 0.30),
        ring(sidewall, -width * 0.39),
        ring(shoulder, -width * 0.48),
        ring(radius, -width * 0.30),
        ring(radius, width * 0.30),
        ring(shoulder, width * 0.48),
        ring(sidewall, width * 0.39),
        ring(rim, width * 0.30),
        ring(hub, width * 0.41),
    ]
    bands = ["rim", "rim", "sidewall", "tread", "tread", "tread", "sidewall", "rim", "rim"]

    for inner, outer, band in zip(rings, rings[1:], bands):
        for segment in range(SEGMENTS):
            adjacent = (segment + 1) % SEGMENTS
            material = "groove" if band == "tread" and segment % 4 == 1 else band
            faces.append((material, (inner[segment], outer[segment], outer[adjacent], inner[adjacent])))

    for face_ring, sign in ((rings[0], -1), (rings[-1], 1)):
        vertices.append((0.5, sign * width * 0.41, 0.5))
        center = len(vertices)
        for segment in range(SEGMENTS):
            adjacent = (segment + 1) % SEGMENTS
            indices = (center, face_ring[adjacent], face_ring[segment])
            faces.append(("hub", indices if sign > 0 else indices[::-1]))

    lines = ["mtllib tire.mtl", "o auram_tire"]
    lines.extend(f"v {x:.6f} {y:.6f} {z:.6f}" for x, y, z in vertices)
    lines.extend(["vt 0 0", "vt 1 0", "vt 1 1", "vt 0 1"])
    for material in TEXTURES:
        lines.append(f"usemtl {material}")
        for face_material, indices in faces:
            if face_material == material:
                lines.append("f " + " ".join(f"{index}/{uv}" for uv, index in enumerate(indices, 1)))
    return "\n".join(lines) + "\n"


def write_tire(name: str, radius: float, width: float) -> None:
    directory = MODEL_ROOT / "item" / name
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "tire.obj").write_text(make_mesh(radius / 16, width / 16), encoding="utf-8")
    materials = "\n\n".join(f"newmtl {name}\nmap_Kd #{name}" for name in TEXTURES)
    (directory / "tire.mtl").write_text(materials + "\n", encoding="utf-8")

    model = {
        "loader": "forge:obj",
        "model": f"offroad:models/item/{name}/tire.obj",
        "automatic_culling": False,
        "textures": dict(TEXTURES, particle=TEXTURES["sidewall"]),
    }
    (directory / "block.json").write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    item_scale = round(min(0.95, 6.5 / radius), 3)
    model["transform"] = {"translation": [0, 0.5, 0]}
    model["display"] = {
        "gui": {"rotation": [60, 25, 0], "scale": [item_scale] * 3},
        "ground": {"scale": [item_scale * 0.6] * 3},
        "fixed": {"rotation": [90, 0, 0], "scale": [item_scale] * 3},
        "thirdperson_righthand": {"rotation": [60, 35, 0], "scale": [item_scale * 0.7] * 3},
        "firstperson_righthand": {"rotation": [65, 30, 0], "scale": [item_scale * 0.7] * 3},
    }
    (directory / "item.json").write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")


def write_wheel_mount() -> None:
    case = cuboid((2, 1, 4), (14, 15, 16), "case")
    flange = cuboid((4, 2, 2), (12, 14, 5), "steel")
    pin = cuboid((6, 2, 7), (10, 5, 11), "brass")
    write_block("wheel_mount/block", case, flange, pin)
    write_block("wheel_mount/diode_left", cuboid((3, 11, 1), (5, 13, 2), "lamp"))
    write_block("wheel_mount/diode_right", cuboid((11, 11, 1), (13, 13, 2), "lamp"))
    write_block("wheel_mount/tele_outer", cuboid((5, 5, 0), (11, 11, 9), "steel"))
    write_block("wheel_mount/tele_inner", cuboid((6, 6, -6), (10, 10, 7), "plate"))
    write_block("wheel_mount/mount", cuboid((4, 4, -15), (12, 12, -10), "steel"),
                cuboid((6, 6, -16), (10, 10, -13), "brass"))
    write_block("wheel_mount/spring_upper", cuboid((6, 12, 0), (10, 16, 4), "brass"))
    write_block("wheel_mount/spring_middle", cuboid((7, -1, 1), (9, 13, 3), "plate"))
    write_block("wheel_mount/spring_lower", cuboid((6, -4, 0), (10, -1, 4), "steel"))
    write_block("wheel_mount/item", case, flange,
                cuboid((5, 5, -2), (11, 11, 3), "steel"),
                cuboid((6, 6, -4), (10, 10, -1), "plate"))


def write_borehead_bearing() -> None:
    casing = cuboid((2, 2, 2), (14, 14, 13), "case")
    collar = cuboid((3, 3, 12), (13, 13, 16), "steel")
    rib_horizontal = cuboid((0, 6, 4), (16, 10, 11), "brass")
    rib_vertical = cuboid((6, 0, 4), (10, 16, 11), "brass")
    write_block("borehead_bearing/horizontal", casing, collar, rib_horizontal)
    write_block("borehead_bearing/vertical", casing, collar, rib_vertical)
    write_block("borehead_bearing/item", casing, collar, rib_horizontal,
                cuboid((4, 4, 16), (12, 12, 17), "plate"))


def write_rock_cutting_wheel() -> None:
    base = cuboid((2, 2, 3), (14, 14, 15), "steel")
    shoe_horizontal = cuboid((1, 5, 12), (15, 11, 16), "case")
    shoe_vertical = cuboid((5, 1, 12), (11, 15, 16), "case")
    write_block("rockcutting_wheel/block_horizontal", base, shoe_horizontal)
    write_block("rockcutting_wheel/block_vertical", base, shoe_vertical)

    teeth = []
    for index, angle in enumerate((-45, -22.5, 0, 22.5)):
        for start, end in (
            ((-4, 7 - index * 0.02, 6), (20, 9 + index * 0.02, 10)),
            ((6, 6.9 - index * 0.02, -4), (10, 9.1 + index * 0.02, 20)),
        ):
            tooth = cuboid(start, end, "plate")
            tooth["rotation"] = {"origin": (8, 8, 8), "axis": "y", "angle": angle}
            teeth.append(tooth)
    write_block("rockcutting_wheel/wheel", *teeth,
                cuboid((1, 6, 1), (15, 10, 15), "steel"),
                cuboid((5, 5, 5), (11, 11, 11), "brass"))
    write_block("rockcutting_wheel/item", base, shoe_horizontal,
                cuboid((1, 4, 15), (15, 12, 17), "plate"),
                cuboid((4, 3, 14), (12, 13, 18), "brass"))


if __name__ == "__main__":
    for tire in MODELS:
        write_tire(*tire)
    write_wheel_mount()
    write_borehead_bearing()
    write_rock_cutting_wheel()
