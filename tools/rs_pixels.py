"""Ruby/Sapphire-density tiles and sprites for the Sigilbound prologue.

Pixel index roles in TILE_PAL:
  0 void, 1 outline, 2 marble, 3 grout, 4 stone,
  5 carpet, 6 carpet shade, 7 gold, 8 gold shade,
  9 cobble, 10 cobble light, 11 grass, 12 grass shade,
  13 wood, 14 wood shade, 15 glow
"""

from pathlib import Path

from PIL import Image

TILE_PAL = [
    (14, 16, 32),
    (20, 16, 24),
    (232, 228, 216),
    (176, 170, 158),
    (92, 84, 96),
    (176, 40, 48),
    (112, 24, 32),
    (236, 188, 72),
    (152, 108, 32),
    (104, 100, 112),
    (176, 172, 184),
    (64, 148, 64),
    (32, 96, 40),
    (136, 88, 48),
    (80, 48, 32),
    (252, 244, 220),
]

EXTRA = ["carpet", "pillar", "banner", "brazier", "throne", "step"]

SOLID_EXTRA = {"pillar", "banner", "brazier", "throne"}


def install(g):
    g["TILE_PAL"] = TILE_PAL
    names = list(g["METATILES"])
    for name in EXTRA:
        if name not in names:
            names.append(name)
    g["METATILES"] = names
    g["META"] = {name: i for i, name in enumerate(names)}
    g["SOLID"] = set(g["SOLID"]) | SOLID_EXTRA
    g["draw_metatile"] = draw_metatile
    g["person_pixels"] = person_pixels
    g["hall_rows"] = hall_rows


def _blank():
    return [[0] * 16 for _ in range(16)]


