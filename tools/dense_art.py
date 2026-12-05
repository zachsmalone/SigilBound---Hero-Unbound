"""Denser prologue tiles, maps, sprites, title, and animation frames.

Tile indices are local to the secondary tileset. The game adds 512 and a
palette nibble (6 hall, 7 street, 8 town) when it draws them.
"""

import struct
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine"

# Palette roles shared by the three scene palettes where the drawings use them.
# 0 void, 1 outline, 2 base, 3 base light, 4 shade, 5 accent, 6 accent dark,
# 7 trim, 8 trim dark, 9 detail, 10 detail dark, 11 glow, 12 white, 13 skin,
# 14 extra, 15 highlight.

HALL = [
    (16, 14, 28), (20, 16, 24), (228, 224, 212), (244, 240, 228),
    (156, 148, 136), (168, 32, 40), (112, 20, 28), (220, 176, 64),
    (152, 104, 32), (96, 80, 88), (64, 48, 72), (255, 220, 96),
    (248, 244, 232), (255, 214, 176), (48, 32, 40), (255, 248, 220),
]
STREET = [
    (12, 14, 28), (8, 8, 16), (96, 96, 112), (168, 168, 184),
    (48, 48, 64), (72, 64, 80), (40, 32, 48), (255, 196, 72),
    (120, 72, 40), (160, 48, 56), (88, 40, 32), (255, 232, 144),
    (232, 228, 216), (48, 56, 80), (200, 160, 64), (248, 248, 240),
]
TOWN = [
    (24, 48, 24), (16, 24, 16), (56, 144, 48), (104, 184, 64),
    (32, 96, 32), (152, 104, 56), (96, 64, 32), (176, 48, 40),
    (112, 24, 32), (232, 216, 176), (120, 88, 48), (255, 232, 96),
    (248, 248, 240), (72, 160, 216), (216, 112, 160), (255, 255, 255),
]


def blank():
    return [[0] * 16 for _ in range(16)]


def rect(g, x, y, w, h, c):
    for yy in range(y, min(16, y + h)):
        for xx in range(x, min(16, x + w)):
            if xx >= 0 and yy >= 0:
                g[yy][xx] = c


def pix(g, x, y, c):
    if 0 <= x < 16 and 0 <= y < 16:
        g[y][x] = c


def outline_blob(g, color, shade, hi):
    """Give a flat fill a left highlight and a right/bottom shade."""
    for y in range(16):
        for x in range(16):
            if g[y][x] == color and x >= 12:
                g[y][x] = shade
            elif g[y][x] == color and x <= 2:
                g[y][x] = hi


def grass():
    g = blank()
    rect(g, 0, 0, 16, 16, 2)
    for x, y in ((1, 2), (4, 1), (7, 4), (11, 2), (14, 5), (2, 8), (6, 7), (9, 10), (13, 9), (3, 13), (8, 14), (12, 12)):
        pix(g, x, y, 4)
        pix(g, x, y - 1, 3)
    pix(g, 5, 5, 11)
    pix(g, 10, 11, 14)
    return g


def grass2():
    g = grass()
    pix(g, 8, 3, 14)
    pix(g, 2, 11, 11)
    pix(g, 14, 13, 3)
    return g


def flower():
    g = grass()
    for cx, cy, col in ((4, 5, 14), (11, 10, 11)):
        pix(g, cx, cy, 12)
        pix(g, cx - 1, cy, col)
        pix(g, cx + 1, cy, col)
        pix(g, cx, cy - 1, col)
        pix(g, cx, cy + 1, 4)
    return g


def flower_frame(n):
    g = flower()
    # Nudge the petals so the tileset callback has something to cycle.
    shift = (0, 1, 0, -1)[n % 4]
    out = grass()
    for y in range(16):
        for x in range(16):
            if g[y][x] in (14, 11, 12):
                pix(out, x + shift, y, g[y][x])
    return out


def tall():
    g = grass()
    for x in range(1, 16, 3):
        rect(g, x, 2, 1, 6, 3)
        pix(g, x, 1, 4)
        rect(g, x + 1, 8, 1, 5, 3)
        pix(g, x + 1, 7, 4)
    return g


def path():
    g = blank()
    rect(g, 0, 0, 16, 16, 5)
    for x, y, w, h in ((1, 1, 6, 4), (8, 2, 6, 3), (2, 7, 5, 4), (9, 8, 6, 4), (1, 12, 7, 3)):
        rect(g, x, y, w, h, 9)
        pix(g, x + 1, y, 12)
    rect(g, 0, 6, 16, 1, 6)
    rect(g, 0, 12, 16, 1, 6)
    return g


def fence_h():
    g = grass()
    rect(g, 0, 5, 16, 2, 10)
    rect(g, 0, 10, 16, 2, 10)
    rect(g, 0, 5, 16, 1, 12)
    rect(g, 0, 10, 16, 1, 12)
    rect(g, 2, 3, 2, 11, 6)
    rect(g, 12, 3, 2, 11, 6)
    return g


def fence_v():
    g = grass()
    rect(g, 6, 0, 2, 16, 10)
    rect(g, 11, 0, 2, 16, 10)
    rect(g, 6, 0, 1, 16, 12)
    rect(g, 4, 2, 10, 2, 6)
    rect(g, 4, 10, 10, 2, 6)
    return g


