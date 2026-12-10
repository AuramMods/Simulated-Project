#!/usr/bin/env python3
"""Draw the Forge creative inventory banners. Requires Pillow."""

import json
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 162, 18
FRAMES = 8


def write_banner(module, sheet):
    root = ROOT / f"{module}/forge/src/main/resources/assets/{module}/textures/gui/sprites"
    root.mkdir(parents=True, exist_ok=True)
    sheet.save(root / "banner.png")
    metadata = {"animation": {"frametime": 5, "width": WIDTH, "height": HEIGHT}}
    (root / "banner.png.mcmeta").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def offroad_banner():
    sheet = Image.new("RGB", (WIDTH, HEIGHT * FRAMES))
    for frame in range(FRAMES):
        tile = Image.new("RGB", (WIDTH, HEIGHT), "#1c2425")
        draw = ImageDraw.Draw(tile)
        draw.rectangle((1, 1, 160, 16), fill="#2d3939", outline="#101715")
        draw.rectangle((2, 2, 159, 3), fill="#51615d")
        draw.rectangle((2, 14, 159, 15), fill="#192623")
        for x in range(110 + frame, 161, 8):
            draw.polygon([(x, 4), (x + 3, 4), (x - 5, 13), (x - 8, 13)], fill="#3b4b46")
        for x in (127, 149):
            draw.ellipse((x - 7, 2, x + 6, 15), fill="#0f1515", outline="#6e7972")
            draw.ellipse((x - 4, 5, x + 3, 12), fill="#b29859", outline="#536460")
            draw.arc((x - 4, 5, x + 3, 12), frame * 45, frame * 45 + 102, fill="#ebd394", width=1)
            draw.point((x, 8), fill="#3b453e")
        sheet.paste(tile, (0, frame * HEIGHT))

    write_banner("offroad", sheet)


def aeronautics_banner():
    sheet = Image.new("RGB", (WIDTH, HEIGHT * FRAMES))
    for frame in range(FRAMES):
        sky = Image.new("RGB", (WIDTH, HEIGHT), "#365f78")
        draw = ImageDraw.Draw(sky)
        draw.rectangle((1, 1, 160, 16), fill="#548ba0", outline="#29495d")
        draw.line((2, 2, 159, 2), fill="#83b4b6")
        for x, y, length in ((90, 5, 24), (105, 13, 19), (149, 6, 17), (140, 16, 20)):
            x += frame - 4
            draw.rounded_rectangle((x, y, x + length, y + 2), radius=1, fill="#a9d3cd")
        draw.ellipse((126, 3, 138, 11), fill="#e7c883", outline="#755748")
        draw.rectangle((130, 12, 134, 14), fill="#69544e")
        draw.point((132, 13), fill="#b9916d")
        sheet.paste(sky, (0, frame * HEIGHT))
    write_banner("aeronautics", sheet)


if __name__ == "__main__":
    offroad_banner()
    aeronautics_banner()
