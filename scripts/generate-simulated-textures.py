#!/usr/bin/env python3
"""Draw the Simulated Forge texture replacements with Pillow."""

import json
import math
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw


ROOT = (Path(__file__).resolve().parents[1]
        / "simulated/forge/src/main/resources/assets/simulated/textures")
DYES = {
    "black": "#303237", "blue": "#4c5aaa", "brown": "#83553b", "cyan": "#3e9b99",
    "gray": "#616971", "green": "#657c3f", "light_blue": "#7dabc9", "light_gray": "#a8aaa9",
    "lime": "#a2b345", "magenta": "#ae628c", "orange": "#cf844b", "pink": "#d48ea6",
    "purple": "#8062a0", "red": "#ab5251", "white": "#ddd6bd", "yellow": "#d4ad53",
}


def save(path, image):
    target = ROOT / f"{path}.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target)


def shade(color, amount):
    return tuple(max(0, min(255, channel + amount)) for channel in color)


def painted_plate(color):
    paint = ImageColor.getrgb(color)
    tile = Image.new("RGBA", (16, 16))
    for y in range(tile.height):
        for x in range(tile.width):
            grain = (21 * x + 19 * y + 7 * x * y) % 11 - 5
            tile.putpixel((x, y), (*shade(paint, grain + 6 - y), 255))
    draw = ImageDraw.Draw(tile)
    draw.rectangle((0, 0, 15, 15), outline=shade(paint, -30))
    draw.line((1, 1, 14, 1), fill=shade(paint, 27))
    draw.line((1, 14, 14, 14), fill=shade(paint, -21))
    for x in (2, 13):
        for y in (3, 12):
            draw.point((x, y), fill="#46403a")
            draw.point((x, y - 1), fill="#c7bb9b")
    return tile


def portable_engine():
    for dye, color in DYES.items():
        panel = painted_plate(color)
        save(f"block/portable_engine/{dye}", panel)
        save(f"block/custom_break_particles/portable_engine/{dye}", panel)
    for name, warm, hot in (
        ("heated_overlay", (231, 73, 24), (255, 221, 131)),
        ("superheated_overlay", (31, 158, 224), (174, 250, 244)),
    ):
        tile = Image.new("RGBA", (16, 16))
        for y in range(tile.height):
            for x in range(tile.width):
                center = 1.0 - abs(x - 7.5) / 8
                streak = ((x + 2 * y) % 5) / 4
                glow = 0.6 * center + 0.4 * streak
                color = tuple(round(coal + (ember - coal) * glow) for coal, ember in zip(warm, hot))
                tile.putpixel((x, y), (*color, round(45 + 180 * glow)))
        save(f"block/portable_engine/{name}", tile)


def fittings():
    for dye, color in DYES.items():
        panel = painted_plate(color)
        save(f"block/handle/{dye}_handle", panel)

        canvas = Image.new("RGB", (16, 16), color)
        draw_canvas = ImageDraw.Draw(canvas)
        for mark in range(0, 16, 4):
            draw_canvas.line((mark, 0, mark, 15), fill=shade(ImageColor.getrgb(color), -21))
            draw_canvas.point((mark + 1, 4), fill="#dcd1a8")
            draw_canvas.point((mark + 1, 12), fill="#dcd1a8")
        save(f"block/symmetric_sail/side_{dye}", canvas)

        plate = Image.new("RGB", (32, 32))
        for y in (0, 16):
            for x in (0, 16):
                plate.paste(panel.convert("RGB"), (x, y))
        label = ImageDraw.Draw(plate)
        label.rectangle((0, 12, 31, 21), fill=shade(ImageColor.getrgb(color), -17))
        label.line((0, 12, 31, 12), fill=shade(ImageColor.getrgb(color), 33))
        label.line((0, 21, 31, 21), fill=shade(ImageColor.getrgb(color), -35))
        save(f"block/nameplate/{dye}_nameplate", plate)

    save("block/handle/iron_handle", painted_plate("#89938f"))
    save("block/handle/copper_handle", painted_plate("#b7795d"))


