#!/usr/bin/env python3
"""Generate original placeholder art, tiles, and map data for the Sigilbound prologue."""

import json
import struct
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine"

# Sprite / tile palettes. Index 0 is transparent on sprites and the void color on tiles.
HERO_PAL = [
    (0, 0, 0),
    (16, 16, 24),
    (255, 214, 176),
    (214, 150, 112),
    (40, 32, 48),
    (88, 64, 56),
    (248, 248, 248),
    (196, 48, 56),
    (48, 88, 176),
    (48, 140, 72),
    (232, 184, 64),
    (168, 216, 248),
    (120, 120, 136),
    (120, 72, 160),
    (255, 232, 208),
    (255, 255, 255),
]
AURINE_PAL = [
    (0, 0, 0),
    (24, 20, 28),
    (255, 214, 176),
    (206, 146, 112),
    (248, 244, 236),
    (224, 176, 64),
    (168, 120, 32),
    (96, 104, 120),
    (112, 72, 40),
    (64, 56, 72),
    (176, 48, 56),
    (64, 96, 160),
    (16, 16, 24),
    (255, 228, 200),
    (180, 180, 196),
    (255, 255, 255),
]
DARIUS_PAL = [
    (0, 0, 0),
    (16, 16, 24),
    (232, 184, 144),
    (184, 128, 96),
    (24, 24, 32),
    (32, 48, 112),
    (64, 96, 184),
    (96, 104, 120),
    (96, 64, 40),
    (88, 48, 120),
    (236, 236, 236),
    (200, 160, 64),
    (8, 8, 16),
    (255, 220, 196),
    (160, 48, 48),
    (255, 255, 255),
]
KING_PAL = [
    (0, 0, 0),
    (24, 16, 20),
    (255, 214, 176),
    (214, 154, 112),
    (248, 244, 236),
    (232, 184, 48),
    (168, 120, 24),
    (48, 40, 56),
    (96, 24, 32),
    (200, 200, 208),
    (16, 16, 24),
    (255, 232, 208),
    (255, 220, 120),
    (88, 88, 104),
    (255, 255, 255),
    (255, 248, 220),
]
HARU_PAL = [
    (0, 0, 0),
    (16, 16, 24),
    (255, 214, 176),
    (214, 150, 112),
    (32, 28, 40),
    (72, 64, 80),
    (36, 44, 88),
    (64, 80, 140),
    (236, 236, 240),
    (96, 64, 40),
    (56, 36, 24),
    (212, 168, 64),
    (8, 8, 16),
    (255, 228, 204),
    (120, 128, 148),
    (255, 255, 255),
]
MINA_PAL = [
    (0, 0, 0),
    (16, 16, 24),
    (255, 206, 176),
    (214, 142, 112),
    (48, 32, 40),
    (120, 72, 64),
    (48, 40, 88),
    (88, 64, 140),
    (236, 232, 240),
    (112, 64, 48),
    (64, 36, 28),
    (212, 168, 64),
    (8, 8, 16),
    (255, 220, 200),
    (140, 120, 136),
    (255, 255, 255),
]
TILE_PAL = [
    (12, 16, 32),
    (28, 36, 64),
    (96, 100, 112),
    (168, 172, 184),
    (72, 56, 48),
    (40, 32, 36),
    (48, 96, 56),
    (24, 56, 32),
    (220, 216, 208),
    (168, 164, 160),
    (216, 176, 64),
    (136, 100, 32),
    (128, 96, 64),
    (72, 140, 64),
    (200, 96, 120),
    (64, 112, 168),
]


def save_pal(path: Path, pal):
    lines = ["JASC-PAL", "0100", "16"]
    for r, g, b in pal[:16]:
        lines.append(f"{r} {g} {b}")
    while len(lines) < 19:
        lines.append("0 0 0")
    path.write_text("\n".join(lines) + "\n")


def new_indexed(w, h, pal):
    im = Image.new("P", (w, h))
    flat = []
    for r, g, b in pal:
        flat.extend((r, g, b))
    while len(flat) < 256 * 3:
        flat.extend((0, 0, 0))
    im.putpalette(flat[: 256 * 3])
    return im


def outline_and_fill(mask, color):
    """mask is a set of (x,y). Return dict of pixels with a 1px outline."""
    pix = {}
    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)]
    for x, y in mask:
        pix[(x, y)] = color
    outline = {}
    for x, y in mask:
        for dx, dy in neighbors:
            p = (x + dx, y + dy)
            if p not in mask:
                outline[p] = 1
    pix.update(outline)
    return pix


def add_rect(mask, x, y, w, h):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            mask.add((xx, yy))


def add_ellipse(mask, cx, cy, rx, ry):
    for yy in range(cy - ry, cy + ry + 1):
        for xx in range(cx - rx, cx + rx + 1):
            if rx == 0 or ry == 0:
                continue
            if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                mask.add((xx, yy))


