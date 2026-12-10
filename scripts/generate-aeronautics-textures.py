#!/usr/bin/env python3
"""Draw the Auram Aeronautics texture set. Requires Pillow."""

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1] / "aeronautics/forge/src/main/resources/assets"
TAU = 2 * math.pi


def write_json(path, value):
    destination = ROOT / f"{path}.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def save(path, image, metadata=None, namespace="aeronautics"):
    destination = ROOT / namespace / "textures" / f"{path}.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination)
    if metadata is not None:
        destination.with_suffix(".png.mcmeta").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def crystal(name, colors):
    dark, light = colors
    tile = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            wave = (math.cos(TAU * (x + 2 * y) / 16)
                    + 0.55 * math.sin(TAU * (3 * x - y) / 16)
                    + 0.23 * math.cos(TAU * (5 * x + 4 * y) / 16))
            strength = min(1, max(0, (wave + 1.1) / 2.2))
            color = tuple(round(lo + strength * (hi - lo)) for lo, hi in zip(dark, light))
            tile.putpixel((x, y), (*color, 184 + round(47 * strength)))
    save(f"block/{name}", tile)
    connected = Image.new("RGBA", (128, 128))
    for y in range(8):
        for x in range(8):
            connected.paste(tile, (16 * x, 16 * y))
    save(f"block/{name}_connected", connected)


def flow(path, size, colors, frames=16, opacity=255):
    dark, light = colors
    strip = Image.new("RGBA", (size, size * frames))
    for frame in range(frames):
        phase = TAU * frame / frames
        for y in range(size):
            for x in range(size):
                a, b = TAU * x / size, TAU * y / size
                wave = math.sin(2 * a + b + phase) + 0.5 * math.cos(a - 3 * b - 2 * phase)
                factor = (wave + 1.5) / 3
                rgb = tuple(round(lo + factor * (hi - lo)) for lo, hi in zip(dark, light))
                strip.putpixel((x, y + frame * size), (*rgb, opacity))
    save(path, strip, {"animation": {"frametime": 2, "interpolate": True}})


def heat_and_noise():
    palette = Image.new("RGBA", (7, 2))
    palette.putdata([
        (44, 15, 9, 255), (107, 35, 8, 255), (168, 55, 10, 255), (227, 97, 19, 255),
        (253, 151, 41, 255), (255, 203, 96, 255), (255, 246, 203, 255),
        (13, 31, 48, 255), (20, 51, 80, 255), (16, 82, 121, 255), (25, 120, 158, 255),
        (42, 165, 198, 255), (108, 225, 233, 255), (214, 252, 240, 255),
    ])
    save("effects/fire_palette", palette, {"texture": {"blur": True}})
    ember = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(ember)
    draw.polygon([(8, 1), (12, 7), (8, 14), (5, 8)], fill="#e5661b")
    draw.polygon([(8, 5), (10, 8), (8, 12), (7, 8)], fill="#ffdb77")
    save("particle/hot_air_ember", ember)

    heat = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            streak = math.sin(TAU * (x + 2 * y) / 16)
            heat.putpixel((x, y), (255, 134 + round(30 * streak), 48, round(110 * (y / 15) ** 2)))
    save("special/heat_overlay", heat)
    flow("special/lava_still", 16, ((116, 22, 7), (255, 196, 61)), opacity=200)

    size = 256
    image = Image.new("RGB", (size, size))
    for y in range(size):
        for x in range(size):
            a, b = TAU * x / size, TAU * y / size
            channel = tuple(round(128 + 54 * math.sin(a * fx + b * fy)
                                  + 37 * math.cos(b * fx - a * fy)
                                  + 24 * math.sin((fx + fy) * (a + b)))
                            for fx, fy in ((4, 1), (3, 4), (2, 5)))
            image.putpixel((x, y), channel)
    save("special/noise_composed", image, {"texture": {"blur": True}})


def particles():
    for frame in range(3):
        dust = Image.new("RGBA", (16, 16))
        draw = ImageDraw.Draw(dust)
        draw.arc((1, 2 + frame, 15, 12 + frame), 188, 345, fill=(226, 242, 249, 180 - 38 * frame), width=2)
        draw.arc((3, 1 + frame, 14, 11 + frame), 210, 320, fill=(168, 210, 218, 140 - 25 * frame))
        save(f"particle/gust_{frame}", dust)
    for frame in range(1, 9):
        mote = Image.new("RGBA", (16, 16))
        draw = ImageDraw.Draw(mote)
        span = 3 + frame % 3
        color = (95 + frame * 9, 213, 194 + frame * 5, 205)
        draw.polygon([(8, 8 - span), (9, 7), (8 + span, 8), (9, 9),
                      (8, 8 + span), (7, 9), (8 - span, 8), (7, 7)], fill=color)
        draw.point((8, 8), fill="#e4ffed")
        save(f"particle/levitite{frame}", mote)
    for frame in range(1, 5):
        splash = Image.new("RGBA", (16, 16))
        draw = ImageDraw.Draw(splash)
        for x, y in ((1 + frame, 7), (4, 11 - frame), (9, 4), (13 - frame, 10 + frame)):
            draw.ellipse((x, y, x + 2, y + 2), fill=(94, 207, 192, 246 - 38 * frame))
        save(f"particle/levitite_splash{frame}", splash)

    for name, frames in (
        ("air_poof", [f"minecraft:generic_{frame}" for frame in range(7, -1, -1)]),
        ("propeller_air_flow", [f"minecraft:generic_{frame}" for frame in range(7, -1, -1)]),
        ("gust", [f"aeronautics:gust_{frame}" for frame in range(3)]),
        ("hot_air_ember", ["aeronautics:hot_air_ember"]),
        ("levitite_sparkle", [f"aeronautics:levitite{frame}" for frame in range(1, 9)]),
        ("levitite_splash", [f"aeronautics:levitite_splash{frame}" for frame in range(1, 5)]),
    ):
        write_json(f"aeronautics/particles/{name}", {"textures": frames})