def roof(side):
    g = blank()
    rect(g, 0, 0, 16, 16, 7)
    for y in range(1, 16, 3):
        rect(g, 0, y, 16, 1, 8)
        for x in range(0, 16, 4):
            pix(g, x + (y % 6), y, 12)
    if side == "l":
        rect(g, 0, 0, 3, 16, 2)
        rect(g, 3, 0, 1, 16, 1)
    elif side == "r":
        rect(g, 13, 0, 3, 16, 2)
        rect(g, 12, 0, 1, 16, 1)
    rect(g, 0, 14, 16, 2, 8)
    return g


def wall():
    g = blank()
    rect(g, 0, 0, 16, 16, 9)
    for y in (0, 8):
        rect(g, 0, y, 16, 1, 6)
    rect(g, 0, 0, 1, 16, 10)
    rect(g, 15, 0, 1, 16, 6)
    rect(g, 1, 1, 6, 1, 12)
    rect(g, 8, 9, 6, 1, 12)
    return g


def window():
    g = wall()
    rect(g, 3, 3, 10, 8, 1)
    rect(g, 4, 4, 8, 6, 11)
    rect(g, 7, 4, 1, 6, 1)
    rect(g, 4, 7, 8, 1, 1)
    pix(g, 5, 5, 12)
    rect(g, 3, 11, 10, 2, 10)
    return g


def door():
    g = wall()
    rect(g, 4, 2, 8, 14, 10)
    rect(g, 5, 3, 6, 12, 6)
    rect(g, 5, 3, 6, 1, 12)
    rect(g, 5, 8, 6, 1, 10)
    pix(g, 9, 9, 7)
    rect(g, 3, 1, 10, 2, 8)
    return g


def shadow():
    g = grass()
    rect(g, 0, 0, 16, 4, 4)
    rect(g, 0, 0, 16, 1, 1)
    return g


def canopy():
    g = blank()
    rect(g, 0, 0, 16, 16, 2)
    rect(g, 1, 2, 14, 10, 3)
    rect(g, 3, 1, 10, 4, 3)
    for x, y in ((3, 4), (8, 3), (12, 6), (5, 9), (11, 10)):
        pix(g, x, y, 12)
    rect(g, 0, 13, 16, 3, 4)
    pix(g, 4, 5, 11)
    return g


def trunk():
    g = grass()
    rect(g, 6, 0, 4, 12, 10)
    rect(g, 7, 0, 1, 12, 6)
    rect(g, 2, 0, 12, 5, 3)
    rect(g, 3, 1, 6, 3, 2)
    return g


def water():
    g = blank()
    rect(g, 0, 0, 16, 16, 13)
    for y in (2, 7, 12):
        rect(g, 0, y, 16, 1, 12)
        pix(g, 3, y, 11)
        pix(g, 10, y, 11)
    return g


def water_frame(n):
    g = water()
    shift = n % 4
    out = blank()
    rect(out, 0, 0, 16, 16, 13)
    for y in range(16):
        for x in range(16):
            if g[y][x] != 13:
                pix(out, (x + shift) % 16, y, g[y][x])
    return out


def water_edge():
    g = grass()
    rect(g, 0, 8, 16, 8, 13)
    rect(g, 0, 8, 16, 1, 12)
    for x in range(0, 16, 3):
        pix(g, x, 7, 13)
    return g


def ledge():
    g = grass()
    rect(g, 0, 10, 16, 6, 5)
    rect(g, 0, 10, 16, 2, 9)
    rect(g, 0, 10, 16, 1, 12)
    return g


def sign():
    g = grass()
    rect(g, 7, 8, 2, 8, 10)
    rect(g, 3, 2, 10, 7, 9)
    rect(g, 4, 3, 8, 5, 6)
    pix(g, 6, 5, 1)
    pix(g, 8, 5, 1)
    pix(g, 7, 7, 1)
    return g


def well():
    g = grass()
    rect(g, 2, 4, 12, 10, 6)
    rect(g, 4, 6, 8, 6, 13)
    rect(g, 5, 7, 6, 4, 1)
    rect(g, 3, 3, 10, 2, 10)
    rect(g, 2, 13, 12, 2, 10)
    pix(g, 6, 8, 12)
    return g


def cobble():
    g = blank()
    rect(g, 0, 0, 16, 16, 2)
    for x, y, w, h in ((1, 1, 6, 4), (8, 2, 7, 4), (1, 7, 5, 4), (8, 8, 6, 4), (2, 13, 8, 2)):
        rect(g, x, y, w, h, 3)
        pix(g, x, y, 12)
    rect(g, 0, 6, 16, 1, 4)
    rect(g, 0, 12, 16, 1, 4)
    pix(g, 4, 3, 15)
    return g


def shop():
    g = blank()
    rect(g, 0, 0, 16, 16, 5)
    for y in (0, 8, 15):
        rect(g, 0, y, 16, 1, 6)
    rect(g, 0, 0, 1, 16, 1)
    rect(g, 1, 1, 5, 1, 12)
    rect(g, 9, 9, 5, 1, 6)
    return g


def shopwin():
    g = shop()
    rect(g, 3, 3, 10, 7, 1)
    rect(g, 4, 4, 8, 5, 7)
    rect(g, 8, 4, 1, 5, 1)
    pix(g, 5, 5, 11)
    pix(g, 10, 7, 12)
    return g


def shopdoor():
    g = shop()
    rect(g, 4, 2, 8, 14, 8)
    rect(g, 5, 3, 6, 12, 6)
    pix(g, 9, 9, 7)
    rect(g, 3, 1, 10, 2, 9)
    return g


def awning():
    g = shop()
    rect(g, 0, 0, 16, 6, 9)
    for x in range(0, 16, 4):
        rect(g, x, 0, 2, 6, 7)
    rect(g, 0, 6, 16, 2, 6)
    return g