def _rect(g, x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if 0 <= xx < 16 and 0 <= yy < 16:
                g[yy][xx] = c


def _pix(g, x, y, c):
    if 0 <= x < 16 and 0 <= y < 16:
        g[y][x] = c


def draw_metatile(kind):
    g = _blank()
    if kind == "void":
        _rect(g, 0, 0, 16, 16, 0)
    elif kind == "marble":
        _rect(g, 0, 0, 16, 16, 2)
        for i in range(0, 16, 8):
            _rect(g, i, 0, 1, 16, 3)
            _rect(g, 0, i, 16, 1, 3)
        _pix(g, 3, 3, 15)
        _pix(g, 12, 11, 15)
        _pix(g, 6, 12, 4)
        _rect(g, 0, 15, 16, 1, 4)
    elif kind == "mwall":
        _rect(g, 0, 0, 16, 16, 4)
        for y in (0, 5, 10, 15):
            _rect(g, 0, y, 16, 1, 1)
        for x in (0, 8):
            _rect(g, x, 0, 1, 16, 1)
        _rect(g, 1, 1, 6, 1, 2)
        _rect(g, 9, 6, 6, 1, 2)
        _rect(g, 1, 13, 14, 2, 7)
    elif kind == "dais":
        _rect(g, 0, 0, 16, 16, 2)
        _rect(g, 0, 10, 16, 6, 7)
        _rect(g, 0, 10, 16, 1, 15)
        _rect(g, 0, 15, 16, 1, 8)
        _pix(g, 4, 4, 15)
        _pix(g, 11, 7, 3)
    elif kind == "carpet":
        _rect(g, 0, 0, 16, 16, 5)
        _rect(g, 0, 0, 2, 16, 6)
        _rect(g, 14, 0, 2, 16, 6)
        _rect(g, 7, 0, 2, 16, 7)
        for y in range(1, 16, 4):
            _pix(g, 4, y, 7)
            _pix(g, 11, y + 1, 7)
    elif kind == "pillar":
        _rect(g, 0, 0, 16, 16, 2)
        _rect(g, 3, 0, 10, 16, 4)
        _rect(g, 4, 0, 3, 16, 2)
        _rect(g, 10, 0, 2, 16, 1)
        _rect(g, 2, 0, 12, 3, 7)
        _rect(g, 2, 13, 12, 3, 8)
        _rect(g, 3, 2, 10, 1, 15)
    elif kind == "banner":
        _rect(g, 0, 0, 16, 16, 4)
        _rect(g, 3, 0, 10, 2, 7)
        _rect(g, 4, 2, 8, 12, 5)
        _rect(g, 6, 4, 4, 6, 7)
        _pix(g, 7, 6, 15)
        _pix(g, 8, 7, 15)
        _rect(g, 5, 14, 2, 2, 6)
        _rect(g, 9, 14, 2, 2, 6)
    elif kind == "brazier":
        _rect(g, 0, 0, 16, 16, 2)
        _rect(g, 6, 8, 4, 6, 8)
        _rect(g, 4, 7, 8, 2, 7)
        _rect(g, 5, 3, 6, 4, 5)
        _pix(g, 7, 2, 15)
        _pix(g, 8, 4, 15)
        _pix(g, 6, 5, 7)
        _rect(g, 7, 14, 2, 2, 1)
    elif kind == "throne":
        _rect(g, 0, 0, 16, 16, 4)
        _rect(g, 2, 2, 12, 12, 5)
        _rect(g, 4, 3, 8, 8, 7)
        _rect(g, 6, 5, 4, 4, 15)
        _rect(g, 1, 0, 3, 4, 8)
        _rect(g, 12, 0, 3, 4, 8)
        _rect(g, 3, 13, 10, 3, 8)
    elif kind == "step":
        _rect(g, 0, 0, 16, 16, 5)
        _rect(g, 0, 8, 16, 8, 2)
        _rect(g, 0, 8, 16, 2, 7)
        _rect(g, 0, 14, 16, 2, 3)
    elif kind == "cobble":
        _rect(g, 0, 0, 16, 16, 9)
        for x, y, w, h in ((1, 1, 6, 4), (8, 2, 7, 4), (2, 7, 5, 4), (9, 8, 6, 4), (1, 12, 7, 3)):
            _rect(g, x, y, w, h, 10)
            _rect(g, x, y, w, 1, 15)
        _rect(g, 0, 6, 16, 1, 4)
        _rect(g, 0, 11, 16, 1, 4)
        _pix(g, 4, 3, 15)
        _pix(g, 12, 9, 4)
    elif kind == "wall":
        _rect(g, 0, 0, 16, 16, 4)
        _rect(g, 1, 1, 6, 5, 9)
        _rect(g, 9, 1, 6, 5, 9)
        _rect(g, 1, 8, 6, 5, 9)
        _rect(g, 9, 8, 6, 5, 9)
        _rect(g, 2, 2, 4, 1, 10)
        _rect(g, 10, 9, 4, 1, 10)
        _rect(g, 4, 3, 2, 2, 7)
        _rect(g, 11, 10, 2, 2, 7)
    elif kind == "tree":
        _rect(g, 0, 0, 16, 16, 11)
        _rect(g, 6, 9, 4, 7, 14)
        _rect(g, 2, 1, 12, 9, 12)
        _rect(g, 3, 2, 6, 4, 11)
        _pix(g, 5, 3, 15)
        _pix(g, 11, 4, 12)
        _rect(g, 1, 5, 2, 2, 12)
    elif kind == "grass":
        _rect(g, 0, 0, 16, 16, 11)
        for x, y in ((1, 2), (4, 1), (7, 3), (11, 2), (14, 4), (2, 7), (6, 6), (10, 8), (13, 7), (3, 11), (8, 12), (12, 13)):
            _pix(g, x, y, 12)
            _pix(g, x, y + 1, 15)
        _pix(g, 5, 10, 5)
        _pix(g, 9, 5, 7)
    elif kind == "flower":
        g = draw_metatile("grass")
        for cx, cy, col in ((4, 5, 5), (11, 9, 7)):
            _pix(g, cx, cy, 15)
            _pix(g, cx - 1, cy, col)
            _pix(g, cx + 1, cy, col)
            _pix(g, cx, cy - 1, col)
            _pix(g, cx, cy + 1, 12)
    elif kind == "path":
        _rect(g, 0, 0, 16, 16, 13)
        _rect(g, 0, 0, 16, 2, 14)
        _rect(g, 0, 14, 16, 2, 14)
        _pix(g, 3, 6, 10)
        _pix(g, 8, 8, 4)
        _pix(g, 12, 5, 10)
        _pix(g, 6, 11, 15)
    elif kind == "dirt":
        _rect(g, 0, 0, 16, 16, 13)
        _pix(g, 2, 3, 14)
        _pix(g, 9, 6, 4)
        _pix(g, 5, 11, 14)
        _pix(g, 13, 10, 10)
        _rect(g, 0, 0, 16, 1, 11)
        _rect(g, 0, 15, 16, 1, 11)
    elif kind == "fence":
        g = draw_metatile("grass")
        _rect(g, 0, 3, 16, 2, 13)
        _rect(g, 0, 9, 16, 2, 13)
        _rect(g, 1, 2, 2, 12, 14)
        _rect(g, 13, 2, 2, 12, 14)
        _rect(g, 0, 3, 16, 1, 15)
        _rect(g, 0, 9, 16, 1, 15)
    elif kind == "door":
        _rect(g, 0, 0, 16, 16, 4)
        _rect(g, 3, 1, 10, 14, 14)
        _rect(g, 4, 2, 8, 12, 13)
        _rect(g, 4, 2, 8, 1, 15)
        _pix(g, 10, 8, 7)
        _rect(g, 2, 0, 12, 2, 8)
    elif kind == "window":
        _rect(g, 0, 0, 16, 16, 4)
        _rect(g, 3, 2, 10, 8, 1)
        _rect(g, 4, 3, 8, 6, 7)
        _pix(g, 6, 5, 15)
        _pix(g, 9, 6, 8)
        _rect(g, 3, 10, 10, 2, 13)
        _rect(g, 0, 13, 16, 3, 4)
    elif kind == "roof":
        _rect(g, 0, 0, 16, 16, 5)
        _rect(g, 0, 0, 16, 4, 6)
        for y in range(4, 16, 3):
            _rect(g, 0, y, 16, 1, 8)
        _rect(g, 0, 0, 16, 1, 15)
    elif kind == "well":
        _rect(g, 0, 0, 16, 16, 11)
        _rect(g, 2, 2, 12, 12, 4)
        _rect(g, 4, 4, 8, 8, 0)
        _rect(g, 5, 5, 6, 6, 9)
        _pix(g, 6, 6, 15)
        _rect(g, 3, 2, 10, 2, 10)
        _rect(g, 3, 12, 10, 2, 13)
    elif kind == "circle":
        _rect(g, 0, 0, 16, 16, 9)
        for y in range(16):
            for x in range(16):
                r2 = (x - 7.5) ** 2 + (y - 7.5) ** 2
                if 18 <= r2 <= 36:
                    _pix(g, x, y, 7)
                elif r2 < 12:
                    _pix(g, x, y, 15)
        _pix(g, 7, 7, 8)
    elif kind == "cart":
        _rect(g, 0, 0, 16, 16, 13)
        _rect(g, 1, 7, 14, 5, 14)
        _rect(g, 2, 4, 12, 4, 4)
        _rect(g, 2, 4, 12, 1, 10)
        _pix(g, 3, 13, 1)
        _pix(g, 12, 13, 1)
        _rect(g, 4, 5, 3, 2, 15)
    elif kind == "hedge":
        _rect(g, 0, 0, 16, 16, 12)
        _rect(g, 1, 1, 14, 8, 11)
        _pix(g, 4, 3, 15)
        _pix(g, 10, 5, 5)
        _rect(g, 0, 10, 16, 6, 13)
    else:
        _rect(g, 0, 0, 16, 16, 4)
    return g


def hall_rows():
    w, h = 22, 14
    rows = [["marble"] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if x == 0 or x == w - 1 or y == 0 or y == h - 1:
                rows[y][x] = "mwall"
    rows[0][9] = "throne"
    rows[0][10] = "throne"
    rows[0][11] = "throne"
    rows[0][12] = "throne"
    rows[0][4] = "banner"
    rows[0][17] = "banner"
    for x in range(7, 15):
        rows[1][x] = "dais"
        rows[2][x] = "dais"
    rows[3][10] = "step"
    rows[3][11] = "step"
    for y in range(4, 13):
        rows[y][10] = "carpet"
        if y != 12:
            rows[y][11] = "carpet"
    rows[12][10] = "door"
    rows[12][11] = "door"
    for x, y in ((5, 4), (16, 4), (5, 8), (16, 8)):
        rows[y][x] = "pillar"
    rows[4][1] = "brazier"
    rows[4][20] = "brazier"
    return rows


def _add(mask, x, y, w, h):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            mask.add((xx, yy))


def _ellipse(mask, cx, cy, rx, ry):
    for yy in range(cy - ry, cy + ry + 1):
        for xx in range(cx - rx, cx + rx + 1):
            if ((xx - cx) / max(rx, 1)) ** 2 + ((yy - cy) / max(ry, 1)) ** 2 <= 1:
                mask.add((xx, yy))


def person_pixels(kind, frame):
    facing = "S"
    step = 0
    if frame == 1:
        facing = "N"
    elif frame == 2:
        facing = "W"
    elif frame in (3, 4):
        facing, step = "S", -1 if frame == 3 else 1
    elif frame in (5, 6):
        facing, step = "N", -1 if frame == 5 else 1
    elif frame in (7, 8):
        facing, step = "W", -1 if frame == 7 else 1

    skin, hair, cloth, boot, trim = set(), set(), set(), set(), set()
    extra = {}
    bob = 0
    # Head and torso, RS proportions: head ~10px, body, short legs.
    _ellipse(skin, 8, 8 + bob, 3, 4)
    _add(cloth, 5, 13 + bob, 6, 8)
    _add(cloth, 3, 14 + bob, 2, 5)
    _add(cloth, 11, 14 + bob, 2, 5)
    if facing == "W":
        _add(boot, 6, 21 + bob, 3, 8)
        _add(cloth, 6, 21 + bob, 3, 2)
        if step:
            _add(boot, 7 + step, 24 + bob, 2, 5)
    else:
        lx = 1 if step < 0 else 0
        rx = 1 if step > 0 else 0
        _add(boot, 5 - lx, 21 + bob, 2, 9)
        _add(boot, 9 + rx, 21 + bob, 2, 9)
        _add(cloth, 5 - lx, 21 + bob, 2, 2)
        _add(cloth, 9 + rx, 21 + bob, 2, 2)

    styles = {
        "haru": "short",
        "mina": "tie",
        "king": "crown",
        "aurine": "robe",
        "morvane": "thin",
        "kaito": "spike",
        "darius": "bulk",
        "yuna": "long",
        "mira": "wind",
        "hask": "helm",
        "hollis": "cloak",
        "court": "robe",
        "guard": "helm",
    }
    style = styles.get(kind, "short")
    if style == "short":
        _add(hair, 5, 4 + bob, 6, 3)
        _add(trim, 5, 13 + bob, 6, 2)
    elif style == "tie":
        _add(hair, 5, 4 + bob, 6, 3)
        _add(hair, 10, 7 + bob, 2, 6)
        _add(trim, 5, 13 + bob, 6, 2)
        extra[(11, 12 + bob)] = 7
    elif style == "crown":
        _add(hair, 5, 6 + bob, 6, 2)
        _add(trim, 4, 2 + bob, 8, 3)
        extra[(6, 2 + bob)] = 1
        extra[(7, 2 + bob)] = 1
        extra[(9, 1 + bob)] = 7
        _add(cloth, 4, 13 + bob, 8, 10)
        _add(trim, 7, 15 + bob, 2, 5)
    elif style == "robe":
        _ellipse(hair, 8, 6 + bob, 4, 3)
        _add(cloth, 4, 13 + bob, 8, 12)
        _add(trim, 7, 14 + bob, 2, 4)
        extra[(11, 5 + bob)] = 7
    elif style == "thin":
        _add(hair, 5, 4 + bob, 6, 3)
        _add(cloth, 6, 13 + bob, 4, 9)
        extra[(10, 16 + bob)] = 4
        extra[(11, 17 + bob)] = 4
    elif style == "spike":
        _add(hair, 5, 3 + bob, 6, 4)
        _add(hair, 4, 4 + bob, 1, 2)
        _add(trim, 5, 13 + bob, 6, 6)
        extra[(8, 12 + bob)] = 15
    elif style == "bulk":
        _add(hair, 4, 4 + bob, 8, 4)
        _add(cloth, 4, 12 + bob, 8, 10)
        _add(trim, 6, 14 + bob, 4, 3)
    elif style == "long":
        _add(hair, 4, 4 + bob, 8, 3)
        _add(hair, 4, 7 + bob, 2, 8)
        _add(hair, 10, 7 + bob, 2, 8)
        extra[(8, 8 + bob)] = 15
        extra[(7, 8 + bob)] = 1
        extra[(9, 8 + bob)] = 1
    elif style == "wind":
        _add(hair, 4, 3 + bob, 8, 5)
        _add(hair, 3, 6 + bob, 2, 4)
        _add(trim, 7, 14 + bob, 2, 2)
        extra[(8, 15 + bob)] = 15
    elif style == "helm":
        _add(trim, 4, 3 + bob, 8, 4)
        _add(cloth, 4, 13 + bob, 8, 8)
        _add(trim, 6, 14 + bob, 4, 2)
        extra[(7, 4 + bob)] = 1
    elif style == "cloak":
        _add(hair, 5, 5 + bob, 6, 2)
        _add(trim, 4, 13 + bob, 8, 8)
        extra[(12, 14 + bob)] = 7
        extra[(5, 16 + bob)] = 15

    if facing == "S":
        extra[(6, 8 + bob)] = 1
        extra[(9, 8 + bob)] = 1
        extra[(7, 10 + bob)] = 3 if style != "thin" else 1
    elif facing == "W":
        extra[(5, 8 + bob)] = 1

    # base, highlight, shade. Indices match each character's saved palette.
    look = {
        "haru": dict(cloth=(6, 7, 1), hair=(4, 5, 1), trim=(11, 15, 8), boot=(9, 13, 10)),
        "mina": dict(cloth=(6, 7, 1), hair=(4, 5, 1), trim=(11, 15, 8), boot=(9, 13, 10)),
        "king": dict(cloth=(4, 15, 6), hair=(4, 15, 5), trim=(5, 15, 6), boot=(6, 12, 8)),
        "aurine": dict(cloth=(4, 15, 7), hair=(9, 4, 1), trim=(5, 15, 6), boot=(8, 13, 1)),
        "kaito": dict(cloth=(7, 15, 1), hair=(4, 5, 1), trim=(10, 15, 7), boot=(5, 14, 1)),
        "darius": dict(cloth=(5, 6, 1), hair=(4, 6, 1), trim=(11, 15, 5), boot=(8, 10, 1)),
        "yuna": dict(cloth=(9, 15, 8), hair=(4, 5, 1), trim=(10, 15, 9), boot=(5, 14, 1)),
        "mira": dict(cloth=(6, 15, 10), hair=(5, 14, 4), trim=(10, 15, 7), boot=(5, 14, 1)),
        "morvane": dict(cloth=(13, 4, 1), hair=(4, 5, 1), trim=(12, 15, 13), boot=(4, 12, 1)),
        "hask": dict(cloth=(7, 14, 1), hair=(9, 4, 1), trim=(5, 15, 6), boot=(8, 13, 1)),
        "guard": dict(cloth=(7, 14, 1), hair=(9, 4, 1), trim=(5, 15, 6), boot=(8, 13, 1)),
        "hollis": dict(cloth=(5, 14, 4), hair=(12, 14, 4), trim=(10, 15, 5), boot=(4, 12, 1)),
        "court": dict(cloth=(6, 15, 12), hair=(4, 5, 1), trim=(10, 15, 6), boot=(5, 14, 1)),
    }.get(kind, dict(cloth=(6, 7, 1), hair=(4, 5, 1), trim=(11, 15, 8), boot=(9, 13, 10)))
    pix = {}
    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for mask, key in ((boot, "boot"), (cloth, "cloth"), (trim, "trim"), (skin, "skin"), (hair, "hair")):
        if key == "skin":
            base, hi, lo = 2, 2, 3
        else:
            base, hi, lo = look[key]
        for x, y in mask:
            pix[(x, y)] = hi if x <= 6 else lo if x >= 10 else base
        for x, y in list(mask):
            for dx, dy in neighbors:
                p = (x + dx, y + dy)
                if p not in pix and 0 <= p[0] < 16 and 0 <= p[1] < 32:
                    pix[p] = 1
    pix.update(extra)
    if facing == "N":
        for y in range(5 + bob, 12 + bob):
            for x in range(5, 11):
                if pix.get((x, y)) in (2, 3):
                    pix[(x, y)] = 4
    return {p: c for p, c in pix.items() if 0 <= p[0] < 16 and 0 <= p[1] < 32}


def recolor_ui(engine: Path):
    """Keep the frame geometry. Swap the green window colors for navy and gold."""
    swaps = {
        (112, 200, 160): (18, 22, 48),
        (32, 152, 8): (48, 32, 24),
        (144, 240, 144): (236, 208, 120),
        (0, 248, 152): (72, 48, 28),
        (0, 200, 184): (196, 148, 56),
        (48, 80, 200): (36, 44, 88),
        (160, 192, 240): (232, 214, 160),
    }
    folder = engine / "graphics/text_window"
    for name in ("message_box.png", "name_box.png", "std.png", "1.png", "signpost.png"):
        path = folder / name
        im = Image.open(path).convert("P")
        pal = im.getpalette()
        for i in range(16):
            rgb = (pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2])
            if rgb in swaps:
                pal[i * 3 : i * 3 + 3] = swaps[rgb]
        im.putpalette(pal)
        im.save(path)


def recolor_menu(engine: Path):
    path = engine / "graphics/interface/main_menu_bg.pal"
    text = path.read_text().splitlines()
    # Color 0 is the empty-tile background behind NEW GAME.
    if len(text) >= 4:
        text[3] = "16 18 40"
    path.write_text("\n".join(text) + "\n")
