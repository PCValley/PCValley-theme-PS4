#!/usr/bin/env python3
"""Draws the theme's pictures from PCValley's own sprites (in art/), for one of the two themes:

    python3 make-art.py day OUTDIR      (needs Pillow)
    python3 make-art.py night OUTDIR
    python3 make-art.py apps OUTDIR     icons for apps a theme can't change (the PS Store, GoldHEN)

Backgrounds are drawn on a 480x270 canvas, then made 4 times bigger without smoothing, so one sprite pixel is 4x4
screen pixels: the same size as in the game at 1920x1080. Each theme uses its own picture on both screens.

  texture/background/homescreen.png      1920x1080  the valley, behind the home screen
  texture/background/functionscreen.png  1920x1080  the same, behind the function screen
  sce_sys/pic1.png                       1920x1080  the valley with the title
  texture/preview.png                    740x416    the same, small: shown in Settings > Themes
  sce_sys/icon0.png                      512x512    the logo
  texture/function_icon/<name>.png       128x128    the top row (Settings, Trophies...), and <name>_glow.png,
                                                    152x152, the same with a yellow glow, for when it's selected
  texture/content_icon/<name>.png        512x512    the system's tiles on the home screen (Library, TV & Video...)
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art")
OUT = os.path.join(HERE, "theme")  # main() sets it from the command line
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


# --- Icons ---------------------------------------------------------------------------------------------------------
# Drawn here, in the game's colours, where the game has no sprite that fits. Each letter is a colour; "." is clear.

COLOURS = {
    "k": (26, 28, 38), "w": (240, 244, 250), "g": (150, 156, 170), "y": YELLOW, "o": (230, 150, 60),
    "r": (200, 60, 60), "b": (74, 134, 194), "t": (140, 90, 50), "n": (79, 141, 60), "l": (92, 242, 122),
    "p": (150, 100, 200),
}

GRIDS = {
    "message": """
kkkkkkkkkkkkkkkk
kwwwwwwwwwwwwwwk
kkwwwwwwwwwwwwkk
kwkwwwwwwwwwwkwk
kwwkwwwwwwwwkwwk
kwwwkwwwwwwkwwwk
kwwwwkkwwkkwwwwk
kwwwwwwkkwwwwwwk
kwwwwwwwwwwwwwwk
kwwwwwwwwwwwwwwk
kkkkkkkkkkkkkkkk""",
    "notification": """
.......kk.......
......kyyk......
.....kyyyyk.....
....kyyyyyyk....
....kyyyyyyk....
...kyyyyyyyyk...
...kyyyyyyyyk...
...kyyyyyyyyk...
..kyyyyyyyyyyk..
..kyyyyyyyyyyk..
.kyyyyyyyyyyyyk.
.kkkkkkkkkkkkkk.
......kook......
.......kk.......""",
    "event": """
....k......k....
..kkkkkkkkkkkk..
..krrrrrrrrrrk..
..krrrrrrrrrrk..
..kkkkkkkkkkkk..
..kwwwwwwwwwwk..
..kwgwgwgwgwwk..
..kwwwwwwwwwwk..
..kwgwgwrrwgwk..
..kwwwwwrrwwwk..
..kwgwgwgwgwwk..
..kwwwwwwwwwwk..
..kkkkkkkkkkkk..""",
    "power": """
.......kk.......
......kllk......
...kk.kllk.kk...
..kllkkllkkllk..
.kllk.kllk.kllk.
.klk..kllk..klk.
kllk...kk...kllk
klk..........klk
klk..........klk
kllk........kllk
.klk........klk.
.kllk......kllk.
..kllkk..kkllk..
...kkllllllkk...
.....kkkkkk.....""",
    "folder": """
kkkkkk..........
kyyyyyk.........
kyyyyyykkkkkkkkk
kyyyyyyyyyyyyyyk
kkkkkkkkkkkkkkkk
koooooooooooooook
kooooooooooooooook
kooooooooooooooook
kooooooooooooooook
kooooooooooooooook
kooooooooooooooook
kkkkkkkkkkkkkkkkk""",
    "disc": """
