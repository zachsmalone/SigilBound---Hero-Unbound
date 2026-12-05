"""Thistlebrook outdoor tiles, authored for this project.

Houses and round trees are pixels from Ninja Adventure by Pixel-Boy and AAA
(CC0), reduced to one 16-colour palette. Grass, dirt roads, the pond, fences,
the well, the market stall, and the guild sign are drawn in those same colours.
No other pack is mixed in.
"""

import struct
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine"
SRC = ROOT / "assets/ninja/tileset_village.png"
PORYTILES = Path("/tmp/tools/porytiles-linux-amd64/porytiles")
COLS = 16

# Index 0 is the GBA transparent colour. 1-15 are the pack's own colours,
# thinned to three tones per material plus the dark outline.
PAL = [
    (0, 0, 0),
    (20, 27, 27),       # 1 outline
    (173, 188, 58),     # 2 grass light
    (116, 163, 52),     # 3 grass mid
    (84, 102, 38),      # 4 grass dark
    (210, 179, 125),    # 5 dirt light / path edge
    (163, 117, 78),     # 6 dirt
    (150, 83, 64),      # 7 dirt dark
    (97, 55, 46),       # 8 wood
    (228, 109, 58),     # 9 roof
    (255, 173, 93),     # 10 roof light
    (238, 207, 155),    # 11 cream
    (206, 198, 106),    # 12 dry grass
    (84, 135, 137),     # 13 water
    (122, 122, 62),     # 14 olive shadow
    (200, 150, 107),    # 15 plaster
]


def nearest(rgb):
    best, bestd = 1, 1e9
    for i, c in enumerate(PAL[1:], start=1):
        d = (rgb[0] - c[0]) ** 2 + (rgb[1] - c[1]) ** 2 + (rgb[2] - c[2]) ** 2
        if d < bestd:
            best, bestd = i, d
    return best


def load_sheet():
    im = Image.open(SRC).convert("RGBA")
    out = Image.new("P", im.size, 0)
    out.putpalette([n for c in PAL for n in c] + [0, 0, 0] * (256 - len(PAL)))
    src, dst = im.load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = src[x, y]
            if a < 40:
                dst[x, y] = 0
            else:
                dst[x, y] = nearest((r, g, b))
    return out


def blank():
    im = Image.new("P", (16, 16), 0)
    im.putpalette([n for c in PAL for n in c] + [0, 0, 0] * (256 - len(PAL)))
    return im


def fill(idx):
    im = blank()
    px = im.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = idx
    return im


def grab(sheet, c, r):
    return sheet.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16))


def over(base, sprite):
    out = base.copy()
    bp, sp = out.load(), sprite.load()
    for y in range(16):
        for x in range(16):
            if sp[x, y] != 0:
                bp[x, y] = sp[x, y]
    return out


def grass(variant):
    im = fill(3)
    px = im.load()
    tufts = {
        0: ((3, 5, 2), (11, 12, 4), (6, 2, 12)),
        1: ((8, 3, 2), (13, 9, 4), (2, 11, 14)),
        2: ((5, 13, 2), (12, 6, 4), (9, 9, 12)),
    }[variant]
    for x, y, col in tufts:
        px[x, y] = col
    return im


def tall(variant):
    im = grass(variant)
    px = im.load()
    cols = (4, 9, 13) if variant == 0 else (2, 7, 11)
    for c in cols:
        px[c, 4] = 2
        px[c, 5] = 2
        px[c, 6] = 4
        px[c, 7] = 3
    return im


def dirt():
    im = fill(6)
    px = im.load()
    px[4, 7] = 5
    px[12, 11] = 7
    return im


def flower(petal):
    im = grass(0)
    px = im.load()
    for x, y in ((6, 6), (8, 6), (7, 5), (7, 7)):
        px[x, y] = petal
    px[7, 8] = 4
    return im


