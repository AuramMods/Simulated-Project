#!/usr/bin/env python3
"""Draw the Simulated Forge texture replacements with Pillow."""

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

    ribbon = Image.new("RGBA", (16, 16))
    draw_rope = ImageDraw.Draw(ribbon)
    draw_rope.rectangle((5, 0, 10, 15), fill="#83603f")
    for y in (1, 5, 9, 13):
        draw_rope.line((5, y, 10, y + 2), fill="#c5a276", width=2)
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


if __name__ == "__main__":
    portable_engine()
    fittings()
    tethers_and_springs()
    merging_glue()
