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


if __name__ == "__main__":
    portable_engine()