def path_edge(side):
    """Dirt with a one-pixel cream edge against grass. Side is where the grass is."""
    im = dirt()
    g = grass(0)
    gp, px = g.load(), im.load()
    for y in range(16):
        for x in range(16):
            grass_here = (
                (side == "n" and y < 4)
                or (side == "s" and y > 11)
                or (side == "w" and x < 4)
                or (side == "e" and x > 11)
                or (side == "nw" and x + y < 6)
                or (side == "ne" and (15 - x) + y < 6)
                or (side == "sw" and x + (15 - y) < 6)
                or (side == "se" and (15 - x) + (15 - y) < 6)
                or (side == "in_nw" and x < 5 and y < 5)
                or (side == "in_ne" and x > 10 and y < 5)
                or (side == "in_sw" and x < 5 and y > 10)
                or (side == "in_se" and x > 10 and y > 10)
            )
            edge = (
                (side == "n" and y == 4)
                or (side == "s" and y == 11)
                or (side == "w" and x == 4)
                or (side == "e" and x == 11)
                or (side == "nw" and x + y == 6)
                or (side == "ne" and (15 - x) + y == 6)
                or (side == "sw" and x + (15 - y) == 6)
                or (side == "se" and (15 - x) + (15 - y) == 6)
                or (side == "in_nw" and (x == 5 or y == 5) and x < 7 and y < 7)
                or (side == "in_ne" and (x == 10 or y == 5) and x > 8 and y < 7)
                or (side == "in_sw" and (x == 5 or y == 10) and x < 7 and y > 8)
                or (side == "in_se" and (x == 10 or y == 10) and x > 8 and y > 8)
            )
            if grass_here:
                px[x, y] = gp[x, y]
            elif edge:
                px[x, y] = 5
    return im


def water():
    im = fill(13)
    px = im.load()
    px[4, 5] = 11
    px[5, 5] = 11
    px[11, 10] = 11
    return im


def shore(side):
    im = water()
    g = grass(1)
    gp, px = g.load(), im.load()
    for y in range(16):
        for x in range(16):
            if (side == "n" and y < 5) or (side == "s" and y > 10) or (side == "w" and x < 5) or (side == "e" and x > 10):
                px[x, y] = gp[x, y]
            elif (side == "n" and y == 5) or (side == "s" and y == 10) or (side == "w" and x == 5) or (side == "e" and x == 10):
                px[x, y] = 11
    return im


def fence():
    im = grass(2)
    px = im.load()
    for x in range(16):
        px[x, 6] = 8
        px[x, 7] = 7
        px[x, 11] = 8
        px[x, 12] = 7
    for y in range(4, 15):
        px[3, y] = 8
        px[4, y] = 1
        px[11, y] = 8
        px[12, y] = 1
    return im


def well():
    im = grass(0)
    px = im.load()
    for y in range(4, 14):
        for x in range(4, 13):
            ring = x in (4, 5, 12) or y in (4, 5, 13)
            px[x, y] = 11 if ring else 1
            if y < 7 and x in (6, 7):
                px[x, y] = 5
    return im


def stall(left):
    im = grass(1)
    px = im.load()
    for y in range(3, 8):
        for x in range(16):
            px[x, y] = 10 if y == 3 else 9
    for y in range(8, 15):
        px[2 if left else 13, y] = 8
    for x in range(16):
        px[x, 11] = 11
        px[x, 12] = 8
    return im


def sign():
    im = grass(2)
    px = im.load()
    for y in range(3, 9):
        for x in range(3, 13):
            px[x, y] = 11
            if x in (3, 12) or y in (3, 8):
                px[x, y] = 8
    px[6, 5] = 9
    px[7, 5] = 9
    px[8, 6] = 9
    for y in range(9, 15):
        px[7, y] = 8
        px[8, y] = 1
    return im


def ledge():
    im = fill(7)
    px = im.load()
    g = grass(0).load()
    for y in range(6):
        for x in range(16):
            px[x, y] = g[x, y]
    for x in range(16):
        px[x, 6] = 5
        px[x, 7] = 1
    return im