.....kkkkkk.....
...kkggggggkk...
..kggwwggggggk..
.kggwwggggggggk.
.kgwwgggggggggk.
kggggggkkggggggk
kgggggk..kgggggk
kgggggk..kgggggk
kggggggkkggggggk
.kggggggggggbgk.
.kgggggggggbbgk.
..kgggggggbbgk..
...kkggggggkk...
.....kkkkkk.....""",
    "usbmusic": """
.....kkkkkkkkk.
.....kbbbbbbbk.
.....kbkkkkkbk.
.....kbk...kbk.
.....kbk...kbk.
.....kbk...kbk.
.....kbk...kbk.
..kkkkbk.kkkkbk
.kbbbbbkkbbbbbk
.kbbbbbkkbbbbbk
..kbbbk..kbbbk.
...kkk....kkk..""",
    "library": """
kkkkkkkkkkkkkkkk
ktrrbbyykppnnwtk
ktrrbbyykppnnwtk
ktrrbbyykppnnwtk
ktrrbbyykppnnwtk
kttttttttttttttk
ktyybbkrrnnppytk
ktyybbkrrnnppytk
ktyybbkrrnnppytk
ktyybbkrrnnppytk
kttttttttttttttk
kkkkkkkkkkkkkkkk""",
    # Below: the shapes of the PS4's own icons, so they are still easy to tell apart, in the game's style.
    "setting": """
.....kkkkkk.....
....kggggggk....
....kgk..kgk....
kkkkkkkkkkkkkkkk
krrrrrrrrrrrrrrk
krrrrrrrrrrrrrrk
kkkkkkkyykkkkkkk
krrrrrkyykrrrrrk
krrrrrrkkrrrrrrk
krrrrrrrrrrrrrrk
krrrrrrrrrrrrrrk
kkkkkkkkkkkkkkkk""",
    "trophy": """
...kkkkkkkkkk...
.kkkyywyyyyykkk.
kyykyywyyyyykyyk
ky.kyywyyyyyk.yk
.kykyywyyyyykyk.
..kkyyyyyyyykk..
....kyyyyyyk....
.....kyyyyk.....
......kyyk......
......kyyk......
.....kyyyyk.....
....kttttttk....
....kttttttk....
....kkkkkkkk....""",
    "speech": """
.kkkkkkkkkkkkkk.
kwwwwwwwwwwwwwwk
kwwwwwwwwwwwwwwk
kwwkkwwkkwwkkwwk
kwwkkwwkkwwkkwwk
kwwwwwwwwwwwwwwk
kwwwwwwwwwwwwwwk
.kkkwwkkkkkkkkk.
...kwk..........
...kk...........""",
    "headset": """
....kkkkkkkk....
..kkggggggggkk..
.kgkk......kkgk.
kgk..........kgk
kgk..........kgk
kkkk........kkkk
kbbk........kbbk
kbbk........kbbk
kbbk........kbbk
kkkk........kkkk
.kgk............
..kgk...........
...kgkkk........
....kkrk........
.....kk.........""",
    "tiles": """
kkkkkkkkkkkkkkkk
krrrrkbbbbkyyyyk
krrrrkbbbbkyyyyk
krrrrkbbbbkyyyyk
kkkkkkkkkkkkkkkk
knnnnkppppkooook
knnnnkppppkooook
knnnnkppppkooook
kkkkkkkkkkkkkkkk
kbbbbkyyyykrrrrk
kbbbbkyyyykrrrrk
kbbbbkyyyykrrrrk
kkkkkkkkkkkkkkkk""",
    "tv": """