def person_pixels(kind, frame):
    """Return a dict (x,y)->palette index for one 16x32 frame.

    Frame layout matches the engine anim table:
      0 south stand, 1 north stand, 2 west stand,
      3/4 south steps, 5/6 north steps, 7/8 west steps.
    """
    facing = "S"
    step = 0
    if frame == 1:
        facing = "N"
    elif frame == 2:
        facing = "W"
    elif frame in (3, 4):
        facing = "S"
        step = -1 if frame == 3 else 1
    elif frame in (5, 6):
        facing = "N"
        step = -1 if frame == 5 else 1
    elif frame in (7, 8):
        facing = "W"
        step = -1 if frame == 7 else 1

    # Palette roles shared by every character sheet. The actual RGB lives in the .pal.
    # 1 outline, 2 skin, 3 skin shade, 4 hair, 5 hair2/cloth dark, 6 cloth, 7 accent,
    # 8 trim, 9 boots, 10 boot shade, 12 shadow black, 14 gray, 15 highlight
    mask_skin = set()
    mask_hair = set()
    mask_cloth = set()
    mask_trim = set()
    mask_boot = set()
    mask_accent = set()
    extras = {}

    bob = 0 if step == 0 else (0 if facing == "N" else 0)
    # Head
    add_ellipse(mask_skin, 8, 9 + bob, 3, 4)
    # Torso
    add_rect(mask_cloth, 5, 13 + bob, 6, 8)
    # Arms
    add_rect(mask_cloth, 3, 14 + bob, 2, 6)
    add_rect(mask_cloth, 11, 14 + bob, 2, 6)
    # Legs
    lx = 1 if step < 0 else 0
    rx = 1 if step > 0 else 0
    if facing == "W":
        add_rect(mask_boot, 6, 21 + bob, 3, 7)
        add_rect(mask_cloth, 6, 21 + bob, 3, 3)
        if step:
            add_rect(mask_boot, 6 + step, 24 + bob, 3, 4)
    else:
        add_rect(mask_boot, 5 - lx, 21 + bob, 2, 8)
        add_rect(mask_boot, 9 + rx, 21 + bob, 2, 8)
        add_rect(mask_cloth, 5 - lx, 21 + bob, 2, 3)
        add_rect(mask_cloth, 9 + rx, 21 + bob, 2, 3)

    if kind == "haru":
        add_rect(mask_hair, 5, 5 + bob, 6, 3)
        add_rect(mask_hair, 5, 7 + bob, 1, 2)
        add_rect(mask_hair, 10, 7 + bob, 1, 2)
        add_rect(mask_trim, 4, 13 + bob, 8, 2)  # cloak collar
    elif kind == "mina":
        add_rect(mask_hair, 5, 4 + bob, 6, 4)
        add_rect(mask_hair, 10, 8 + bob, 2, 5)  # short tie
        add_rect(mask_accent, 11, 12 + bob, 1, 2)
        add_rect(mask_trim, 4, 13 + bob, 8, 2)
    elif kind == "king":
        add_rect(mask_hair, 5, 6 + bob, 6, 2)
        add_rect(mask_trim, 4, 3 + bob, 8, 3)  # crown band
        extras[(6, 3 + bob)] = 8  # empty gem socket
        extras[(7, 3 + bob)] = 8
        extras[(8, 2 + bob)] = 6
        extras[(9, 3 + bob)] = 6
        add_rect(mask_trim, 4, 12 + bob, 8, 10)  # long robe
        add_rect(mask_accent, 7, 16 + bob, 2, 4)
    elif kind == "aurine":
        add_ellipse(mask_hair, 8, 7 + bob, 4, 3)
        add_rect(mask_hair, 4, 8 + bob, 2, 4)
        add_rect(mask_hair, 10, 8 + bob, 2, 4)
        add_rect(mask_trim, 4, 12 + bob, 8, 12)
        add_rect(mask_accent, 7, 15 + bob, 2, 3)
        extras[(11, 6 + bob)] = 6  # sunbell clip
    elif kind == "morvane":
        add_rect(mask_hair, 5, 5 + bob, 6, 3)
        add_rect(mask_cloth, 6, 13 + bob, 4, 9)  # thin
        add_rect(mask_accent, 10, 16 + bob, 2, 3)  # ink stain
        extras[(6, 8 + bob)] = 1
        extras[(9, 8 + bob)] = 1
    elif kind == "kaito":
        add_rect(mask_hair, 5, 4 + bob, 6, 4)
        add_rect(mask_accent, 5, 14 + bob, 6, 5)  # red jacket over cloth
        extras[(8, 12 + bob)] = 15
    elif kind == "darius":
        add_rect(mask_hair, 4, 5 + bob, 8, 3)
        add_rect(mask_cloth, 4, 12 + bob, 8, 9)
        add_rect(mask_accent, 6, 14 + bob, 4, 3)
    elif kind == "yuna":
        add_rect(mask_hair, 4, 4 + bob, 8, 4)
        add_rect(mask_hair, 3, 8 + bob, 2, 6)
        add_rect(mask_hair, 11, 8 + bob, 2, 6)
        add_rect(mask_accent, 6, 14 + bob, 4, 4)
        extras[(8, 13 + bob)] = 11  # spectacles glint
    elif kind == "mira":
        add_rect(mask_hair, 4, 4 + bob, 8, 5)
        add_rect(mask_hair, 3, 7 + bob, 2, 5)
        add_rect(mask_accent, 7, 14 + bob, 2, 2)  # storm crystal
        extras[(8, 15 + bob)] = 11
    elif kind == "hask":
        add_rect(mask_hair, 5, 5 + bob, 6, 2)
        add_rect(mask_trim, 4, 12 + bob, 8, 4)  # armor
        add_rect(mask_accent, 6, 13 + bob, 4, 2)
    elif kind == "hollis":
        add_rect(mask_hair, 5, 5 + bob, 6, 2)
        add_rect(mask_trim, 4, 13 + bob, 8, 3)  # cloak braid
        extras[(12, 14 + bob)] = 6
        extras[(5, 8 + bob)] = 1
        extras[(9, 8 + bob)] = 1
    elif kind == "court":
        add_rect(mask_hair, 5, 5 + bob, 6, 3)
        add_rect(mask_trim, 5, 13 + bob, 6, 8)
    elif kind == "guard":
        add_rect(mask_trim, 4, 4 + bob, 8, 3)  # helm
        add_rect(mask_cloth, 4, 12 + bob, 8, 8)
        add_rect(mask_accent, 7, 14 + bob, 2, 3)
    else:
        add_rect(mask_hair, 5, 5 + bob, 6, 3)

    # Eyes / mouth, only on south and west so the back of the head stays clean.
    if facing == "S":
        extras[(6, 9 + bob)] = 1
        extras[(9, 9 + bob)] = 1
        extras[(7, 11 + bob)] = 3
    elif facing == "W":
        extras[(5, 9 + bob)] = 1
        extras[(6, 11 + bob)] = 3

    pix = {}
    for group, color in (
        (mask_boot, 9),
        (mask_cloth, 6),
        (mask_trim, 8),
        (mask_skin, 2),
        (mask_hair, 4),
        (mask_accent, 7),
    ):
        pix.update(outline_and_fill(group, color))
    pix.update(extras)

    # North view: hide the face, show hair over the head.
    if facing == "N":
        for y in range(6 + bob, 12 + bob):
            for x in range(5, 11):
                if (x, y) in pix and pix[(x, y)] in (2, 3):
                    pix[(x, y)] = 4
    return pix