class Catalog:
    def __init__(self):
        self.names = []
        self.bottom = []
        self.top = []
        self.solid = []
        self.behavior = []

    def add(self, name, bottom, top=None, solid=False, behavior="0"):
        self.names.append(name)
        self.bottom.append(bottom)
        self.top.append(top if top is not None else blank())
        self.solid.append(solid)
        self.behavior.append(behavior)
        return len(self.names) - 1

    def index(self, name):
        return self.names.index(name)

    def write(self, folder):
        n = len(self.names)
        rows = (n + COLS - 1) // COLS
        size = (COLS * 16, rows * 16)

        def pack(tiles):
            img = Image.new("RGBA", size, (0, 0, 0, 0))
            for i, tile in enumerate(tiles):
                pal = tile.getpalette()
                src = tile.load()
                rgba = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
                dst = rgba.load()
                for y in range(16):
                    for x in range(16):
                        idx = src[x, y]
                        if idx == 0:
                            continue
                        dst[x, y] = (pal[idx * 3], pal[idx * 3 + 1], pal[idx * 3 + 2], 255)
                img.paste(rgba, ((i % COLS) * 16, (i // COLS) * 16), rgba)
            return img

        src = folder / "porytiles_src"
        src.mkdir(parents=True, exist_ok=True)
        pack(self.bottom).save(src / "bottom.png")
        pack([blank() for _ in self.names]).save(src / "middle.png")
        pack(self.top).save(src / "top.png")
        lines = ["id,behavior"]
        for i, beh in enumerate(self.behavior):
            if beh != "0":
                lines.append(f"{i},{beh}")
        (src / "attributes.csv").write_text("\n".join(lines) + "\n")


def build(sheet):
    cat = Catalog()
    for i in range(3):
        cat.add(f"grass{i}", grass(i))
    cat.add("tall0", tall(0), behavior="MB_TALL_GRASS")
    cat.add("tall1", tall(1), behavior="MB_TALL_GRASS")
    cat.add("flow_r", flower(9))
    cat.add("flow_c", flower(11))
    cat.add("path", dirt())
    for side in ("n", "s", "w", "e", "nw", "ne", "sw", "se", "in_nw", "in_ne", "in_sw", "in_se"):
        cat.add(f"path_{side}", path_edge(side))
    # Round tree, 3 wide by 2 tall, from the pack. Top row hangs over the player.
    for dx in range(3):
        canopy = grab(sheet, 1 + dx, 6)
        cat.add(f"tree_t{dx}", grass(dx % 3), top=canopy, solid=False)
    for dx in range(3):
        base = over(grass(dx % 3), grab(sheet, 1 + dx, 7))
        cat.add(f"tree_b{dx}", base, solid=True)
    # Timber cottage, 4 by 5, pack pixels over grass so the eaves don't punch holes.
    for dy in range(5):
        for dx in range(4):
            tile = over(grass(0), grab(sheet, 12 + dx, 6 + dy))
            cat.add(f"house_{dx}_{dy}", tile, solid=True)
    cat.add("fence", fence(), solid=True)
    cat.add("well", well(), solid=True)
    cat.add("stall_l", stall(True), solid=True)
    cat.add("stall_r", stall(False), solid=True)
    cat.add("sign", sign(), solid=True)
    cat.add("ledge", ledge(), solid=True)
    cat.add("water", water(), solid=True)
    for side in ("n", "s", "w", "e"):
        cat.add(f"shore_{side}", shore(side), solid=True)
    return cat


def paint(cat):
    w, h = 28, 20
    names = set()

    def C(name, solid=None):
        names.add(name)
        if solid is None:
            solid = cat.solid[cat.index(name)]
        coll = 3 if solid else 0
        return (0x200 + cat.index(name)) | (coll << 10) | (3 << 12)

    rows = [[C(f"grass{(x + y) % 3}", False) for x in range(w)] for y in range(h)]

    def can(x, y):
        return 0 <= x < w and 0 <= y < h

    def put(x, y, name, solid=None):
        if can(x, y):
            rows[y][x] = C(name, solid)

    # Dirt roads. Two tiles wide, light edge chosen from the neighbours afterwards.
    road = set()
    for y in range(7, 17):
        road.add((11, y))
        road.add((12, y))
    for x in range(4, 25):
        road.add((x, 13))
        road.add((x, 14))
    for y in range(11, 14):
        road.add((8, y))
    road.add((18, 13))

    def edge_name(x, y):
        n = (x, y - 1) in road
        s = (x, y + 1) in road
        we = (x - 1, y) in road
        ea = (x + 1, y) in road
        if n and s and we and ea:
            return "path"
        if not n and s and we and ea:
            return "path_n"
        if n and not s and we and ea:
            return "path_s"
        if n and s and not we and ea:
            return "path_w"
        if n and s and we and not ea:
            return "path_e"
        if not n and s and not we and ea:
            return "path_nw"
        if not n and s and we and not ea:
            return "path_ne"
        if n and not s and not we and ea:
            return "path_sw"
        if n and not s and we and not ea:
            return "path_se"
        return "path"

    for x, y in road:
        put(x, y, edge_name(x, y), False)

    # Cottage on the left of the plaza, guild cottage on the right. Both sit
    # above the road so the arrival tile (12, 13) sees a roof and open dirt.
    for dy in range(5):
        for dx in range(4):
            put(4 + dx, 8 + dy, f"house_{dx}_{dy}")
            put(19 + dx, 8 + dy, f"house_{dx}_{dy}")

    # Pond just above the road, right of centre, inside the arrival view.
    for y in range(9, 12):
        for x in range(14, 17):
            put(x, y, "water")
    for x in range(14, 17):
        put(x, 8, "shore_n")
        put(x, 12, "shore_s")
    for y in range(9, 12):
        put(13, y, "shore_w")
        put(17, y, "shore_e")

    # Trees: top row is canopy over grass, bottom row is the trunk.
    def tree(x, y):
        for dx in range(3):
            if (x + dx, y) in road or (x + dx, y + 1) in road:
                return
            put(x + dx, y, f"tree_t{dx}", False)
            put(x + dx, y + 1, f"tree_b{dx}")

    for tx, ty in ((0, 1), (8, 2), (22, 2), (0, 15), (24, 16), (8, 17)):
        tree(tx, ty)

    # Flowers along the road, not on it.
    for x, y in ((6, 12), (9, 12), (10, 12), (13, 12), (18, 12), (7, 15), (16, 15), (6, 7), (9, 6)):
        if (x, y) not in road:
            put(x, y, "flow_r" if x % 2 == 0 else "flow_c", False)

    for x in range(1, 4):
        for y in range(3, 6):
            put(x, y, "tall0" if (x + y) % 2 == 0 else "tall1", False)

    for x in range(8, 13):
        put(x, 17, "fence")
    put(9, 16, "well")
    put(15, 16, "stall_l")
    put(16, 16, "stall_r")
    put(5, 12, "sign")
    put(15, 12, "sign")
    for y in range(2, 8):
        put(0, y, "ledge")

    # Gameplay tiles stay open even if a prop landed on them.
    for x, y in ((8, 11), (10, 12), (11, 12), (12, 8), (12, 9), (18, 13), (15, 13), (5, 13)):
        put(x, y, "path", False)
    return rows, C("grass0", False)


def force_tree_overhead(folder, cat):
    """Canopy metatiles must be split so the leaves draw above the player."""
    path = folder / "porytiles_bin/metatile_attributes.bin"
    data = bytearray(path.read_bytes())
    for name in cat.names:
        if not name.startswith("tree_t"):
            continue
        i = cat.index(name)
        struct.pack_into("<H", data, i * 2, 0x2000)  # layer type SPLIT
    path.write_bytes(data)


def main():
    sheet = load_sheet()
    cat = build(sheet)
    folder = ENGINE / "data/tilesets/secondary/sigil_town"
    cat.write(folder)
    subprocess.run(
        [
            str(PORYTILES),
            "compile-tileset",
            "gTileset_SigilTown",
            "--project-root",
            str(ENGINE),
            "--metatile-attribute-size",
            "2",
            "--primary-pairing-mode",
            "manual",
            "--primary-pairing-partners",
            "gTileset_SigilBlank",
            "--ignore-triple-layer-content",
            "--no-verify-checksums",
        ],
        check=True,
    )
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from porytiles_layers import ensure_gbapal, force_secondary_palettes

    force_secondary_palettes(folder / "porytiles_bin/metatiles.bin")
    force_tree_overhead(folder, cat)
    # The engine builds 4bpp from the png. Keep indices in 0-15 so gbagfx
    # does not keep only a low nibble of an 8-bit index.
    from porytiles_layers import flatten_tile_indices
    flatten_tile_indices(folder / "porytiles_bin/tiles.png")
    rows, border = paint(cat)
    out = ENGINE / "data/layouts/Thistlebrook/map.bin"
    data = bytearray()
    for row in rows:
        for value in row:
            data += struct.pack("<H", value)
    out.write_bytes(data)
    out.with_name("border.bin").write_bytes(struct.pack("<4H", *([border] * 4)))
    # Preview the authored layers, before palette packing changes anything.
    h, w = 20, 28
    def as_rgba(tile):
        pal = tile.getpalette()
        src = tile.load()
        rgba = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        dst = rgba.load()
        for yy in range(16):
            for xx in range(16):
                idx = src[xx, yy]
                if idx:
                    dst[xx, yy] = (pal[idx * 3], pal[idx * 3 + 1], pal[idx * 3 + 2], 255)
        return rgba

    prev = Image.new("RGBA", (w * 16, h * 16), (0, 0, 0, 255))
    for y, row in enumerate(rows):
        for x, value in enumerate(row):
            i = (value & 0x3FF) - 0x200
            tile = as_rgba(cat.bottom[i])
            tile.alpha_composite(as_rgba(cat.top[i]))
            prev.paste(tile, (x * 16, y * 16))
    prev.save(ROOT / "docs/screenshots/town_after.png")
    png = Image.open(folder / "porytiles_bin/tiles.png")
    tiles = (png.width // 8) * (png.height // 8)
    print("town tiles", tiles, "metatiles", len(cat.names))
    gfx = ENGINE / "src/data/tilesets/graphics.h"
    text = gfx.read_text()
    old = 'sigil_town/porytiles_bin/tiles.png", ".4bpp.fastSmol", "-num_tiles '
    start = text.find(old)
    if start < 0:
        raise SystemExit("num_tiles marker missing")
    end = text.find("-Wnum_tiles", start)
    text = text[: start + len(old)] + str(tiles) + " " + text[end:]
    gfx.write_text(text)
    print("num_tiles set", tiles)


if __name__ == "__main__":
    main()
