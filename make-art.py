#!/usr/bin/env python3
"""Draws the theme's pictures from PCValley's own sprites (in art/), into theme/:

    python3 make-art.py     (needs Pillow)

Everything is drawn on a 480x270 canvas, then made 4 times bigger without smoothing, so one sprite pixel is 4x4 screen
pixels: the same size as in the game at 1920x1080.

  theme/texture/background/homescreen.png      1920x1080  the valley by day, behind the home screen
  theme/texture/background/functionscreen.png  1920x1080  the valley at night, behind the function screen
  theme/sce_sys/pic1.png                       1920x1080  the valley by day with the title
  theme/texture/preview.png                    740x416    the same, small: shown in Settings > Themes
  theme/sce_sys/icon0.png                      512x512    the logo
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art")
OUT = os.path.join(HERE, "theme")
W, H, SCALE = 480, 270, 4
HORIZON = 182  # where the grass starts

SKY_TOP, SKY_LOW = (74, 134, 194), (150, 182, 208)
NIGHT_TOP, NIGHT_LOW = (14, 18, 40), (52, 58, 98)
HILL_FAR, HILL_NEAR = (100, 148, 104), (79, 141, 60)
GRASS = (79, 141, 60)
YELLOW = (255, 220, 120)


def sprite(name):
    return Image.open(os.path.join(ART, name + ".png")).convert("RGBA")


def put(canvas, name, x, y):
    im = sprite(name)
    canvas.alpha_composite(im, (x, y))


def bands(canvas, top, low, bottom, step=6):
    """The sky in flat bands, like the logo's."""
    for y in range(0, bottom, step):
        k = y / bottom
        colour = tuple(round(a + (b - a) * k) for a, b in zip(top, low)) + (255,)
        canvas.paste(colour, (0, y, W, min(y + step, bottom)))


def hills(canvas):
    """Two rows of hills on the horizon, in steps of 2 pixels."""
    for x in range(W):
        far = HORIZON - 14 + round(5 * math.sin(x / 37) + 3 * math.sin(x / 13 + 1)) // 2 * 2
        near = HORIZON - 6 + round(3 * math.sin(x / 23 + 2)) // 2 * 2
        canvas.paste(HILL_FAR + (255,), (x, far, x + 1, HORIZON))
        canvas.paste(HILL_NEAR + (255,), (x, near, x + 1, HORIZON))


def cloud(canvas, x, y, width):
    white, shade = (240, 244, 250, 255), (206, 220, 236, 255)
    canvas.paste(white, (x + 6, y, x + width - 6, y + 4))
    canvas.paste(white, (x, y + 4, x + width, y + 10))
    canvas.paste(shade, (x, y + 10, x + width, y + 12))


def sky(night):
    canvas = Image.new("RGBA", (W, H))
    bands(canvas, NIGHT_TOP if night else SKY_TOP, NIGHT_LOW if night else SKY_LOW, HORIZON)
    if night:
        rng = random.Random(4)
        for _ in range(70):
            x, y = rng.randrange(W), rng.randrange(HORIZON - 30)
            canvas.putpixel((x, y), (255, 255, 230, 255) if rng.random() < 0.3 else (170, 176, 210, 255))
        moon = Image.new("L", (W, H))
        ImageDraw.Draw(moon).ellipse([400, 20, 419, 39], fill=255)
        ImageDraw.Draw(moon).ellipse([407, 16, 426, 35], fill=0)  # a crescent: cut away by a second circle
        canvas.paste((236, 232, 200, 255), mask=moon)
    else:
        cloud(canvas, 34, 24, 44)
        cloud(canvas, 300, 46, 30)
        cloud(canvas, 410, 16, 52)
    return canvas


def valley(night=False):
    canvas = Image.new("RGBA", (W, H))  # the land: clear where the sky shows through
    hills(canvas)

    ground = Image.new("RGBA", (W, H - HORIZON))
    for y in range(0, ground.height, 16):
        for x in range(0, W, 16):
            ground.alpha_composite(sprite("grass"), (x, y))
    canvas.alpha_composite(ground, (0, HORIZON))

    # The pond, bottom right, with sand around it.
    for y in range(226, H, 16):
        for x in range(330, W, 16):
            edge = y == 226 or x == 330
            put(canvas, "sand" if edge else "water", x, y)
    put(canvas, "sand", 314, 258)

    # The path from the shop's door to the bottom of the screen.
    for y in range(214, H, 16):
        put(canvas, "path", 88, y)
    for x in range(104, 314, 16):
        put(canvas, "path", x, 246)

    # The shop: two rows of roof, then a brick wall with the door.
    left, roof_top, tiles = 40, 166, 7
    put(canvas, "roof_left_end", left, roof_top)
    put(canvas, "roof_left_end_low", left, roof_top + 16)
    for i in range(1, tiles - 1):
        put(canvas, "roof_mid_top", left + i * 16, roof_top)
        put(canvas, "roof_mid_bottom", left + i * 16, roof_top + 16)
    put(canvas, "roof_right_end", left + (tiles - 1) * 16, roof_top)
    put(canvas, "roof_right_end_low", left + (tiles - 1) * 16, roof_top + 16)
    for i in range(tiles):
        put(canvas, "door" if i == 3 else "wall_brick", left + i * 16, roof_top + 32)

    # Things on the grass.
    for name, x, y in [
        ("tree", 4, 150), ("tree", 160, 158), ("tree", 236, 196), ("tree", 440, 170), ("tree", 284, 168),
        ("bush", 196, 200), ("bush", 20, 236), ("rock", 300, 214), ("rock", 140, 250),
        ("fish_stall", 268, 226),
        ("pc_tower", 112, 222), ("player_shadow", 120, 236), ("player", 120, 222),
        ("mars_sleep" if night else "mars_idle", 344, 212),
    ]:
        put(canvas, name, x, y)
    for x, y in [(176, 222), (36, 220), (380, 194), (406, 210), (140, 212)]:
        put(canvas, "flower", x, y)

    if night:
        # The land under the moon: darker and bluer. The sky has its own night colours.
        canvas = ImageChops.multiply(canvas, Image.new("RGBA", (W, H), (112, 124, 178, 255)))
    out = sky(night)
    out.alpha_composite(canvas)
    return out


def title(canvas):
    """The banner's "PC VALLEY" and its line under it, on top of the picture."""
    banner = Image.open(os.path.join(ART, "banner.png")).convert("RGB")
    banner = banner.resize((banner.width // SCALE, banner.height // SCALE), Image.NEAREST)
    left = (W - banner.width) // 2
    for y in range(banner.height):
        for x in range(30, banner.width - 30):  # not the two computers at the sides
            r, g, b = banner.getpixel((x, y))
            if (r, g, b) == YELLOW or (y > 66 and r > 200 and g > 200 and b > 200):
                canvas.putpixel((left + x, 34 + y), (r, g, b, 255))
    return canvas


def big(canvas):
    return canvas.resize((W * SCALE, H * SCALE), Image.NEAREST).convert("RGB")


def save(im, path):
    path = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, optimize=True)


def main():
    day = valley()
    save(big(day), "texture/background/homescreen.png")
    save(big(valley(night=True)), "texture/background/functionscreen.png")
    titled = big(title(day.copy()))
    save(titled, "sce_sys/pic1.png")
    save(titled.resize((740, 416), Image.LANCZOS), "texture/preview.png")
    save(Image.open(os.path.join(ART, "logo.png")).convert("RGB").resize((512, 512), Image.LANCZOS), "sce_sys/icon0.png")


if __name__ == "__main__":
    main()
