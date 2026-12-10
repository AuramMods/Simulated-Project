#!/usr/bin/env python3
"""Generate Auram's Offroad tire models from the in-game tire radii."""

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
    / "offroad/forge/src/main/resources/assets/offroad/models/item"
)
TEXTURES = {
    "sidewall": "minecraft:block/black_concrete",
    "tread": "minecraft:block/polished_blackstone",
    "groove": "minecraft:block/polished_deepslate",
    "rim": "minecraft:block/iron_block",
    "hub": "create:block/brass_block",
}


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
    directory = MODEL_ROOT / name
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


if __name__ == "__main__":
    for tire in MODELS:
        write_tire(*tire)