def lamp():
    g = cobble()
    rect(g, 7, 6, 2, 10, 1)
    rect(g, 5, 2, 6, 5, 1)
    rect(g, 6, 3, 4, 3, 7)
    pix(g, 7, 4, 11)
    pix(g, 8, 4, 12)
    return g


def marble():
    g = blank()
    rect(g, 0, 0, 16, 16, 2)
    for i in (0, 8):
        rect(g, i, 0, 1, 16, 4)
        rect(g, 0, i, 16, 1, 4)
    pix(g, 3, 3, 12)
    pix(g, 12, 11, 12)
    rect(g, 0, 15, 16, 1, 4)
    return g


def marble2():
    g = marble()
    pix(g, 6, 6, 4)
    pix(g, 10, 9, 3)
    return g


def carpet():
    g = blank()
    rect(g, 0, 0, 16, 16, 5)
    rect(g, 0, 0, 2, 16, 6)
    rect(g, 14, 0, 2, 16, 6)
    rect(g, 6, 0, 4, 16, 7)
    for y in range(2, 16, 4):
        pix(g, 4, y, 7)
        pix(g, 11, y + 1, 7)
    return g


def pillar():
    g = marble()
    rect(g, 3, 0, 10, 16, 9)
    rect(g, 4, 0, 3, 16, 2)
    rect(g, 11, 0, 2, 16, 1)
    rect(g, 2, 0, 12, 3, 7)
    rect(g, 2, 13, 12, 3, 8)
    rect(g, 3, 1, 10, 1, 12)
    return g


def banner():
    g = blank()
    rect(g, 0, 0, 16, 16, 9)
    rect(g, 4, 0, 8, 2, 7)
    rect(g, 5, 2, 6, 12, 5)
    rect(g, 7, 4, 2, 6, 7)
    pix(g, 7, 6, 12)
    rect(g, 6, 14, 2, 2, 6)
    rect(g, 9, 14, 2, 2, 6)
    return g


def brazier():
    g = marble()
    rect(g, 6, 9, 4, 5, 8)
    rect(g, 4, 8, 8, 2, 7)
    rect(g, 6, 3, 4, 5, 11)
    pix(g, 7, 2, 12)
    pix(g, 8, 4, 12)
    pix(g, 6, 5, 5)
    return g


def flame_frame(n):
    g = brazier()
    # Flicker the flame pixels.
    for y in range(2, 8):
        for x in range(5, 11):
            if g[y][x] in (11, 12, 5):
                g[y][x] = 2
    dy = (0, -1, 0, 1)[n % 4]
    rect(g, 6, 3 + dy, 4, 4, 11)
    pix(g, 7, 2 + dy, 12)
    pix(g, 8, 4 + dy, 5)
    return g


def throne():
    g = blank()
    rect(g, 0, 0, 16, 16, 9)
    rect(g, 2, 2, 12, 11, 5)
    rect(g, 4, 3, 8, 7, 7)
    rect(g, 6, 5, 4, 4, 12)
    rect(g, 1, 0, 3, 5, 8)
    rect(g, 12, 0, 3, 5, 8)
    rect(g, 3, 13, 10, 3, 8)
    return g


def dais():
    g = marble()
    rect(g, 0, 9, 16, 7, 7)
    rect(g, 0, 9, 16, 1, 12)
    rect(g, 0, 15, 16, 1, 8)
    return g


def step():
    g = carpet()
    rect(g, 0, 8, 16, 8, 2)
    rect(g, 0, 8, 16, 2, 7)
    rect(g, 0, 14, 16, 2, 4)
    return g


def mwall():
    g = blank()
    rect(g, 0, 0, 16, 16, 9)
    for y in (0, 5, 10, 15):
        rect(g, 0, y, 16, 1, 1)
    for x in (0, 8):
        rect(g, x, 0, 1, 16, 1)
    rect(g, 1, 1, 6, 1, 2)
    rect(g, 9, 6, 6, 1, 2)
    rect(g, 1, 13, 14, 2, 7)
    return g


def bench():
    g = marble()
    rect(g, 1, 6, 14, 4, 10)
    rect(g, 1, 6, 14, 1, 12)
    rect(g, 2, 10, 2, 4, 8)
    rect(g, 12, 10, 2, 4, 8)
    return g


def statue():
    g = marble()
    rect(g, 6, 2, 4, 6, 2)
    rect(g, 5, 8, 6, 4, 9)
    rect(g, 4, 12, 8, 3, 4)
    pix(g, 7, 4, 1)
    pix(g, 9, 4, 1)
    return g


def circle():
    g = cobble()
    for y in range(16):
        for x in range(16):
            r2 = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if 18 <= r2 <= 36:
                g[y][x] = 14
            elif r2 < 12:
                g[y][x] = 11
    pix(g, 7, 7, 12)
    return g


def sconce():
    g = mwall()
    rect(g, 6, 6, 4, 3, 8)
    rect(g, 7, 3, 2, 3, 11)
    pix(g, 7, 2, 12)
    return g