kkkkkkkkkkkkkkkk
kggggggggggggggk
kgkkkkkkkkkkkkgk
kgkbbbbbbbbbbkgk
kgkbbbbwbbbbbkgk
kgkbbbbwwbbbbkgk
kgkbbbbwwwbbbkgk
kgkbbbbwwwwbbkgk
kgkbbbbwwwbbbkgk
kgkbbbbwwbbbbkgk
kgkbbbbwbbbbbkgk
kgkbbbbbbbbbbkgk
kgkkkkkkkkkkkkgk
kggggggggggggggk
kkkkkkkkkkkkkkkk
......kggk......
....kkkkkkkk....""",
    "www": """
w...w.w...w.w...w
w...w.w...w.w...w
w.w.w.w.w.w.w.w.w
wwwww.wwwww.wwwww
.w.w...w.w...w.w.""",
    "live": """
..k..........k..
.kk..........kk.
kk..k......k..kk
k..kk.kkkk.kk..k
k.kk.krrrrk.kk.k
k.k.krrrrrrk.k.k
k.k.krrwwrrk.k.k
k.k.krrwwrrk.k.k
k.k.krrrrrrk.k.k
k.kk.krrrrk.kk.k
k..kk.kkkk.kk..k
kk..k......k..kk
.kk..........kk.
..k..........k..""",
    "store": """
.....kkkkkk.....
....kk....kk....
....k......k....
.kkkkkkkkkkkkkk.
.kbbbbbbbbbbbbk.
.kbbbbbbbbbbbbk.
.kbbbbkkkkbbbbk.
.kbbbkyyyykbbbk.
.kbbbkyokykbbbk.
.kbbbkyokykbbbk.
.kbbbkyyyykbbbk.
.kbbbbkkkkbbbbk.
.kbbbbbbbbbbbbk.
.kkkkkkkkkkkkkk.""",
    "hen": """
......rr........
.....rrrr.......
....kkkkkk......
...kyyyyyyk.....
..kyykyyyyk.....
.okyyyyyyyk.....
oookyyyyyyk.....
.okkyyyyyykkkkk.
...kyyyyyyyyyyyk
...kyyyyyyyyyyyk
...kyyyooyyyyyk.
....kyyoooyyyk..
.....kkkkkkkk...
.......o..o.....
......oo.oo.....""",
}


def grid(name):
    rows = GRIDS[name].strip("\n").split("\n")
    im = Image.new("RGBA", (max(len(r) for r in rows), len(rows)))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                im.putpixel((x, y), COLOURS[c] + (255,))
    return im


def outlined(im):
    """The picture with a dark line around it, one pixel wide."""
    out = Image.new("RGBA", (im.width + 2, im.height + 2))
    edge = Image.new("RGBA", out.size, COLOURS["k"] + (255,))
    mask = Image.new("L", out.size)
    mask.paste(im.getchannel("A"), (1, 1))
    out.paste(edge, mask=mask.filter(ImageFilter.MaxFilter(3)))
    out.alpha_composite(im, (1, 1))
    return out


def people(*names, step=5):
    """Up to three of the game's people: the first in the middle and in front, the others behind it, left and right."""
    im = Image.new("RGBA", (16 + 2 * step, 16))
    for name, offset in reversed(list(zip(names, (0, -step, step)))):
        im.alpha_composite(sprite(name), (step + offset, 0))
    return im


FUNCTION_ICONS = {  # the top row of the home screen, in the shapes of the PS4's own icons
    "community": lambda: people("player", "customer_a", "customer_b"),
    "event": lambda: grid("event"),
    "friend": lambda: people("player", "customer_a", step=6),
    "message": lambda: grid("speech"),
    "notification": lambda: grid("notification"),
    "party": lambda: grid("headset"),
    "power": lambda: grid("power"),
    "setting": lambda: grid("setting"),  # a toolbox
    "trophy": lambda: grid("trophy"),
}

