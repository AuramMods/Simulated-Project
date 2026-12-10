#!/usr/bin/env python3
"""Draw the Forge creative inventory banners. Requires Pillow."""

import json
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 162, 18
FRAMES = 8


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

    root = ROOT / "offroad/forge/src/main/resources/assets/offroad/textures/gui/sprites"
    root.mkdir(parents=True, exist_ok=True)
    sheet.save(root / "banner.png")
    metadata = {"animation": {"frametime": 5, "width": WIDTH, "height": HEIGHT}}
    (root / "banner.png.mcmeta").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    offroad_banner()