DRAW = {
    "void": blank,
    "grass": grass,
    "grass2": grass2,
    "flower": flower,
    "tall": tall,
    "path": path,
    "fence_h": fence_h,
    "fence_v": fence_v,
    "roof_l": lambda: roof("l"),
    "roof_m": lambda: roof("m"),
    "roof_r": lambda: roof("r"),
    "wall": wall,
    "window": window,
    "door": door,
    "shadow": shadow,
    "canopy": canopy,
    "trunk": trunk,
    "water": water,
    "water_edge": water_edge,
    "ledge": ledge,
    "sign": sign,
    "well": well,
    "cobble": cobble,
    "cobble2": cobble,
    "shop": shop,
    "shopwin": shopwin,
    "shopdoor": shopdoor,
    "awning": awning,
    "lamp": lamp,
    "marble": marble,
    "marble2": marble2,
    "carpet": carpet,
    "pillar": pillar,
    "banner": banner,
    "brazier": brazier,
    "throne": throne,
    "dais": dais,
    "step": step,
    "mwall": mwall,
    "bench": bench,
    "statue": statue,
    "sconce": sconce,
    "circle": circle,
}

ORDER = list(DRAW)
INDEX = {name: i for i, name in enumerate(ORDER)}

PAL_OF = {}
for name in ORDER:
    if name in ("cobble", "cobble2", "shop", "shopwin", "shopdoor", "awning", "lamp", "circle"):
        PAL_OF[name] = 7
    elif name in ("marble", "marble2", "carpet", "pillar", "banner", "brazier", "throne", "dais", "step", "mwall", "bench", "statue", "sconce"):
        PAL_OF[name] = 6
    else:
        PAL_OF[name] = 8

SOLID = {
    "void", "roof_l", "roof_m", "roof_r", "wall", "window", "door", "canopy", "trunk",
    "fence_h", "fence_v", "sign", "well", "shop", "shopwin", "shopdoor", "awning",
    "pillar", "banner", "brazier", "throne", "mwall", "statue", "sconce", "water", "water_edge",
}

BEHAVIOR = {
    "cobble": 27,
    "cobble2": 27,
    "ledge": 64,  # MB_JUMP_SOUTH
    "grass": 0,
    "tall": 0,
}


def save_pal(path, pal):
    lines = ["JASC-PAL", "0100", "16"]
    for r, g, b in pal:
        lines.append(f"{r} {g} {b}")
    path.write_text("\n".join(lines) + "\n")


def grid_to_img(grid, pal):
    im = Image.new("P", (16, 16))
    pal_bytes = []
    for r, g, b in pal:
        pal_bytes.extend((r, g, b))
    pal_bytes.extend([0, 0, 0] * (256 - 16))
    im.putpalette(pal_bytes)
    px = im.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = grid[y][x]
    return im