CONTENT_ICONS = {  # the system's own tiles on the home screen
    "browser": lambda: outlined(grid("www")),
    "disc": lambda: grid("disc"),
    "folder": lambda: grid("folder"),
    "library": lambda: grid("tiles"),
    "livefromps": lambda: grid("live"),
    "shareplay": lambda: people("player", "customer_b", step=8),
    "tvvideo": lambda: grid("tv"),
    "usbmusic": lambda: grid("usbmusic"),
}

# Apps a theme can't change: their icons are made separately, for copying onto the console by hand.
APP_ICONS = {
    "ps-store": lambda: grid("store"),  # the shopping bag, with a PCValley coin on it
    "goldhen": lambda: grid("hen"),
}


def fit(im, box):
    """Made as big as fits in a box of that many pixels, in whole steps, so it stays sharp; centred."""
    im = im.crop(im.getbbox())
    k = max(1, box // max(im.size))
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def centred(im, size):
    out = Image.new("RGBA", (size, size))
    out.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return out


def glow(icon):
    """The selected look: the icon on a soft yellow light, 152x152."""
    icon = centred(icon, 152)
    light = icon.getchannel("A").filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7))
    out = Image.new("RGBA", (152, 152), YELLOW + (0,))
    out.putalpha(light.point(lambda a: min(255, a * 2)))
    out.alpha_composite(icon)
    return out


def tile(scene, glyph, picture=None):
    """A 512x512 tile: a piece of the valley with the picture over it. A glyph is made as big as fits; a picture is
    put on as it is."""
    # 128x128 of the 480x270 canvas: the sky, the horizon and a little grass, made 4 times bigger.
    out = scene.crop((176, 90, 304, 218)).resize((512, 512), Image.NEAREST)
    out.paste((0, 0, 0, 255), mask=Image.new("L", (512, 512), 60))  # a little darker, so the picture stands out
    if glyph is not None:
        out.alpha_composite(centred(fit(glyph, 288), 512))
    if picture is not None:
        out.alpha_composite(centred(picture, 512))
    return out.convert("RGB")


def icons(scene):
    for name, make in FUNCTION_ICONS.items():
        icon = fit(make(), 112)
        save(centred(icon, 128), f"texture/function_icon/{name}.png")
        save(glow(icon), f"texture/function_icon/{name}_glow.png")
    for name, make in CONTENT_ICONS.items():
        save(tile(scene, make()), f"texture/content_icon/{name}.png")
    # The Capture Gallery: a photo of the valley. "discoverlay" goes over a disc game's tile, so it is clear around it.
    photo = scene.crop((40, 150, 136, 222)).resize((288, 216), Image.NEAREST)
    frame = Image.new("RGBA", (312, 240), COLOURS["w"] + (255,))
    frame.alpha_composite(photo, (12, 12))
    framed = Image.new("RGBA", (320, 248), COLOURS["k"] + (255,))
    framed.alpha_composite(frame, (4, 4))
    save(tile(scene, None, framed), "texture/content_icon/gallery.png")
    save(centred(fit(grid("disc"), 288), 512), "texture/content_icon/discoverlay.png")


def app_icons(out):
    """512x512 icons for apps a theme can't change, on the day sky."""
    scene = valley()
    for name, make in APP_ICONS.items():
        tile(scene, make()).save(os.path.join(out, f"{name}.png"), optimize=True)


def main():
    global OUT
    variant, OUT = sys.argv[1], sys.argv[2]
    if variant == "apps":
        os.makedirs(OUT, exist_ok=True)
        app_icons(OUT)
        return
    scene = valley(night=variant == "night")
    for screen in ("homescreen", "functionscreen"):
        save(big(scene), f"texture/background/{screen}.png")
    titled = big(title(scene.copy()))
    save(titled, "sce_sys/pic1.png")
    save(titled.resize((740, 416), Image.LANCZOS), "texture/preview.png")
    save(Image.open(os.path.join(ART, "logo.png")).convert("RGB").resize((512, 512), Image.LANCZOS), "sce_sys/icon0.png")
    icons(scene)


if __name__ == "__main__":
    main()