def items_and_advancement():
    goggles = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(goggles)
    draw.line([(1, 8), (14, 8)], fill="#52393a", width=3)
    for x in (2, 9):
        draw.rounded_rectangle((x, 5, x + 4, 10), radius=1, fill="#c99448", outline="#513e34")
        draw.rectangle((x + 1, 7, x + 3, 9), fill="#5d9c9f")
        draw.point((x + 1, 7), fill="#bae4d8")
    save("item/aviators_goggles", goggles)

    armor = Image.new("RGBA", (64, 32))
    draw = ImageDraw.Draw(armor)
    draw.rectangle((0, 10, 31, 11), fill="#513f37")
    for x in (8, 13):
        draw.rectangle((x, 9, x + 2, 12), fill="#c99448")
        draw.point((x + 1, 11), fill="#63adac")
    save("models/armor/aviators_goggles_layer_1", armor)
    save("models/armor/aviators_goggles_layer_2", armor)

    bucket = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(bucket)
    draw.polygon([(3, 4), (13, 4), (11, 13), (6, 13)], fill="#b6c2bc", outline="#3b464b")
    draw.ellipse((4, 3, 12, 7), fill="#69ccc2", outline="#42645c")
    draw.line([(6, 7), (7, 12)], fill="#edf2d4", width=1)
    save("item/levitite_blend_bucket", bucket)

    disc = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(disc)
    draw.ellipse((1, 1, 14, 14), fill="#191e27", outline="#63736b")
    draw.ellipse((5, 5, 10, 10), fill="#a9d6d5", outline="#3e7880")
    draw.point((7, 7), fill="#f5e9c3")
    draw.arc((2, 2, 13, 13), 194, 285, fill="#3b4954")
    save("item/music_disc_cloud_skipper", disc)
    save("block/music_discs/aeronautics/music_disc_cloud_skipper", disc, namespace="amendments")

    powder = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(powder)
    for x, y, size in ((2, 11, 2), (5, 10, 4), (8, 9, 4), (11, 11, 3), (7, 7, 2), (12, 7, 1)):
        draw.ellipse((x, y, x + size, y + size), fill="#d6ce8b", outline="#9e9666")
    save("item/end_stone_powder", powder)

    tile = Image.new("RGB", (16, 16), "#254450")
    draw = ImageDraw.Draw(tile)
    for x in (0, 8):
        draw.line((x, 15, x + 7, 0), fill="#386778", width=2)
    draw.line((0, 0, 15, 0), fill="#648787")
    draw.line((0, 15, 15, 15), fill="#19343e")
    save("gui/advancement", tile)


def integration_assets():
    write_json("minecraft/atlases/blocks", {"sources": [
        {"type": "single", "resource": f"aeronautics:fluid/levitite_blend_{flow}"}
        for flow in ("still", "flow")
    ]})
    write_json("minecraft/sounds", {"music.menu": {"sounds": [
        {"name": "aeronautics:music.mammatus", "type": "event", "stream": True}
    ]}})

    write_json("aeronautics/simulated/search_aliases/balloon", {
        "term": ["balloon", "hot air", "airship"],
        "results": ["aeronautics:adjustable_burner", "aeronautics:steam_vent", "#aeronautics:shaftless_envelope"],
    })
    write_json("aeronautics/simulated/sections/aeronautics", {
        "title": {"text": {"translate": "aeronautics.simulated_section.aeronautics"},
                  "background": "#bb264450"},
        "sprite": "aeronautics:banner",
        "priority": 1000,
        "only_animate_on_hover": True,
    })

    tracks = {}
    for name in ("windstream", "cirrus", "glide", "mammatus"):
        tracks[f"aeronautics:music/{name}"] = {
            "title": name.capitalize(), "album": "Auram Flight", "author": "Auram",
            "cover": "create_aeronautics", "customId": f"aeronautics:music.{name}",
        }
    tracks["aeronautics:music_disc.cloud_skipper"] = {
        "title": "Cloud Skipper", "album": "Auram Flight", "author": "Auram", "cover": "cloud_skipper",
    }
    write_json("musicnotification/musics", tracks)
    for cover, sky, balloon in (("create_aeronautics", "#284d5d", "#e4bd73"),
                               ("cloud_skipper", "#3d3356", "#88bdc3")):
        toast = Image.new("RGB", (20, 20), sky)
        draw = ImageDraw.Draw(toast)
        draw.rounded_rectangle((2, 13, 17, 16), radius=2, fill="#9fbac4")
        draw.ellipse((5, 3, 14, 11), fill=balloon, outline="#423c40")
        draw.line((7, 11, 8, 13), fill="#362e37")
        draw.line((12, 11, 11, 13), fill="#362e37")
        draw.rectangle((8, 13, 11, 14), fill="#91634e")
        save(f"gui/sprites/toast/{cover}", toast, namespace="musicnotification")


if __name__ == "__main__":
    crystal("levitite", ((15, 80, 73), (124, 223, 179)))
    crystal("pearlescent_levitite", ((74, 55, 113), (218, 186, 220)))
    flow("fluid/levitite_blend_still", 16, ((31, 100, 92), (111, 229, 185)), opacity=225)
    flow("fluid/levitite_blend_flow", 32, ((26, 92, 111), (93, 210, 184)), opacity=225)
    heat_and_noise()
    particles()
    items_and_advancement()
    integration_assets()
