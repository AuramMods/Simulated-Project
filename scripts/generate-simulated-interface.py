#!/usr/bin/env python3
"""Draw the Simulated Forge screens and HUD textures with Pillow."""

import json
from pathlib import Path

from PIL import Image, ImageDraw


ASSETS = Path(__file__).resolve().parents[1] / "simulated/forge/src/main/resources/assets/simulated"
GUI = ASSETS / "textures/gui"
INK = "#28343a"
BRASS = "#b89360"
PAPER = "#e3d5b6"
PALE = "#fbebcb"
TEAL = "#327878"


def save(name, image):
    path = GUI / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def write_json(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(contents, indent=2) + "\n", encoding="utf-8")


def sheet(width=256, height=256):
    canvas = Image.new("RGBA", (width, height))
    return canvas, ImageDraw.Draw(canvas)


def frame(draw, rect, fill=PAPER, edge=INK):
    x0, y0, x1, y1 = rect
    draw.rectangle(rect, fill=fill, outline=edge)
    draw.line((x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=PALE)
    draw.line((x0 + 1, y1 - 1, x1 - 1, y1 - 1), fill=BRASS)


def arrow(draw, x, y, direction, ink=INK, size=5):
    shapes = {
        "left": [(-size, 0), (size, -size), (size, size)],
        "right": [(size, 0), (-size, -size), (-size, size)],
        "up": [(0, -size), (-size, size), (size, size)],
        "down": [(0, size), (-size, -size), (size, -size)],
    }
    draw.polygon([(x + dx, y + dy) for dx, dy in shapes[direction]], fill=ink)


def gauges():
    canvas, draw = sheet()
    frame(draw, (0, 0, 41, 205))
    frame(draw, (7, 4, 24, 201), "#3a5159")
    for y in range(11, 200, 10):
        length = 12 if (y - 11) % 20 == 0 else 5
        draw.line((27, y, 27 + length, y), fill=INK)
    draw.rectangle((48, 0, 57, 199), fill="#4ea5a1", outline="#286963")
    draw.line((50, 2, 50, 197), fill="#8bd2ba")
    frame(draw, (64, 0, 89, 15), "#dcb781")
    arrow(draw, 70, 8, "left", size=3)
    save("altitude_sensor", canvas)

    canvas, draw = sheet()
    frame(draw, (0, 0, 181, 98))
    frame(draw, (15, 52, 162, 71), "#7a8781")
    for x in range(27, 153, 8):
        draw.line((x, 55, x, 60), fill=PALE)
    draw.rectangle((0, 100, 119, 115), fill="#8fc0ad", outline="#478884")
    draw.rectangle((193, 4, 195, 23), fill=INK)
    draw.rectangle((188, 4, 191, 7), fill="#e8bf75", outline=INK)
    save("modulating_linked_receiver", canvas)

    canvas, draw = sheet()
    frame(draw, (0, 0, 222, 30), "#3f545b")
    for x in range(10, 218, 6):
        draw.line((x, 8, x, 24 if x % 30 == 10 else 18), fill="#8eaba3")
    draw.line((111, 4, 111, 26), fill="#ead2a0", width=2)
    draw.rectangle((0, 32, 222, 62), fill=(31, 42, 50, 168))
    frame(draw, (224, 0, 232, 17), "#ddb574")
    draw.line((228, 3, 228, 13), fill=INK)
    draw.line((239, 0, 239, 19), fill=PALE, width=2)
    save("steering_wheel", canvas)

    canvas, draw = sheet(32, 32)
    for y, height in ((0, 6), (7, 10), (18, 5)):
        draw.rectangle((0, y, 13, y + height - 1), fill="#665142", outline=INK)
        draw.line((2, y + 2, 11, y + 2), fill=BRASS)
    save("assembler", canvas)


def keyboard():
    canvas, draw = sheet()
    frame(draw, (0, 0, 245, 126))
    frame(draw, (9, 20, 236, 87), "#c9b89b")
    draw.line((9, 94, 236, 94), fill=BRASS)
    frame(draw, (0, 145, 213, 242))
    frame(draw, (8, 195, 203, 220), PALE)
    for start, end in ((0, 17), (18, 35)):
        frame(draw, (start, 127, end, 144), "#b2bcae")
    draw.polygon([(36, 137), (45, 127), (53, 137)], fill=INK)
    for left, color in ((60, "#ccaf7b"), (73, "#9da1a0")):
        draw.rectangle((left, 127, left + 13, 140), fill=color, outline=INK)
        draw.line((left + 2, 129, left + 10, 129), fill=PALE)
    arrow(draw, 4, 247, "left", size=3)
    arrow(draw, 14, 247, "right", size=3)
    draw.rectangle((113, 127, 130, 144), fill="#b5544b", outline=INK)
    draw.line((117, 131, 126, 140), fill=PALE, width=2)
    draw.line((126, 131, 117, 140), fill=PALE, width=2)
    save("linked_typewriter/linked_typewriter", canvas)

    canvas, draw = sheet()
    frame(draw, (0, 0, 237, 194))
    frame(draw, (9, 43, 228, 168), "#c8c1ae")
    frame(draw, (0, 195, 190, 224), "#ded6bd")
    frame(draw, (0, 225, 213, 254), "#e8d8b5")
    save("linked_typewriter/linked_typewriter_keys", canvas)

    canvas, draw = sheet(6, 6)
    draw.rectangle((0, 0, 5, 5), fill="#565c5a", outline=PALE)
    save("sprites/widgets/item_background", canvas)
    write_json(GUI / "sprites/widgets/item_background.png.mcmeta", {
        "gui": {"scaling": {"type": "nine_slice", "width": 6, "height": 6, "border": 2}},
    })


def icons():
    canvas, draw = sheet(64, 64)
    for x, end in ((0, 8), (16, 13)):
        draw.rectangle((x + 2, 2, x + 4, 13), fill=INK)
        draw.line((x + 5, 7, x + end, 7), fill=BRASS, width=2)
        arrow(draw, x + end, 7, "right", size=2)
    draw.line((3, 23, 12, 23), fill=INK, width=2)
    draw.line((7, 19, 7, 28), fill=INK, width=2)
    for y in (20, 24, 28):
        draw.line((19, y, 28, y), fill=INK, width=2)
    draw.line((35, 19, 44, 28), fill=INK, width=2)
    draw.line((44, 19, 35, 28), fill=INK, width=2)
    draw.ellipse((51, 19, 61, 29), outline=INK, width=2)
    draw.line((53, 24, 59, 24), fill=TEAL, width=2)
    for i, direction in enumerate(("up", "left", "down", "right")):
        arrow(draw, 7 + i * 16, 39, direction, size=4)
    save("icons", canvas)

    canvas, draw = sheet(16, 16)
    draw.rounded_rectangle((4, 1, 12, 10), radius=3, outline="#ccab71", width=2)
    draw.rounded_rectangle((2, 7, 14, 14), radius=1, fill=BRASS, outline=INK)
    draw.rectangle((7, 9, 8, 12), fill=INK)
    save("lock", canvas)


def diagram():
    canvas, draw = sheet(512, 256)
    frame(draw, (0, 64, 255, 255), "#b29b77")
    frame(draw, (8, 71, 246, 242), "#dbcdb0")
    frame(draw, (256, 0, 351, 127), "#f0e3c7")
    for y in range(10, 125, 5):
        draw.line((263, y, 345, y), fill="#d5c4a4")
    frame(draw, (256, 128, 367, 239), "#edcf91")
    frame(draw, (240, 0, 250, 9), "#cfba8c")
    line = "#44565a"

    draw.ellipse((35, 19, 44, 27), outline=line, width=2)
    draw.line((42, 27, 46, 30), fill=line, width=2)
    for x, y in ((48, 0), (48, 48), (32, 48)):
        draw.ellipse((x + 3, y + 3, x + 12, y + 12), outline=line)
        draw.line((x + 8, y + 1, x + 8, y + 14), fill=line)
        draw.line((x + 1, y + 8, x + 14, y + 8), fill=line)
    draw.rectangle((19, 54, 29, 61), fill=line)
    draw.arc((21, 49, 27, 56), 180, 360, fill=line, width=2)
    for x, y in ((0, 48), (32, 32), (48, 32), (48, 16)):
        draw.line((x + 4, y + 13, x + 11, y + 5), fill=TEAL, width=2)
        arrow(draw, x + 11, y + 5, "up", TEAL, 2)
    for x, direction in ((0, "left"), (16, "right")):
        arrow(draw, x + 8, 24, direction, "#8a7c69", 4)
        arrow(draw, x + 8, 40, direction, line, 4)
    for x, y, direction in ((196, 54, "left"), (244, 54, "right"), (211, 51, "down"), (227, 51, "up")):
        arrow(draw, x, y, direction, line, 3)
    save("diagram", canvas)

    for name, size, step in (("math_greeble_1", (128, 128), 16), ("math_greeble_2", (64, 64), 12),
                             ("easter_egg_greeble", (64, 128), 16)):
        accents, marks = sheet(*size)
        for y in range(2, size[1] - 5, step):
            for x in range(2, size[0] - 8, step):
                marks.line((x, y + 5, x + 3, y + 1, x + 6, y + 4, x + 8, y), fill="#9e927a")
                marks.point((x + 4, y + 7), fill="#a79677")
        save(name, accents)


def banners_and_panels():
    frames = Image.new("RGB", (162, 144))
    for step in range(8):
        tile = Image.new("RGB", (162, 18), "#34494d")
        draw = ImageDraw.Draw(tile)
        draw.rectangle((1, 1, 160, 16), outline="#738d87")
        for x in range(115, 157, 12):
            draw.ellipse((x, 3, x + 10, 14), fill="#1c3032", outline=BRASS)
            draw.arc((x + 2, 5, x + 8, 12), step * 45, step * 45 + 150, fill=PALE)
        frames.paste(tile, (0, step * 18))
    save("sprites/banner", frames)
    save("sprites/default_banner", frames.crop((0, 0, 162, 18)))
    write_json(GUI / "sprites/banner.png.mcmeta", {
        "animation": {"frametime": 5, "width": 162, "height": 18},
    })

    canvas, draw = sheet(16, 16)
    frame(draw, (0, 0, 15, 15), "#485e60")
    draw.line((4, 4, 11, 11), fill="#728a81")
    save("advancement", canvas)

    canvas, draw = sheet()
    frame(draw, (7, 1, 114, 109), "#7d918b")
    for x in (19, 49, 79):
        for y in (27, 52, 77):
            frame(draw, (x, y, x + 16, y + 15), PAPER)
    draw.rectangle((16, 112, 24, 151), fill=TEAL)
    save("linked_remote", canvas)

    write_json(ASSETS / "atlases/gui.json", {
        "sources": [{"type": "directory", "source": "gui/sprites", "prefix": ""}],
    })


def inventory_resources():
    index = ASSETS / "simulated"
    for key, term, result in (
        ("docking_port", "docking port", "simulated:docking_connector"),
        ("glue", "glue", "minecraft:slime_ball"),
        ("gyro", "gyroscopic", "simulated:gimbal_sensor"),
        ("sensor", "sensor", "simulated:navigation_table"),
    ):
        write_json(index / f"search_aliases/{key}.json", {"term": term, "results": [result]})
    write_json(index / "sections/simulated.json", {
        "sprite": "simulated:banner",
        "only_animate_on_hover": True,
        "priority": 0,
        "title": {
            "text": {"translate": "simulated.simulated_section.simulated"},
            "background": "#bb34494d",
            "color": "#fff3d6",
            "secondary_color": "#d5c7a8",
        },
    })

    for key, texture, width, height, cell, rows in (
        ("doodles", "math_greeble_2", 64, 64, 16, 3),
        ("equations", "math_greeble_1", 128, 128, 32, 4),
        ("easter_eggs", "easter_egg_greeble", 64, 128, 16, 5),
    ):
        definition = {
            "texture": f"simulated:textures/gui/{texture}.png",
            "width": width,
            "height": height,
            "slices": [[x, y, cell, 16] for y in range(0, rows * 16, 16) for x in range(0, width, cell)],
        }
        if key == "easter_eggs":
            definition["weight"] = 0.2
        write_json(index / f"greebles/{key}.json", definition)

    write_json(ASSETS.parent / "minecraft/atlases/blocks.json", {
        "sources": [{"type": "single", "resource": f"simulated:entity/diagram_{size}"}
                    for size in ("small", "medium", "large")],
    })


if __name__ == "__main__":
    gauges()
    keyboard()
    icons()
    diagram()
    banners_and_panels()
    inventory_resources()