def write_sheet(path: Path, pal, kind, run=False):
    im = new_indexed(144, 32, pal)
    px = im.load()
    for frame in range(9):
        # Run sheets use a slightly longer stride.
        src = frame
        pixels = person_pixels(kind, src)
        ox = frame * 16
        for (x, y), c in pixels.items():
            if run and src in (3, 4, 5, 6, 7, 8):
                x += 1 if (src % 2 == 0) else -1
            if 0 <= x < 16 and 0 <= y < 32:
                px[ox + x, y] = c
    im.save(path, transparency=0)


def write_orb(path: Path, pal):
    im = new_indexed(80, 32, pal)
    px = im.load()
    for frame in range(5):
        ox = frame * 16
        cracked = frame == 2
        ball = set()
        add_ellipse(ball, 8, 22, 5, 5)
        pix = outline_and_fill(ball, 11)
        # gold tripod
        for y, x0, x1 in ((27, 6, 10), (28, 4, 12), (29, 3, 13)):
            for x in range(x0, x1):
                pix[(x, y)] = 10
        pix[(8, 20)] = 15
        pix[(6, 21)] = 15
        if cracked:
            pix[(11, 20)] = 1
            pix[(12, 21)] = 1
            pix[(12, 22)] = 1
        for (x, y), c in pix.items():
            if 0 <= x < 16 and 0 <= y < 32:
                px[ox + x, y] = c
    im.save(path, transparency=0)