def tethers_and_springs():
    coil = Image.new("RGB", (16, 16), "#9b774d")
    draw_coil = ImageDraw.Draw(coil)
    for mark in range(-12, 16, 4):
        draw_coil.line((0, mark, 15, mark + 11), fill="#c7a06a", width=2)
        draw_coil.line((0, mark + 2, 15, mark + 13), fill="#624629", width=1)
    save("block/rope_winch/winch_coil", coil)
    strip = Image.new("RGB", (16, 32))
    strip.paste(coil, (0, 0))
    strip.paste(coil, (0, 16))
    save("block/rope_winch/winch_coil_scroll", strip)

    ribbon = Image.new("RGB", (16, 16), "#83603f")
    draw_rope = ImageDraw.Draw(ribbon)
    for y in range(-8, 16, 4):
        draw_rope.line((0, y, 15, y + 7), fill="#bc9768", width=2)
        draw_rope.line((0, y + 2, 15, y + 9), fill="#6d4d30")
    save("block/rope_particle", ribbon)

    for name, size, dark, light in (
        ("small_spring", 16, "#51464b", "#d5a78a"),
        ("spring", 16, "#44474c", "#c3cbd1"),
        ("large_spring", 32, "#4d605f", "#b2ccc1"),
    ):
        wire = Image.new("RGB", (size, size), dark)
        paint = ImageDraw.Draw(wire)
        paint.rectangle((0, size // 4, size - 1, size // 2), fill=light)
        paint.line((0, size // 2 - 2, size - 1, size // 2 - 2), fill="#dedacd")
        save(f"block/spring/{name}", wire)


def merging_glue():
    sheet = Image.new("RGBA", (16, 16))
    paint = ImageDraw.Draw(sheet)
    for x, y, radius in ((3, 4, 3), (10, 5, 4), (8, 11, 4), (13, 13, 2)):
        paint.ellipse((x - radius, y - radius, x + radius, y + radius), fill=(195, 142, 61, 170))
        paint.point((x - 1, y - 1), fill=(251, 223, 135, 235))
    save("block/merging_glue/merging_glue", sheet)
    strand = Image.new("RGBA", (16, 16))
    paint = ImageDraw.Draw(strand)
    paint.line((2, 15, 13, 0), fill=(172, 119, 40, 238), width=3)
    paint.line((2, 15, 13, 0), fill=(247, 195, 85, 242))
    save("block/merging_glue/strand", strand)


def items():
    for name, color, incomplete in (
        ("engine_assembly", "#bb7849", False), ("incomplete_engine_assembly", "#bb7849", True),
        ("gyroscopic_mechanism", "#74aaa2", False), ("incomplete_gyroscopic_mechanism", "#74aaa2", True),
    ):
        tile = Image.new("RGBA", (16, 16))
        draw = ImageDraw.Draw(tile)
        draw.rounded_rectangle((2, 3, 13, 13), radius=2, fill="#5d6261", outline="#263136")
        draw.ellipse((4, 4, 11, 11), fill=color, outline="#333e40")
        draw.rectangle((6, 6, 9, 9), fill="#e5d5a6")
        if incomplete:
            draw.line((1, 12, 14, 12), fill="#d19d58", width=2)
        else:
            draw.rectangle((4, 11, 11, 13), fill=color, outline="#39413e")
        save(f"item/{name}", tile)

    tile = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(tile)
    draw.polygon([(2, 2), (11, 2), (14, 5), (14, 13), (2, 13)], fill="#ddcead", outline="#64523f")
    draw.rectangle((4, 4, 11, 10), fill="#a9bbb3")
    draw.line((5, 9, 10, 6), fill="#40676a", width=2)
    draw.line((4, 11, 11, 11), fill="#806b52")
    save("item/contraption_diagram", tile)

    tile = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(tile)
    draw.polygon([(5, 4), (11, 4), (13, 12), (10, 14), (5, 14), (3, 12)], fill="#b97d35", outline="#634530")
    draw.rectangle((5, 2, 11, 5), fill="#cbab78", outline="#6b5135")
    draw.rectangle((5, 8, 11, 11), fill="#e9cf9b")
    draw.point((6, 6), fill="#fff1bc")
    save("item/honey_glue", tile)

    tile = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(tile)
    draw.arc((1, 3, 12, 13), 15, 320, fill="#b18556", width=2)
    draw.ellipse((8, 6, 14, 12), fill="#d0b075", outline="#594c3e")
    draw.rectangle((9, 8, 12, 10), fill="#58605a")
    save("item/rope_coupling", tile)

    tile = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(tile)
    draw.line([(5, 14), (11, 12), (5, 10), (11, 8), (5, 6), (11, 4), (5, 2)],
              fill="#c9a66a", width=2)
    draw.line((3, 14, 11, 14), fill="#686a63")
    draw.line((5, 1, 13, 1), fill="#686a63")
    save("item/spring", tile)

    jar = Image.new("RGBA", (16, 16))
    surface = ImageDraw.Draw(jar)
    surface.rounded_rectangle((0, 0, 15, 15), radius=3, fill=(220, 153, 45, 119), outline=(191, 119, 21, 192))
    surface.line((2, 3, 8, 3), fill=(255, 221, 141, 223), width=2)
    save("special/honey_glue", jar)


def diagrams_and_particles():
    for name, size in (("small", 16), ("medium", 32), ("large", 48)):
        cloth = Image.new("RGB", (size * 2, size), "#e7d6b0")
        draw = ImageDraw.Draw(cloth)
        draw.rectangle((1, 1, size * 2 - 2, size - 2), outline="#857051")
        for x in range(4, size * 2 - 3, 4):
            draw.line((x, 3, x, size - 4), fill="#c4b38b")
        for y in range(4, size - 3, 4):
            draw.line((3, y, size * 2 - 4, y), fill="#c4b38b")
        save(f"entity/diagram_{name}", cloth)

    for prefix, tint in (("magnet", (229, 94, 70)), ("magnet0", (104, 207, 203))):
        for frame in range(1, 6):
            tile = Image.new("RGBA", (8, 8))
            draw = ImageDraw.Draw(tile)
            radius = 2 + min(2, (frame + 1) // 2)
            draw.arc((4 - radius, 4 - radius, 3 + radius, 3 + radius),
                     frame * 34, frame * 34 + 127, fill=(*tint, 245 - 23 * frame))
            draw.point((4, 3), fill=(*tint, 175 - 16 * frame))
            save(f"particle/{prefix}{frame}", tile)

    definitions = ROOT.parent / "particles"
    definitions.mkdir(parents=True, exist_ok=True)
    for name, textures in (
        ("auger_indicator", [f"minecraft:glitter_{i}" for i in range(7, -1, -1)]),
        ("magnet_field", [f"simulated:magnet{i}" for i in range(1, 6)]),
        ("magnet_field2", [f"simulated:magnet0{i}" for i in range(1, 6)]),
    ):
        (definitions / f"{name}.json").write_text(json.dumps({"textures": textures}, indent=2) + "\n")


def effect_textures():
    ridges = Image.new("RGB", (64, 64))
    for y in range(64):
        for x in range(64):
            a, b = math.tau * x / 64, math.tau * y / 64
            ridge = abs(math.sin(3 * a + 2 * b + 0.65 * math.sin(4 * b)))
            branches = abs(math.sin(a - 5 * b + 0.55 * math.cos(3 * a)))
            light = round(20 + 160 * (1 - min(ridge, branches)) ** 3)
            ridges.putpixel((x, y), (light, light, light))
    save("effects/cracks", ridges)

    noise = Image.new("L", (32, 32))
    for y in range(32):
        for x in range(32):
            noise.putpixel((x, y), (x * 53 + y * 113 + x * y * 17) & 255)
    save("effects/dither", noise)

    palettes = {
        "diagram_palette": [
            "#3a535b", "#547882", "#6d9e97", "#a5ba9e", "#e4ce92", "#dfa36d", "#b67558", "#895c67",
            "#334452", "#466a81", "#5c8f9d", "#83b3ac", "#b0c4a3", "#ced3a4", "#e3deaa", "#f7efc4",
        ],
        "fire_palette": [
            "#30171c", "#6c3029", "#9b482e", "#c96636", "#e88b48", "#f7b86d", "#fff1ba",
            "#18283d", "#27445e", "#3b6d84", "#4b93a5", "#6bb7bd", "#a2d1c2", "#d1f0d8",
        ],
    }
    for name, colors in palettes.items():
        palette = Image.new("RGB", (len(colors) // 2, 2))
        palette.putdata([ImageColor.getrgb(color) for color in colors])
        save(f"effects/{name}", palette)
    for name, clamp in (("diagram_palette", True), ("dither", False), ("fire_palette", True)):
        path = ROOT / f"effects/{name}.png.mcmeta"
        path.write_text(json.dumps({"texture": {"blur": True, "clamp": clamp}}, indent=2) + "\n")


if __name__ == "__main__":
    portable_engine()
    fittings()
    tethers_and_springs()
    merging_glue()
    items()
    diagrams_and_particles()
    effect_textures()