def build_tiles(engine: Path):
    folder = engine / "data/tilesets/secondary/unused_1"
    sheet = Image.new("P", (128, 128))
    dummy = []
    for r, g, b in TOWN:
        dummy.extend((r, g, b))
    dummy.extend([0, 0, 0] * (256 - 16))
    sheet.putpalette(dummy)
    sp = sheet.load()
    for i, name in enumerate(ORDER):
        tile = DRAW[name]()
        for sub in range(4):
            sx, sy = (sub % 2) * 8, (sub // 2) * 8
            tid = i * 4 + sub
            dx, dy = (tid % 16) * 8, (tid // 16) * 8
            for y in range(8):
                for x in range(8):
                    sp[dx + x, dy + y] = tile[sy + y][sx + x]
    sheet.save(folder / "tiles.png")
    # Secondary palettes are loaded starting at array index NUM_PALS_IN_PRIMARY (6),
    # and that entry is what the hardware calls BG palette 6.
    for n in range(16):
        save_pal(folder / f"palettes/{n:02d}.pal", TOWN)
    save_pal(folder / "palettes/06.pal", HALL)
    save_pal(folder / "palettes/07.pal", STREET)
    save_pal(folder / "palettes/08.pal", TOWN)

    meta = bytearray(512 * 16)
    attr = bytearray(512 * 2)
    for i, name in enumerate(ORDER):
        words = []
        for sub in range(4):
            tid = i * 4 + sub
            words.append((tid + 512) | (PAL_OF[name] << 12))
        words += [0, 0, 0, 0]
        struct.pack_into("<8H", meta, i * 16, *words)
        struct.pack_into("<H", attr, i * 2, BEHAVIOR.get(name, 0))
    (folder / "metatiles.bin").write_bytes(meta)
    (folder / "metatile_attributes.bin").write_bytes(attr)

    anim = folder / "anim"
    for n in range(4):
        grid_to_img(flower_frame(n), TOWN).save(anim / "flower" / f"{n}.png")
        grid_to_img(water_frame(n), TOWN).save(anim / "water" / f"{n}.png")
        grid_to_img(flame_frame(n), HALL).save(anim / "flame" / f"{n}.png")
    header = engine / "include/sigil_tiles.h"
    header.write_text(
        "\n".join([
            "#ifndef GUARD_SIGIL_TILES_H",
            "#define GUARD_SIGIL_TILES_H",
            f"#define SIGIL_FLOWER_TILE (512 + {INDEX['flower'] * 4})",
            f"#define SIGIL_WATER_TILE (512 + {INDEX['water'] * 4})",
            f"#define SIGIL_FLAME_TILE (512 + {INDEX['brazier'] * 4})",
            "#endif",
            "",
        ])
    )


def pack(name, solid=None):
    if solid is None:
        solid = name in SOLID
    meta = 0x200 + INDEX[name]
    coll = 3 if solid else 0
    return meta | (coll << 10) | (3 << 12)


def write_map(path, rows, border_name="grass"):
    h, w = len(rows), len(rows[0])
    data = bytearray()
    for row in rows:
        if len(row) != w:
            raise SystemExit(f"ragged {path}")
        for name in row:
            data += struct.pack("<H", pack(name))
    path.write_bytes(data)
    border = struct.pack("<4H", *([pack(border_name)] * 4))
    path.with_name("border.bin").write_bytes(border)
    return w, h


def stamp_house(rows, x, y, w, door_at):
    for i in range(w):
        kind = "roof_l" if i == 0 else "roof_r" if i == w - 1 else "roof_m"
        rows[y][x + i] = kind
        rows[y + 1][x + i] = "window" if i in (1, w - 2) else "wall"
        if i == door_at:
            rows[y + 2][x + i] = "door"
        elif i in (1, w - 2):
            rows[y + 2][x + i] = "window"
        else:
            rows[y + 2][x + i] = "wall"
        if y + 3 < len(rows):
            rows[y + 3][x + i] = "shadow"


def stamp_tree(rows, x, y):
    if y + 1 < len(rows) and x + 1 < len(rows[0]):
        rows[y][x] = "canopy"
        rows[y][x + 1] = "canopy"
        rows[y + 1][x] = "trunk"
        rows[y + 1][x + 1] = "grass"


def town_rows():
    w, h = 28, 20
    rows = [["grass2" if (x + y) % 5 == 0 else "grass" for x in range(w)] for y in range(h)]
    for x in range(0, w, 3):
        stamp_tree(rows, x, 0)
        stamp_tree(rows, x, h - 2)
    for y in range(2, h - 2, 3):
        stamp_tree(rows, 0, y)
        stamp_tree(rows, w - 2, y)
    stamp_house(rows, 3, 8, 5, 2)
    stamp_house(rows, 16, 8, 6, 2)
    stamp_house(rows, 18, 15, 5, 2)
    # Plaza paths. Player arrives at 12,13. Hollis stands at 8,11.
    for y in range(8, 17):
        if rows[y][12] not in ("door", "wall", "window", "roof_l", "roof_m", "roof_r"):
            rows[y][12] = "path"
    for x in range(4, 24):
        rows[13][x] = "path"
    for x in range(8, 13):
        rows[11][x] = "path"
    rows[11][8] = "path"
    rows[12][8] = "path"
    rows[10][8] = "path"
    # Flowers and tall grass beside the path.
    for x, y in ((11, 12), (13, 12), (11, 14), (13, 14), (7, 13), (15, 11), (9, 10)):
        rows[y][x] = "flower"
    for y in range(15, 17):
        for x in range(14, 17):
            rows[y][x] = "tall"
    # Pond
    for y in range(14, 17):
        for x in range(21, 25):
            rows[y][x] = "water"
    for x in range(21, 25):
        rows[13][x] = "water_edge"
    rows[14][20] = "fence_v"
    rows[15][20] = "fence_v"
    rows[16][6] = "well"
    rows[15][6] = "sign"
    for x in range(1, 7):
        rows[7][x] = "ledge"
    rows[9][14] = "fence_h"
    rows[9][15] = "fence_h"
    # Keep the arrival tiles walkable even if a stamp overlapped them.
    for x, y in ((12, 13), (8, 11), (8, 12), (12, 12), (12, 11)):
        rows[y][x] = "path"
    return rows


def street_rows():
    w, h = 20, 12
    rows = [["cobble" if (x + y) % 2 == 0 else "cobble2" for x in range(w)] for y in range(h)]
    for x in range(w):
        rows[0][x] = "awning"
        rows[1][x] = "shopwin" if x % 4 != 3 else "shop"
        rows[2][x] = "shopdoor" if x % 5 == 2 else "shop"
        rows[3][x] = "shop"
        rows[8][x] = "awning"
        rows[9][x] = "shopwin" if x % 3 == 0 else "shop"
        rows[10][x] = "shopdoor" if x % 5 == 1 else "shop"
        rows[11][x] = "shop"
    for x in (2, 9, 16):
        rows[4][x] = "lamp"
    # The walk from (0,5) eight steps right and one down must stay open.
    for x in range(0, 9):
        rows[5][x] = "cobble"
    rows[6][8] = "cobble"
    rows[4][2] = "cobble"
    return rows


def hall_rows():
    w, h = 22, 14
    rows = [["marble" if (x + y) % 2 == 0 else "marble2" for x in range(w)] for y in range(h)]
    for y in range(h):
        rows[y][0] = "mwall"
        rows[y][w - 1] = "mwall"
    for x in range(w):
        rows[0][x] = "mwall"
        rows[h - 1][x] = "mwall"
    for x in range(8, 14):
        rows[0][x] = "throne"
        rows[1][x] = "dais"
        rows[2][x] = "dais"
    rows[0][4] = "banner"
    rows[0][17] = "banner"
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
    rows[6][1] = "sconce"
    rows[6][20] = "sconce"
    rows[7][2] = "statue"
    rows[7][19] = "statue"
    rows[8][7] = "bench"
    rows[8][14] = "bench"
    # Walk from (18,6) up, left along y=5 to x=10, up to (10,3).
    for x, y in [(18, 6), (18, 5)] + [(x, 5) for x in range(10, 19)] + [(10, 4), (10, 3)]:
        if rows[y][x] in SOLID:
            rows[y][x] = "carpet" if x in (10, 11) else "marble"
    return rows


def exile_rows():
    w, h = 16, 8
    rows = [["grass" if (x + y) % 2 == 0 else "grass2" for x in range(w)] for y in range(h)]
    for x in range(w):
        rows[0][x] = "canopy"
        rows[1][x] = "trunk" if x % 2 == 0 else "canopy"
        rows[h - 1][x] = "canopy"
        rows[3][x] = "path"
        rows[4][x] = "path"
    for x in (1, 6, 12):
        rows[2][x] = "flower"
        rows[5][x] = "flower"
    rows[2][14] = "sign"
    return rows


def patch_layout(layouts, name, w, h):
    text = layouts.read_text()
    key = f'"id": "{name}"'
    i = text.find(key)
    if i < 0:
        raise SystemExit(name)
    # width/height follow within the next few lines
    chunk = text[i:i + 400]
    import re
    chunk2 = re.sub(r'"width": \d+', f'"width": {w}', chunk, count=1)
    chunk2 = re.sub(r'"height": \d+', f'"height": {h}', chunk2, count=1)
    layouts.write_text(text[:i] + chunk2 + text[i + len(chunk):])


def build_maps(engine: Path):
    specs = {
        "EarthStreet": ("LAYOUT_EARTH_STREET", street_rows()),
        "SummoningHall": ("LAYOUT_SUMMONING_HALL", hall_rows()),
        "ExileRoad": ("LAYOUT_EXILE_ROAD", exile_rows()),
        "Thistlebrook": ("LAYOUT_THISTLEBROOK", town_rows()),
    }
    layouts = engine / "data/layouts/layouts.json"
    borders = {
        "EarthStreet": "cobble",
        "SummoningHall": "mwall",
        "ExileRoad": "grass",
        "Thistlebrook": "grass",
    }
    for name, (layout_id, rows) in specs.items():
        w, h = write_map(engine / f"data/layouts/{name}/map.bin", rows, borders[name])
        patch_layout(layouts, layout_id, w, h)


def composite(rows, out, pal_for):
    h, w = len(rows), len(rows[0])
    im = Image.new("RGB", (w * 16, h * 16))
    cache = {}
    for y, row in enumerate(rows):
        for x, name in enumerate(row):
            if name not in cache:
                pal = {6: HALL, 7: STREET, 8: TOWN}[PAL_OF[name]]
                cache[name] = grid_to_img(DRAW[name](), pal).convert("RGB")
            im.paste(cache[name], (x * 16, y * 16))
    im.save(out)


# --- sprites ---------------------------------------------------------------

SOUTH = [
    "................",
    "................",
    "......hhhh......",
    ".....hhhhhh.....",
    "....hhhhhhhh....",
    "....hhsssshh....",
    "....hsssssssh...",
    "....hs..ss..sh..",
    "....hsssssssh...",
    ".....ss..ss.....",
    ".....CCCCCC.....",
    "....CCCCCCCC....",
    "...CCCCCCCCCC...",
    "...CCCCCCCCCC...",
    "...CCwwwwwwCC...",
    "...CCwwwwwwCC...",
    "....CCCCCCCC....",
    "....CCCCCCCC....",
    "....CC....CC....",
    "....CC....CC....",
    "....bb....bb....",
    "....bb....bb....",
    "....bb....bb....",
    ".....b....b.....",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]


def paint_sprite(rows, remap):
    pix = {}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            pix[(x, y)] = remap.get(ch, 1)
    # 1px outline
    add = {}
    for (x, y), c in pix.items():
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            p = (x + dx, y + dy)
            if p not in pix and 0 <= p[0] < 16 and 0 <= p[1] < 32:
                add[p] = remap.get("o", 1)
    pix.update(add)
    return pix


def shift_legs(pix, dx):
    out = {}
    for (x, y), c in pix.items():
        if y >= 18:
            nx = x + dx
            if 0 <= nx < 16:
                out[(nx, y)] = c
        else:
            out[(x, y)] = c
    return out


def to_back(pix, hair):
    out = dict(pix)
    for y in range(4, 12):
        for x in range(4, 12):
            if out.get((x, y)) in (2, 3, 13):
                out[(x, y)] = hair
    return out


def to_side(pix):
    out = {}
    for (x, y), c in pix.items():
        if x >= 5:
            out[(x - 3, y)] = c
    return out


REMAPS = {
    "haru": dict(o=1, h=4, H=5, s=2, S=3, C=6, c=7, w=8, b=9, g=11),
    "mina": dict(o=1, h=4, H=5, s=2, S=3, C=6, c=7, w=8, b=9, g=11),
    "king": dict(o=1, h=4, H=15, s=2, S=3, C=4, c=15, w=5, b=6, g=5),
    "aurine": dict(o=1, h=9, H=4, s=2, S=3, C=4, c=15, w=5, b=8, g=5),
    "morvane": dict(o=1, h=4, H=5, s=2, S=3, C=13, c=4, w=12, b=4, g=10),
    "kaito": dict(o=1, h=4, H=5, s=2, S=3, C=7, c=15, w=6, b=5, g=10),
    "darius": dict(o=1, h=4, H=6, s=2, S=3, C=5, c=6, w=11, b=8, g=11),
    "yuna": dict(o=1, h=4, H=5, s=2, S=3, C=9, c=15, w=8, b=5, g=10),
    "mira": dict(o=1, h=5, H=14, s=2, S=3, C=6, c=15, w=10, b=5, g=10),
    "hask": dict(o=1, h=9, H=4, s=2, S=3, C=7, c=14, w=5, b=8, g=5),
    "guard": dict(o=1, h=9, H=4, s=2, S=3, C=7, c=14, w=5, b=8, g=5),
    "hollis": dict(o=1, h=12, H=14, s=2, S=3, C=5, c=14, w=10, b=4, g=10),
    "court": dict(o=1, h=4, H=5, s=2, S=3, C=6, c=15, w=10, b=5, g=10),
}


def vary(rows, kind):
    out = [list(r) for r in rows]
    if kind == "mina":
        out[3][11] = "h"
        out[4][12] = "h"
        out[5][12] = "h"
        out[14][8] = "g"
    elif kind == "king":
        out[2] = list(".....gggggg.....")
        out[3] = list("....gggggggg....")
        out[14][7] = "w"
        out[14][8] = "w"
    elif kind == "aurine":
        out[16] = list("...CCCCCCCCCC...")
        out[17] = list("...CCCCCCCCCC...")
        out[18] = list("...CCCCCCCCCC...")
        out[19] = list("....CCCCCCCC....")
    elif kind == "kaito":
        out[2][4] = "h"
        out[2][11] = "h"
        out[14][7] = "g"
    elif kind == "darius":
        out[11] = list("....cccccccc....")
        out[12] = list("...cccccccccc...")
    elif kind == "yuna":
        out[6][3] = "h"
        out[7][3] = "h"
        out[8][3] = "h"
        out[6][12] = "h"
        out[7][12] = "h"
        out[8][12] = "h"
    elif kind == "mira":
        out[14][6] = "g"
        out[14][9] = "g"
        out[4][3] = "h"
    elif kind in ("hask", "guard"):
        out[2] = list("....gggggggg....")
        out[3] = list("....gggggggg....")
        out[6] = list("....gg..gg..gg..")
    elif kind == "hollis":
        out[10] = list("....gggggggg....")
        out[18] = list("...CC......CC...")
    elif kind == "morvane":
        out[20][12] = "g"
        out[19][12] = "g"
        out[18][12] = "g"
    return ["".join(r) for r in out]


def sprite_frames(kind):
    remap = REMAPS.get(kind, REMAPS["haru"])
    south = paint_sprite(vary(SOUTH, kind), remap)
    north = to_back(south, remap["h"])
    west = to_side(south)
    return [
        south,
        north,
        west,
        shift_legs(south, -1),
        shift_legs(south, 1),
        shift_legs(north, -1),
        shift_legs(north, 1),
        shift_legs(west, -1),
        shift_legs(west, 1),
    ]


SHEETS = {
    "haru": "graphics/object_events/pics/people/brendan/walking.png",
    "mina": "graphics/object_events/pics/people/may/walking.png",
    "king": "graphics/object_events/pics/people/gym_leaders/norman.png",
    "aurine": "graphics/object_events/pics/people/elite_four/sidney.png",
    "morvane": "graphics/object_events/pics/people/scientist.png",
    "kaito": "graphics/object_events/pics/people/psychic.png",
    "darius": "graphics/object_events/pics/people/black_belt.png",
    "yuna": "graphics/object_events/pics/people/hex_maniac.png",
    "mira": "graphics/object_events/pics/people/beauty.png",
    "hask": "graphics/object_events/pics/people/sailor.png",
    "guard": "graphics/object_events/pics/people/expert.png",
    "hollis": "graphics/object_events/pics/people/prof_birch.png",
    "court": "graphics/object_events/pics/people/gentleman.png",
}


def write_sheet(path, kind):
    frames = sprite_frames(kind)
    im = Image.new("P", (144, 32))
    # The indexed colors are already in the sibling .pal; keep index 0 clear.
    pal = []
    for i in range(16):
        pal.extend((i * 16, i * 8, i * 4))
    pal.extend([0, 0, 0] * 240)
    im.putpalette(pal)
    px = im.load()
    for i, frame in enumerate(frames):
        for (x, y), c in frame.items():
            px[i * 16 + x, y] = c
    im.save(path)


def write_sprites(engine: Path):
    for kind, rel in SHEETS.items():
        write_sheet(engine / rel, kind)
    # Orb: a pedestal, a glass ball, and a cracked frame.
    orb = Image.new("P", (48, 32))
    orb.putpalette([0, 0, 0] * 256)
    px = orb.load()
    for frame, cracked in ((0, False), (1, False), (2, True)):
        for y in range(32):
            for x in range(16):
                px[frame * 16 + x, y] = 0
        for y in range(8, 22):
            for x in range(4, 12):
                if (x - 7) ** 2 + (y - 14) ** 2 <= 16:
                    px[frame * 16 + x, y] = 11
                elif (x - 7) ** 2 + (y - 14) ** 2 <= 22:
                    px[frame * 16 + x, y] = 10
        px[frame * 16 + 6, 12] = 15
        for x in range(5, 11):
            px[frame * 16 + x, 22] = 8
            px[frame * 16 + x, 26] = 4
        if cracked:
            for i in range(6):
                px[frame * 16 + 6 + i, 11 + i] = 1
    # Palette comes from npc_3. Indices 10/11/15/8/4/1 are gold, pale, white, blue, dark, outline in HERO_PAL.
    orb.save(engine / "graphics/object_events/pics/misc/ball_poke.png")


def write_title(root: Path):
    w, h = 240, 160
    pal = [(8, 6, 18)] * 256
    pal[0] = (8, 6, 18)
    pal[1] = (232, 196, 96)   # gold logo
    pal[2] = (248, 236, 196)  # highlight
    pal[3] = (120, 72, 32)    # shade
    pal[4] = (96, 176, 232)   # orb ring
    pal[5] = (232, 248, 255)  # orb core
    pal[6] = (20, 28, 64)     # banner
    pal[14] = (232, 196, 96)  # PRESS START, blinked by the title callback
    pal[13] = (96, 176, 232)  # orb pulse
    img = Image.new("P", (w, h))
    raw = []
    for r, g, b in pal:
        raw.extend((r, g, b))
    img.putpalette(raw)
    px = img.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = 0
    draw = ImageDraw.Draw(img)
    # Star field
    for i, (x, y) in enumerate(((12, 18), (40, 30), (200, 16), (220, 48), (18, 70), (230, 90), (30, 120), (210, 130))):
        px[x, y] = 2
    draw.ellipse((88, 48, 152, 112), outline=13, fill=6)
    draw.ellipse((100, 60, 140, 100), outline=4, fill=5)
    draw.ellipse((112, 72, 128, 88), outline=2, fill=2)
    # Wordmark built from block letters so it stays readable at GBA size.
    draw.rectangle((16, 18, 224, 42), fill=6, outline=1)
    draw.text((28, 22), "SIGILBOUND", fill=1)
    draw.text((36, 118), "ISEKAI HERO", fill=2)
    draw.text((72, 140), "PRESS START", fill=14)
    header = root / "engine/src/data/sigilbound_title.h"
    data = img.tobytes()
    pal_bytes = []
    for r, g, b in pal[:256]:
        pal_bytes += [r, g, b]

    def fmt(buf):
        nums = [str(b) for b in buf]
        lines = []
        for i in range(0, len(nums), 24):
            lines.append("    " + ", ".join(nums[i:i + 24]) + ",")
        return "\n".join(lines)

    # Palette is stored as GBA 15-bit in the existing header. Match that.
    words = []
    for i in range(256):
        r, g, b = pal[i]
        words.append((b >> 3) << 10 | (g >> 3) << 5 | (r >> 3))
    header.write_text(
        "\n".join([
            "#ifndef SIGILBOUND_TITLE_H",
            "#define SIGILBOUND_TITLE_H",
            "static const u8 sSigilboundTitleBmp[] __attribute__((aligned(4))) = {",
            fmt(data),
            "};",
            "static const u16 sSigilboundTitlePal[] __attribute__((aligned(4))) = {",
            "    " + ", ".join(f"0x{w:04X}" for w in words) + ",",
            "};",
            "#endif",
            "",
        ])
    )


def write_digits(engine: Path):
    # 16 wide, 160 tall: ten stacked 16x16 frames, so each frame is 4 consecutive tiles.
    im = Image.new("P", (16, 160))
    pal = [(0, 0, 0), (248, 220, 96), (255, 248, 220), (120, 72, 24)] + [(0, 0, 0)] * 12
    raw = []
    for r, g, b in pal:
        raw.extend((r, g, b))
    raw.extend([0, 0, 0] * 240)
    im.putpalette(raw)
    px = im.load()
    glyphs = {
        "0": ("0110", "1001", "1001", "1001", "1001", "0110"),
        "1": ("0010", "0110", "0010", "0010", "0010", "0111"),
        "2": ("0110", "1001", "0001", "0010", "0100", "1111"),
        "3": ("0110", "1001", "0010", "0001", "1001", "0110"),
        "4": ("1001", "1001", "1111", "0001", "0001", "0001"),
        "5": ("1111", "1000", "1110", "0001", "1001", "0110"),
        "6": ("0110", "1000", "1110", "1001", "1001", "0110"),
        "7": ("1111", "0001", "0010", "0100", "0100", "0100"),
        "8": ("0110", "1001", "0110", "1001", "1001", "0110"),
        "9": ("0110", "1001", "1001", "0111", "0001", "0110"),
    }
    for n in range(10):
        glyph = glyphs[str(n)]
        oy = n * 16 + 2
        for gy, row in enumerate(glyph):
            for gx, ch in enumerate(row):
                if ch == "1":
                    for dy in range(2):
                        for dx in range(2):
                            px[2 + gx * 2 + dx, oy + gy * 2 + dy] = 1
                            if dx == 0 or dy == 0:
                                px[2 + gx * 2 + dx, oy + gy * 2 + dy] = 2
    folder = engine / "graphics/sigilbound"
    folder.mkdir(parents=True, exist_ok=True)
    im.save(folder / "digits.png")
    save_pal(folder / "digits.pal", [(0, 0, 0), (248, 220, 96), (255, 248, 220), (120, 72, 24)] + [(0, 0, 0)] * 12)
    mote = Image.new("P", (8, 8))
    mote.putpalette(raw)
    mp = mote.load()
    for y in range(8):
        for x in range(8):
            mp[x, y] = 0
    mp[3, 2] = 2
    mp[4, 2] = 1
    mp[3, 3] = 1
    mp[4, 3] = 2
    mp[2, 3] = 1
    mp[5, 3] = 1
    mote.save(folder / "mote.png")
    save_pal(folder / "mote.pal", [(0, 0, 0), (248, 220, 96), (255, 248, 220)] + [(0, 0, 0)] * 13)


def build(engine: Path, root: Path):
    for sub in ("flower", "water", "flame"):
        (engine / f"data/tilesets/secondary/unused_1/anim/{sub}").mkdir(parents=True, exist_ok=True)
    build_tiles(engine)
    build_maps(engine)
    write_sprites(engine)
    write_title(root)
    write_digits(engine)
    shots = root / "docs/screenshots"
    shots.mkdir(parents=True, exist_ok=True)
    composite(town_rows(), shots / "preview_town.png", TOWN)
    composite(street_rows(), shots / "preview_street.png", STREET)
    composite(hall_rows(), shots / "preview_hall.png", HALL)
    print("dense art", "tiles", len(ORDER), "flower", INDEX["flower"] * 4)