def draw_metatile(kind):
    """Return a 16x16 image of palette indices (list of 16 rows of 16 ints)."""
    g = [[0] * 16 for _ in range(16)]

    def rect(x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if 0 <= xx < 16 and 0 <= yy < 16:
                    g[yy][xx] = c

    def pix(x, y, c):
        if 0 <= x < 16 and 0 <= y < 16:
            g[y][x] = c

    if kind == "void":
        rect(0, 0, 16, 16, 0)
    elif kind == "cobble":
        rect(0, 0, 16, 16, 2)
        for x, y in ((1, 1), (6, 2), (11, 1), (3, 7), (9, 8), (14, 7), (2, 13), (8, 12), (13, 13)):
            pix(x, y, 3)
            pix(x + 1, y, 3)
        rect(0, 5, 16, 1, 1)
        rect(0, 11, 16, 1, 1)
        rect(7, 0, 1, 16, 1)
    elif kind == "wall":
        rect(0, 0, 16, 16, 4)
        rect(0, 0, 16, 3, 5)
        rect(0, 13, 16, 3, 5)
        rect(1, 4, 6, 4, 1)
        rect(9, 4, 6, 4, 1)
        pix(3, 6, 10)
        pix(11, 6, 10)
    elif kind == "tree":
        rect(0, 0, 16, 16, 13)
        rect(6, 10, 4, 6, 4)
        rect(2, 2, 12, 9, 6)
        rect(3, 3, 10, 7, 7)
        pix(5, 5, 13)
        pix(10, 4, 13)
    elif kind == "marble":
        rect(0, 0, 16, 16, 8)
        rect(0, 15, 16, 1, 9)
        rect(15, 0, 1, 16, 9)
        pix(4, 4, 9)
        pix(11, 9, 9)
    elif kind == "mwall":
        rect(0, 0, 16, 16, 9)
        rect(0, 0, 16, 2, 8)
        rect(1, 4, 14, 1, 10)
        rect(1, 10, 14, 1, 8)
    elif kind == "dais":
        rect(0, 0, 16, 16, 8)
        rect(0, 12, 16, 4, 10)
        rect(0, 12, 16, 1, 11)
    elif kind == "dirt":
        rect(0, 0, 16, 16, 12)
        pix(3, 4, 11)
        pix(10, 8, 11)
        pix(6, 12, 5)
        pix(13, 3, 5)
    elif kind == "grass":
        rect(0, 0, 16, 16, 13)
        for x, y in ((2, 3), (5, 6), (8, 2), (11, 7), (3, 11), (9, 12), (14, 4), (7, 9)):
            pix(x, y, 6)
            pix(x, y + 1, 7)
    elif kind == "fence":
        rect(0, 0, 16, 16, 13)
        rect(0, 4, 16, 3, 4)
        rect(0, 10, 16, 3, 4)
        rect(2, 2, 2, 12, 5)
        rect(12, 2, 2, 12, 5)
    elif kind == "flower":
        rect(0, 0, 16, 16, 13)
        for cx, cy in ((4, 5), (11, 8)):
            pix(cx, cy, 14)
            pix(cx - 1, cy, 14)
            pix(cx + 1, cy, 14)
            pix(cx, cy - 1, 10)
            pix(cx, cy + 1, 6)
    elif kind == "path":
        rect(0, 0, 16, 16, 12)
        rect(0, 0, 16, 1, 11)
        rect(0, 15, 16, 1, 11)
        pix(4, 6, 3)
        pix(11, 10, 3)
    elif kind == "door":
        rect(0, 0, 16, 16, 4)
        rect(3, 2, 10, 14, 5)
        rect(4, 3, 8, 12, 11)
        pix(10, 9, 10)
    elif kind == "well":
        rect(0, 0, 16, 16, 2)
        rect(2, 2, 12, 12, 9)
        rect(4, 4, 8, 8, 15)
        pix(6, 6, 11)
        pix(9, 8, 1)
    elif kind == "window":
        rect(0, 0, 16, 16, 4)
        rect(3, 3, 10, 7, 1)
        rect(4, 4, 8, 5, 10)
        pix(6, 6, 15)
        rect(0, 12, 16, 4, 5)
    elif kind == "roof":
        rect(0, 0, 16, 16, 5)
        rect(0, 0, 16, 4, 4)
        for y in range(4, 16, 4):
            rect(0, y, 16, 1, 1)
    elif kind == "circle":
        rect(0, 0, 16, 16, 2)
        for y in range(16):
            for x in range(16):
                if 10 <= (x - 8) ** 2 + (y - 8) ** 2 <= 28:
                    pix(x, y, 10)
                elif (x - 8) ** 2 + (y - 8) ** 2 < 10:
                    pix(x, y, 11)
        pix(8, 8, 15)
    elif kind == "cart":
        rect(0, 0, 16, 16, 12)
        rect(1, 6, 14, 6, 4)
        rect(2, 4, 12, 3, 11)
        pix(3, 13, 1)
        pix(12, 13, 1)
    elif kind == "hedge":
        rect(0, 0, 16, 16, 7)
        rect(1, 1, 14, 6, 6)
        pix(4, 3, 13)
        pix(11, 5, 14)
        rect(0, 10, 16, 6, 12)
    else:
        rect(0, 0, 16, 16, 5)
    return g


METATILES = [
    "void",
    "cobble",
    "wall",
    "tree",
    "marble",
    "mwall",
    "dais",
    "dirt",
    "grass",
    "fence",
    "flower",
    "path",
    "door",
    "well",
    "window",
    "roof",
    "circle",
    "cart",
    "hedge",
]

# Local ids, also the low 10 bits added to 0x200.
META = {name: i for i, name in enumerate(METATILES)}


def build_tileset():
    folder = ENGINE / "data/tilesets/secondary/unused_1"
    img = new_indexed(128, 64, TILE_PAL)
    px = img.load()
    for i, name in enumerate(METATILES):
        tile = draw_metatile(name)
        # 4 unique 8x8 tiles, row-major, stored at indices i*4 .. i*4+3
        for sub in range(4):
            sx = (sub % 2) * 8
            sy = (sub // 2) * 8
            tid = i * 4 + sub
            dx = (tid % 16) * 8
            dy = (tid // 16) * 8
            for y in range(8):
                for x in range(8):
                    px[dx + x, dy + y] = tile[sy + y][sx + x]
    img.save(folder / "tiles.png")
    for n in range(16):
        save_pal(folder / "palettes" / f"{n:02d}.pal", TILE_PAL)

    meta = bytearray(512 * 16)
    attr = bytearray(512 * 2)
    for i in range(len(METATILES)):
        tiles = []
        for sub in range(4):
            tid = i * 4 + sub
            # Secondary tiles live at VRAM 512+. Palette 6 is the first secondary palette.
            tiles.append((tid + 512) | (6 << 12))
        words = tiles + [0, 0, 0, 0]
        struct.pack_into("<8H", meta, i * 16, *words)
        behavior = {
            "cobble": 27,  # MB_PUDDLE, wet-street footsteps
            "grass": 7,    # MB_SHORT_GRASS, no wild battle
        }.get(METATILES[i], 0)
        struct.pack_into("<H", attr, i * 2, behavior)
    (folder / "metatiles.bin").write_bytes(meta)
    (folder / "metatile_attributes.bin").write_bytes(attr)


def pack_cell(name, solid):
    meta = 0x200 + META[name]
    elev = 3
    coll = 3 if solid else 0
    return meta | (coll << 10) | (elev << 12)


SOLID = {
    "void",
    "wall",
    "tree",
    "mwall",
    "fence",
    "door",
    "well",
    "window",
    "roof",
    "hedge",
}


def write_map_bin(path, rows):
    h = len(rows)
    w = len(rows[0])
    data = bytearray()
    for row in rows:
        if len(row) != w:
            raise SystemExit(f"ragged row in {path}")
        for name in row:
            data += struct.pack("<H", pack_cell(name, name in SOLID))
    path.write_bytes(data)
    border = struct.pack("<4H", *([pack_cell("void", True)] * 4))
    path.with_name("border.bin").write_bytes(border)
    return w, h


def earth_rows():
    # 16x10 from the spec. # wall, . cobble, T tree, @ and O are cobble.
    spec = [
        "###############T",
        "#....#....#....T",
        "#....#....#....#",
        "###############.",
        "................",
        "................",
        "................",
        "................",
        "TTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTTT",
    ]
    rows = []
    for line in spec:
        row = []
        for ch in line:
            row.append({"#": "wall", ".": "cobble", "T": "tree"}[ch])
        rows.append(row)
    return rows


def hall_rows():
    spec = [
        "######################",
        "#========^K^=========#",
        "#========^O^=========#",
        "#=======A===M========#",
        "#====================#",
        "#....................#",
        "#..1..2..3..4.....P..#",
        "#....................#",
        "#..G..............G..#",
        "#cccc............cccc#",
        "#....................#",
        "#........G..G........#",
        "#==========DD========#",
        "######################",
    ]
    rows = []
    for line in spec:
        row = []
        for ch in line:
            if ch == "#":
                row.append("mwall")
            elif ch in "=KAMO1234PGc":
                row.append("marble")
            elif ch == "^":
                row.append("dais")
            elif ch == ".":
                row.append("marble")
            elif ch == "D":
                row.append("door")
            else:
                row.append("marble")
        rows.append(row)
    return rows


def road_rows():
    rows = []
    width = 16
    for y in range(8):
        row = []
        for x in range(width):
            if y == 0 or y == 7 or x == 0 or x == 15:
                row.append("tree")
            elif y in (3, 4):
                row.append("dirt")
            else:
                row.append("grass")
        rows.append(row)
    # cart tiles
    rows[3][6] = "cart"
    rows[3][7] = "cart"
    rows[3][8] = "cart"
    rows[3][9] = "cart"
    return rows


def town_rows():
    # 24x16 walkable plaza. Doors are scenery, not warps.
    w, h = 24, 16
    rows = [["grass"] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if x == 0 or y == 0 or x == w - 1 or y == h - 1:
                rows[y][x] = "tree"
    for y in range(1, 5):
        for x in range(4, 9):
            rows[y][x] = "wall"
    rows[2][6] = "window"
    rows[3][6] = "door"
    for y in range(6, 10):
        for x in range(16, 22):
            rows[y][x] = "wall"
    rows[7][18] = "window"
    rows[8][18] = "door"
    rows[1][14] = "well"
    rows[1][15] = "well"
    rows[2][14] = "well"
    rows[2][15] = "well"
    for x in range(8, 16):
        for y in range(5, 11):
            if rows[y][x] == "grass":
                rows[y][x] = "path"
    for y in range(10, 15):
        rows[y][12] = "path"
    for x in range(2, 6):
        rows[12][x] = "flower"
        rows[13][x] = "flower"
    for x in range(17, 22):
        rows[12][x] = "flower"
    return rows


def obj(local_id, gfx, x, y, script, facing="MOVEMENT_TYPE_FACE_DOWN", flag="0"):
    entry = {
        "graphics_id": gfx,
        "x": x,
        "y": y,
        "elevation": 3,
        "movement_type": facing,
        "movement_range_x": 0,
        "movement_range_y": 0,
        "trainer_type": "TRAINER_TYPE_NONE",
        "trainer_sight_or_berry_tree_id": "0",
        "script": script,
        "flag": flag,
    }
    if local_id is not None:
        entry["local_id"] = local_id
    return entry


def map_json(map_id, name, layout, music, map_type, weather, objects, bg_events, allow_running=False):
    return {
        "id": map_id,
        "name": name,
        "layout": layout,
        "music": music,
        "region": "REGION_HOENN",
        "region_map_section": "MAPSEC_LITTLEROOT_TOWN",
        "requires_flash": False,
        "weather": weather,
        "map_type": map_type,
        "allow_cycling": False,
        "allow_escaping": False,
        "allow_running": allow_running,
        "show_map_name": False,
        "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
        "connections": None,
        "object_events": objects,
        "warp_events": [],
        "coord_events": [],
        "bg_events": bg_events,
    }


def layout_json(layout_id, name, w, h):
    return {
        "id": layout_id,
        "name": name,
        "width": w,
        "height": h,
        "border_width": 2,
        "border_height": 2,
        "primary_tileset": "gTileset_General",
        "secondary_tileset": "gTileset_Unused1",
        "border_filepath": f"data/layouts/{name.replace('_Layout', '')}/border.bin",
        "blockdata_filepath": f"data/layouts/{name.replace('_Layout', '')}/map.bin",
        "layout_version": "emerald",
    }


def write_maps():
    specs = []

    w, h = write_map_bin(ENGINE / "data/layouts/EarthStreet/map.bin", earth_rows())
    # border.bin was written beside map.bin; move it
    (ENGINE / "data/layouts/EarthStreet/border.bin").write_bytes(
        (ENGINE / "data/layouts/EarthStreet/map.bin").with_name("border.bin").read_bytes()
    )
    specs.append(("LAYOUT_EARTH_STREET", "EarthStreet_Layout", w, h))
    (ENGINE / "data/maps/EarthStreet/map.json").write_text(
        json.dumps(
            map_json(
                "MAP_EARTH_STREET",
                "EarthStreet",
                "LAYOUT_EARTH_STREET",
                "MUS_PETALBURG_WOODS",
                "MAP_TYPE_TOWN",
                "WEATHER_RAIN",
                [],
                [],
            ),
            indent=2,
        )
        + "\n"
    )

    w, h = write_map_bin(ENGINE / "data/layouts/SummoningHall/map.bin", hall_rows())
    specs.append(("LAYOUT_SUMMONING_HALL", "SummoningHall_Layout", w, h))
    hall_objs = [
        obj("LOCALID_SIGIL_KING", "OBJ_EVENT_GFX_NORMAN", 10, 1, "SummoningHall_EventScript_King"),
        obj("LOCALID_SIGIL_ORB", "OBJ_EVENT_GFX_POKE_BALL", 10, 2, "SummoningHall_EventScript_Orb"),
        obj("LOCALID_SIGIL_AURINE", "OBJ_EVENT_GFX_WOMAN_1", 8, 3, "SummoningHall_EventScript_Aurine"),
        obj("LOCALID_SIGIL_MORVANE", "OBJ_EVENT_GFX_SCIENTIST_1", 12, 3, "SummoningHall_EventScript_Morvane"),
        obj("LOCALID_SIGIL_KAITO", "OBJ_EVENT_GFX_MAN_1", 3, 6, "SummoningHall_EventScript_Kaito", "MOVEMENT_TYPE_FACE_UP"),
        obj("LOCALID_SIGIL_DARIUS", "OBJ_EVENT_GFX_MAN_3", 6, 6, "SummoningHall_EventScript_Darius", "MOVEMENT_TYPE_FACE_UP"),
        obj("LOCALID_SIGIL_YUNA", "OBJ_EVENT_GFX_WOMAN_2", 9, 6, "SummoningHall_EventScript_Yuna", "MOVEMENT_TYPE_FACE_UP"),
        obj("LOCALID_SIGIL_MIRA", "OBJ_EVENT_GFX_BEAUTY", 12, 6, "SummoningHall_EventScript_Mira", "MOVEMENT_TYPE_FACE_UP"),
        obj(None, "OBJ_EVENT_GFX_SAILOR", 3, 8, "SummoningHall_EventScript_Guard", "MOVEMENT_TYPE_FACE_UP"),
        obj(None, "OBJ_EVENT_GFX_SAILOR", 18, 8, "SummoningHall_EventScript_Guard", "MOVEMENT_TYPE_FACE_UP"),
        obj(None, "OBJ_EVENT_GFX_SAILOR", 9, 11, "SummoningHall_EventScript_Guard", "MOVEMENT_TYPE_FACE_UP"),
        obj(None, "OBJ_EVENT_GFX_SAILOR", 12, 11, "SummoningHall_EventScript_Guard", "MOVEMENT_TYPE_FACE_UP"),
        obj(None, "OBJ_EVENT_GFX_GENTLEMAN", 1, 9, "SummoningHall_EventScript_Court", "MOVEMENT_TYPE_FACE_UP"),
        obj(None, "OBJ_EVENT_GFX_GENTLEMAN", 2, 9, "SummoningHall_EventScript_Court", "MOVEMENT_TYPE_FACE_UP"),
        obj(None, "OBJ_EVENT_GFX_GENTLEMAN", 19, 9, "SummoningHall_EventScript_Court", "MOVEMENT_TYPE_FACE_UP"),
        obj(None, "OBJ_EVENT_GFX_GENTLEMAN", 20, 9, "SummoningHall_EventScript_Court", "MOVEMENT_TYPE_FACE_UP"),
    ]
    (ENGINE / "data/maps/SummoningHall/map.json").write_text(
        json.dumps(
            map_json(
                "MAP_SUMMONING_HALL",
                "SummoningHall",
                "LAYOUT_SUMMONING_HALL",
                "MUS_HALL_OF_FAME",
                "MAP_TYPE_INDOOR",
                "WEATHER_NONE",
                hall_objs,
                [],
            ),
            indent=2,
        )
        + "\n"
    )

    w, h = write_map_bin(ENGINE / "data/layouts/ExileRoad/map.bin", road_rows())
    specs.append(("LAYOUT_EXILE_ROAD", "ExileRoad_Layout", w, h))
    (ENGINE / "data/maps/ExileRoad/map.json").write_text(
        json.dumps(
            map_json(
                "MAP_EXILE_ROAD",
                "ExileRoad",
                "LAYOUT_EXILE_ROAD",
                "MUS_ROUTE101",
                "MAP_TYPE_ROUTE",
                "WEATHER_NONE",
                [obj("LOCALID_SIGIL_HASK", "OBJ_EVENT_GFX_SAILOR", 8, 4, "ExileRoad_EventScript_Hask", "MOVEMENT_TYPE_FACE_LEFT")],
                [],
            ),
            indent=2,
        )
        + "\n"
    )

    w, h = write_map_bin(ENGINE / "data/layouts/Thistlebrook/map.bin", town_rows())
    specs.append(("LAYOUT_THISTLEBROOK", "Thistlebrook_Layout", w, h))
    sign = {
        "type": "sign",
        "x": 14,
        "y": 1,
        "elevation": 0,
        "player_facing_dir": "BG_EVENT_PLAYER_FACING_ANY",
        "script": "Thistlebrook_EventScript_Sign",
    }
    (ENGINE / "data/maps/Thistlebrook/map.json").write_text(
        json.dumps(
            map_json(
                "MAP_THISTLEBROOK",
                "Thistlebrook",
                "LAYOUT_THISTLEBROOK",
                "MUS_LITTLEROOT",
                "MAP_TYPE_TOWN",
                "WEATHER_NONE",
                [obj("LOCALID_SIGIL_HOLLIS", "OBJ_EVENT_GFX_PROF_BIRCH", 8, 11, "Thistlebrook_EventScript_Hollis", "MOVEMENT_TYPE_FACE_DOWN")],
                [sign],
                allow_running=True,
            ),
            indent=2,
        )
        + "\n"
    )

    # Fix layout paths: name EarthStreet_Layout -> folder EarthStreet
    layouts_path = ENGINE / "data/layouts/layouts.json"
    layouts = json.loads(layouts_path.read_text())
    existing = {item["id"] for item in layouts["layouts"]}
    for layout_id, name, w, h in specs:
        folder = name.replace("_Layout", "")
        entry = {
            "id": layout_id,
            "name": name,
            "width": w,
            "height": h,
            "border_width": 2,
            "border_height": 2,
            "primary_tileset": "gTileset_General",
            "secondary_tileset": "gTileset_Unused1",
            "border_filepath": f"data/layouts/{folder}/border.bin",
            "blockdata_filepath": f"data/layouts/{folder}/map.bin",
            "layout_version": "emerald",
        }
        if layout_id in existing:
            layouts["layouts"] = [entry if item["id"] == layout_id else item for item in layouts["layouts"]]
        else:
            layouts["layouts"].append(entry)
    layouts_path.write_text(json.dumps(layouts, indent=2) + "\n")

    groups_path = ENGINE / "data/maps/map_groups.json"
    groups = json.loads(groups_path.read_text())
    if "gMapGroup_Sigilbound" not in groups["group_order"]:
        groups["group_order"].append("gMapGroup_Sigilbound")
    groups["gMapGroup_Sigilbound"] = ["EarthStreet", "SummoningHall", "ExileRoad", "Thistlebrook"]
    groups_path.write_text(json.dumps(groups, indent=2) + "\n")


def write_sprites():
    people = ENGINE / "graphics/object_events/pics/people"
    pairs = [
        (people / "brendan/walking.png", people / "brendan/running.png", HARU_PAL, "haru", ENGINE / "graphics/object_events/palettes/brendan.pal"),
        (people / "may/walking.png", people / "may/running.png", MINA_PAL, "mina", ENGINE / "graphics/object_events/palettes/may.pal"),
        (people / "gym_leaders/norman.png", None, KING_PAL, "king", ENGINE / "graphics/object_events/palettes/npc_4.pal"),
        (people / "woman_1.png", None, AURINE_PAL, "aurine", ENGINE / "graphics/object_events/palettes/npc_1.pal"),
        (people / "scientist_1.png", None, HERO_PAL, "morvane", None),
        (people / "man_1.png", None, HERO_PAL, "kaito", None),
        (people / "man_3.png", None, DARIUS_PAL, "darius", ENGINE / "graphics/object_events/palettes/npc_2.pal"),
        (people / "woman_2.png", None, HERO_PAL, "yuna", None),
        (people / "beauty.png", None, HERO_PAL, "mira", None),
        (people / "sailor.png", None, AURINE_PAL, "hask", None),
        (people / "prof_birch.png", None, HERO_PAL, "hollis", None),
        (people / "gentleman.png", None, HERO_PAL, "court", ENGINE / "graphics/object_events/palettes/npc_3.pal"),
    ]
    for walk, run, pal, kind, pal_path in pairs:
        if walk.stat().st_size == 0:
            raise SystemExit(f"missing {walk}")
        write_sheet(walk, pal, kind, run=False)
        if run is not None:
            write_sheet(run, pal, kind, run=True)
        if pal_path is not None:
            save_pal(pal_path, pal)
    write_orb(people / ".." / "misc" / "ball_poke.png", HERO_PAL)
    # Reflections reuse the same colors so a well doesn't flash the old palette.
    for src, dst in (
        ("brendan.pal", "brendan_reflection.pal"),
        ("may.pal", "may_reflection.pal"),
        ("npc_1.pal", "npc_1_reflection.pal"),
        ("npc_2.pal", "npc_2_reflection.pal"),
        ("npc_3.pal", "npc_3_reflection.pal"),
        ("npc_4.pal", "npc_4_reflection.pal"),
    ):
        folder = ENGINE / "graphics/object_events/palettes"
        if (folder / src).exists() and (folder / dst).exists():
            (folder / dst).write_text((folder / src).read_text())


def glyph(ch):
    # 5x7 uppercase pixel font, rows as bit strings.
    font = {
        "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
        "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
        "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
        "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
        "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
        "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
        "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
        "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
        "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
        "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
        "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
        "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
        "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
        "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
        "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
        "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
        "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
        "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
        "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
        " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    }
    return font.get(ch, font[" "])


def blit_text(buf, text, x, y, color, scale=2):
    cx = x
    for ch in text:
        g = glyph(ch)
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for sy in range(scale):
                        for sx in range(scale):
                            px = cx + gx * scale + sx
                            py = y + gy * scale + sy
                            if 0 <= px < 240 and 0 <= py < 160:
                                buf[py][px] = color
        cx += 6 * scale


def write_title():
    # 256-color mode 4 bitmap. Palette 0 is the night sky.
    pal = [(8, 10, 28)] * 256
    pal[0] = (8, 10, 28)
    pal[1] = (20, 28, 64)
    pal[2] = (232, 196, 96)
    pal[3] = (255, 236, 180)
    pal[4] = (168, 120, 48)
    pal[5] = (240, 240, 232)
    pal[6] = (120, 160, 210)
    pal[7] = (40, 48, 88)
    buf = [[0] * 240 for _ in range(160)]
    # horizon and a gold sigil
    for y in range(160):
        for x in range(240):
            if y > 118:
                buf[y][x] = 7
            dx, dy = x - 120, y - 78
            r2 = dx * dx + dy * dy
            if 26 * 26 <= r2 <= 32 * 32:
                buf[y][x] = 2
            elif r2 < 10 * 10:
                buf[y][x] = 3
            elif 70 < r2 < 90 and (x + y) % 7 == 0:
                buf[y][x] = 4
    # motes
    for x, y in ((30, 20), (50, 40), (200, 24), (180, 48), (24, 90), (210, 80), (70, 16), (160, 18)):
        buf[y][x] = 3
        if x + 1 < 240:
            buf[y][x + 1] = 2
    blit_text(buf, "SIGILBOUND", 28, 18, 5, 2)
    blit_text(buf, "ISEKAI HERO", 48, 40, 2, 2)
    blit_text(buf, "PRESS START", 42, 136, 6, 2)
    # one-pixel crack in the sigil, matching the orb
    buf[74][132] = 1
    buf[75][133] = 1

    raw = bytes(buf[y][x] for y in range(160) for x in range(240))
    rgb555 = []
    for r, g, b in pal:
        rgb555.append((r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10))
    out = ENGINE / "src/data/sigilbound_title.h"
    parts = ["// Generated by tools/gen_sigilbound_assets.py", "#ifndef SIGILBOUND_TITLE_H", "#define SIGILBOUND_TITLE_H", ""]
    parts.append("static const u16 sSigilboundTitlePal[256] __attribute__((aligned(4))) = {")
    parts.append(", ".join(f"0x{v:04X}" for v in rgb555))
    parts.append("};")
    parts.append("static const u8 sSigilboundTitleBmp[240 * 160] __attribute__((aligned(4))) = {")
    nums = [str(b) for b in raw]
    for i in range(0, len(nums), 32):
        parts.append(", ".join(nums[i : i + 32]) + ",")
    parts.append("};")
    parts.append("#endif")
    out.write_text("\n".join(parts) + "\n")


def main():
    import rs_pixels
    rs_pixels.install(globals())
    build_tileset()
    write_sprites()
    write_maps()
    write_title()
    rs_pixels.recolor_ui(ENGINE)
    rs_pixels.recolor_menu(ENGINE)
    import dense_art
    dense_art.build(ENGINE, ROOT)
    import licensed_art
    licensed_art.build()
    # preview sheet for a quick visual check
    preview = Image.open(ENGINE / "graphics/object_events/pics/people/brendan/walking.png")
    preview.save(ROOT / "docs/screenshots/preview_haru.png")
    Image.open(ENGINE / "graphics/object_events/pics/people/gym_leaders/norman.png").save(ROOT / "docs/screenshots/preview_king.png")
    Image.open(ENGINE / "data/tilesets/secondary/unused_1/tiles.png").save(ROOT / "docs/screenshots/preview_tiles.png")
    print("assets ok", "gold circle metatile", hex(0x200 + META["circle"]))


if __name__ == "__main__":
    main()
