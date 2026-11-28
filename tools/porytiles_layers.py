"""Build the throne hall and Thistlebrook tilesets for porytiles.

Sources, both already credited in CREDITS.md:
- DawnLike (DragonDePlatino, DawnBringer palette), CC-BY 4.0: hall floors, walls, rugs.
- surt town tiles, CC0: town grass, roofs, trees, fences, water.

Porytiles compiles the bottom/middle/top layers. This script does not vendor porytiles.
"""

import json
import shutil
import struct
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine"
PORYTILES = Path("/tmp/tools/porytiles-linux-amd64/porytiles")
DAWN = Path("/tmp/artsrc/dawnlike/Objects")
SURT = Path("/tmp/artsrc/town_tiles.png")

COLS = 16


def sheet_rgba(path):
    im = Image.open(path)
    if im.mode != "P":
        return im.convert("RGBA")
    pal = im.getpalette() or []
    out = Image.new("RGBA", im.size)
    src, dst = im.load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            i = src[x, y]
            if i == 0 or i * 3 + 2 >= len(pal):
                dst[x, y] = (0, 0, 0, 0)
            else:
                dst[x, y] = (pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2], 255)
    return out


def cut(im, col, row):
    return im.crop((col * 16, row * 16, col * 16 + 16, row * 16 + 16))


def blank():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def fill(color):
    return Image.new("RGBA", (16, 16), color + (255,))


def slab(base, joint):
    """A stone slab. One joint on the bottom and right, not a repeating fan."""
    img = fill(base)
    px = img.load()
    for i in range(16):
        px[i, 15] = joint + (255,)
        px[15, i] = joint + (255,)
    return img


def colors_of(tile):
    return [p[:3] for p in tile.getdata() if p[3] > 200]


def darkest(tile):
    cols = colors_of(tile)
    if not cols:
        return (40, 32, 48)
    return min(cols, key=lambda c: c[0] + c[1] + c[2])


def lightest(tile):
    cols = colors_of(tile)
    if not cols:
        return (236, 217, 152)
    return max(cols, key=lambda c: c[0] + c[1] + c[2])


def shadow_right(tile):
    d = darkest(tile)
    out = tile.copy()
    px = out.load()
    for y in range(16):
        for x in range(11, 16):
            if px[x, y][3] > 200:
                px[x, y] = d + (255,)
    return out


def shadow_top(tile, rows=4):
    d = darkest(tile)
    out = tile.copy()
    px = out.load()
    for y in range(rows):
        for x in range(16):
            if px[x, y][3] > 200:
                px[x, y] = d + (255,)
    return out


def key_color(tile, rgb):
    out = tile.copy()
    px = out.load()
    for y in range(16):
        for x in range(16):
            if px[x, y][:3] == rgb:
                px[x, y] = (0, 0, 0, 0)
    return out


def pillar_from(wall):
    """A shaded column with floor showing on either side."""
    out = blank()
    strip = wall.crop((4, 0, 12, 16))
    out.paste(strip, (4, 0), strip)
    return shadow_right(out)


def window_from(wall, glow):
    out = wall.copy()
    px = out.load()
    for y in range(4, 12):
        for x in range(4, 12):
            px[x, y] = glow + (255,)
    # A darker frame so the light reads as a window, not a hole.
    frame = darkest(wall)
    for x in range(3, 13):
        px[x, 3] = frame + (255,)
        px[x, 12] = frame + (255,)
    for y in range(3, 13):
        px[3, y] = frame + (255,)
        px[12, y] = frame + (255,)
    return out


def banner(cloth, gold, pole):
    out = blank()
    px = out.load()
    for y in range(2):
        for x in range(3, 13):
            px[x, y] = pole + (255,)
    for y in range(2, 14):
        for x in range(4, 12):
            px[x, y] = gold + (255,) if x in (4, 11) or y in (6, 7) else cloth + (255,)
    return out


def edge(path, grass, side):
    """Keep the path interior and let grass cover one side."""
    out = path.copy()
    g = grass.load()
    px = out.load()
    for y in range(16):
        for x in range(16):
            take = (
                (side == "n" and y < 5)
                or (side == "s" and y >= 11)
                or (side == "w" and x < 5)
                or (side == "e" and x >= 11)
            )
            if take and g[x, y][3] > 200:
                px[x, y] = g[x, y]
    return out


def flowers(grass, petal, leaf):
    out = grass.copy()
    px = out.load()
    for x, y in ((4, 4), (5, 5), (11, 7), (7, 11), (12, 12)):
        px[x, y] = petal + (255,)
        if y + 1 < 16:
            px[x, y + 1] = leaf + (255,)
    return out


def cliff(grass, stone):
    out = stone.copy()
    g = grass.load()
    px = out.load()
    for y in range(5):
        for x in range(16):
            px[x, y] = g[x, y]
    d = darkest(stone)
    for y in range(5, 16):
        px[0, y] = d + (255,)
        px[1, y] = d + (255,)
    return out


def quantize(tile, limit=15):
    """Keep each layer inside a GBA tile's color budget."""
    cols = []
    for p in tile.getdata():
        if p[3] > 200 and p[:3] not in cols:
            cols.append(p[:3])
    if len(cols) <= limit:
        return tile
    # Merge the closest pair until the tile fits.
    cols = cols[:]
    while len(cols) > limit:
        best = None
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                d = sum((cols[i][k] - cols[j][k]) ** 2 for k in range(3))
                if best is None or d < best[0]:
                    best = (d, i, j)
        i, j = best[1], best[2]
        merged = tuple((cols[i][k] + cols[j][k]) // 2 for k in range(3))
        drop = cols.pop(j)
        cols[i] = merged
        # The popped color is remapped below via nearest of the remaining set.
        cols.append(drop)  # keep a record? no, we already popped. remap uses cols without drop.
        # Wait, we popped j into drop and then appended it back. Undo that.
        cols.pop()
    out = tile.copy()
    px = out.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a < 200:
                continue
            nearest = min(cols, key=lambda c: (r - c[0]) ** 2 + (g - c[1]) ** 2 + (b - c[2]) ** 2)
            px[x, y] = nearest + (255,)
    return out


class Catalog:
    def __init__(self):
        self.names = []
        self.bottom = []
        self.middle = []
        self.top = []

    def add(self, name, bottom=None, middle=None, top=None):
        self.names.append(name)
        self.bottom.append(quantize(bottom or blank()))
        self.middle.append(quantize(middle or blank()))
        self.top.append(quantize(top or blank()))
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
                img.paste(tile, ((i % COLS) * 16, (i // COLS) * 16), tile)
            return img

        src = folder / "porytiles_src"
        src.mkdir(parents=True, exist_ok=True)
        pack(self.bottom).save(src / "bottom.png")
        pack(self.middle).save(src / "middle.png")
        pack(self.top).save(src / "top.png")
        (src / "attributes.csv").write_text("id,behavior\n")
        # A flattened preview of the catalog, bottom then middle then top.
        preview = pack(self.bottom)
        mid, top = pack(self.middle), pack(self.top)
        preview.alpha_composite(mid)
        preview.alpha_composite(top)
        preview.save(folder / "catalog_preview.png")
        return preview


def build_hall():
    # Colors are the solid DawnBringer swatches on DawnLike's floor sheet (CC-BY 4.0).
    # The scalloped floor tile from that sheet reads as a fan of triangles, so the
    # slabs below are assembled from the swatches instead of that one tile.
    pale = (223, 239, 215)
    tan = (211, 170, 154)
    grey = (117, 113, 97)
    dark = (20, 12, 28)
    blue = (48, 52, 109)
    light_blue = (89, 125, 207)
    red = (211, 69, 73)
    gold = (219, 215, 93)
    brown = (134, 77, 48)
    maroon = (69, 36, 52)
    marble_a = slab(pale, tan)
    marble_b = slab(tan, grey)
    marble_c = slab(pale, grey)
    px = marble_c.load()
    px[4, 4] = tan + (255,)
    px[5, 4] = tan + (255,)
    wood = fill(brown)
    wpx = wood.load()
    for y in (4, 9, 14):
        for x in range(16):
            wpx[x, y] = maroon + (255,)
    wood_b = wood.copy()
    carpet = fill(red)
    cpx = carpet.load()
    for y in range(16):
        for x in (0, 1, 14, 15):
            cpx[x, y] = gold + (255,)
    wall = fill(blue)
    wal = wall.load()
    for y in range(16):
        wal[0, y] = light_blue + (255,)
        wal[1, y] = light_blue + (255,)
        wal[14, y] = dark + (255,)
        wal[15, y] = dark + (255,)
    glow = pale
    cat = Catalog()
    cat.add("marble_a", bottom=marble_a)
    cat.add("marble_b", bottom=marble_b)
    cat.add("marble_c", bottom=marble_c)
    cat.add("wood", bottom=wood)
    cat.add("wood_b", bottom=wood_b)
    cat.add("carpet", bottom=carpet)
    cat.add("carpet_edge", bottom=carpet)
    cat.add("wall", bottom=wall)
    cat.add("wall_b", bottom=wall)
    cat.add("wall_shadow", bottom=shadow_top(wall))
    cat.add("window", bottom=window_from(wall, glow))
    cat.add("window_b", bottom=window_from(wall, gold))
    cat.add("banner", bottom=wall, top=banner(red, gold, dark))
    cat.add("banner_b", bottom=wall, top=banner(red, gold, dark))
    cat.add("pillar", bottom=marble_a, middle=pillar_from(wall))
    cat.add("pillar_b", bottom=marble_b, middle=pillar_from(wall))
    cat.add("torch", bottom=marble_a, top=banner(gold, red, dark))
    cat.add("door", bottom=fill(maroon))
    return cat


def build_town():
    surt_p = Image.open(SURT)
    pal = surt_p.getpalette()
    surt = Image.new("RGBA", surt_p.size)
    src, dst = surt_p.load(), surt.load()
    for y in range(surt_p.height):
        for x in range(surt_p.width):
            i = src[x, y]
            dst[x, y] = (pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2], 255)

    def s(idx):
        return cut(surt, idx % 10, idx // 10)

    grass, grass2 = s(10), s(11)
    # surt's stone tile reads as a brick wall when it is the road. Dirt is
    # painted from the same CC0 palette.
    path = fill((166, 138, 125))
    pp = path.load()
    for x, y in ((2, 3), (7, 6), (11, 2), (13, 9), (5, 12), (9, 14)):
        pp[x, y] = (108, 66, 87, 255)
        pp[x + 1, y] = (192, 118, 53, 255)
    tree, pine, bush = s(17), s(16), s(18)
    black = (0, 0, 0)
    tree_top, pine_top, bush_top = key_color(tree, black), key_color(pine, black), key_color(bush, black)
    fence = key_color(s(14), (216, 210, 192))
    cat = Catalog()
    cat.add("grass", bottom=grass)
    cat.add("grass2", bottom=grass2)
    cat.add("flowers", bottom=flowers(grass, (236, 217, 152), (51, 117, 68)))
    cat.add("flowers_b", bottom=flowers(grass2, (133, 56, 56), (29, 63, 46)))
    cat.add("path", bottom=path)
    cat.add("path_n", bottom=edge(path, grass, "n"))
    cat.add("path_s", bottom=edge(path, grass, "s"))
    cat.add("path_w", bottom=edge(path, grass, "w"))
    cat.add("path_e", bottom=edge(path, grass, "e"))
    cat.add("tree", bottom=grass, top=tree_top)
    cat.add("pine", bottom=grass2, top=pine_top)
    cat.add("bush", bottom=grass, top=bush_top)
    cat.add("fence", bottom=grass, middle=fence)
    cat.add("wall", bottom=s(3))
    cat.add("wall_b", bottom=s(5))
    cat.add("window", bottom=s(4))
    cat.add("door", bottom=s(1))
    cat.add("roof_l", bottom=grass, top=key_color(s(20), black))
    cat.add("roof_m", bottom=grass, top=key_color(s(21), black))
    cat.add("roof_r", bottom=grass, top=key_color(s(25), black))
    cat.add("wall_shadow", bottom=shadow_top(s(3), 4))
    cat.add("cliff", bottom=cliff(grass, path))
    cat.add("water", bottom=s(19))
    cat.add("well", bottom=s(15))
    cat.add("sign", bottom=grass, middle=s(13))
    return cat


def compile_primary(name):
    cmd = [
        str(PORYTILES),
        "compile-tileset",
        name,
        "--project-root",
        str(ENGINE),
        "--metatile-attribute-size",
        "2",
    ]
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)


def compile_tileset(name):
    # Porytiles 2.0 segfaults with pairing off, and it will not compile a
    # secondary set against the engine's own primary because that primary is
    # not porytiles-managed. gTileset_SigilBlank is an empty managed primary
    # used only as that partner. It is not referenced by any map.
    cmd = [
        str(PORYTILES),
        "compile-tileset",
        name,
        "--project-root",
        str(ENGINE),
        "--metatile-attribute-size",
        "2",
        "--primary-pairing-mode",
        "manual",
        "--primary-pairing-partners",
        "gTileset_SigilBlank",
        "--ignore-triple-layer-content",
    ]
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)


def force_secondary_palettes(path):
    """A tile that only needed black can be assigned palette 0. The engine
    loads secondary colors from palette 6 up, so pin those tiles there.
    Palette 6 index 1 is black, which is the only index those tiles use."""
    data = bytearray(Path(path).read_bytes())
    for i in range(0, len(data), 2):
        word = struct.unpack_from("<H", data, i)[0]
        if word and (word >> 12) < 6:
            struct.pack_into("<H", data, i, (word & 0x0FFF) | (6 << 12))
    Path(path).write_bytes(data)


def flatten_tile_indices(tiles_png):
    """Porytiles writes an 8-bit indexed sheet whose low nibble is the real
    GBA index. gbagfx keeps that nibble only when the png itself is 16 colors."""
    im = Image.open(tiles_png)
    if im.mode != "P":
        return
    px = im.load()
    out = Image.new("P", im.size)
    out.putpalette([c for i in range(16) for c in (i * 16, i * 16, i * 16)])
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            dst[x, y] = px[x, y] & 0x0F
    out.save(tiles_png)


def emit_engine_files(folder):
    """Turn porytiles' png/pal output into the lz and gbapal files the headers include."""
    gbagfx = ENGINE / "tools/gbagfx/gbagfx"
    bin_dir = folder / "porytiles_bin"
    tiles_png = bin_dir / "tiles.png"
    flatten_tile_indices(tiles_png)
    tiles_4 = bin_dir / "tiles.4bpp"
    subprocess.run([str(gbagfx), str(tiles_png), str(tiles_4)], check=True)
    subprocess.run([str(gbagfx), str(tiles_4), str(bin_dir / "tiles.4bpp.lz")], check=True)
    pal_dir = bin_dir / "palettes"
    blank = "JASC-PAL\n0100\n16\n" + "\n".join(["0 0 0"] * 16) + "\n"
    for i in range(16):
        pal = pal_dir / f"{i:02d}.pal"
        if not pal.exists():
            pal.write_text(blank)
        subprocess.run([str(gbagfx), str(pal), str(pal_dir / f"{i:02d}.gbapal")], check=True)


def ensure_gbapal(folder):
    emit_engine_files(folder)


def cell(index, solid):
    coll = 3 if solid else 0
    return (0x200 + index) | (coll << 10) | (3 << 12)


def write_bin(path, rows, border):
    data = bytearray()
    for row in rows:
        for value in row:
            data += struct.pack("<H", value)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    path.with_name("border.bin").write_bytes(struct.pack("<4H", *([border] * 4)))


def paint_hall(cat):
    w, h = 22, 14
    idx = cat.index
    floor = cell(idx("marble_a"), False)
    floor_b = cell(idx("marble_b"), False)
    floor_c = cell(idx("marble_c"), False)
    wood = cell(idx("wood"), False)
    carpet = cell(idx("carpet"), False)
    wall = cell(idx("wall"), True)
    wall_b = cell(idx("wall_b"), True)
    window = cell(idx("window"), True)
    banner = cell(idx("banner"), True)
    pillar = cell(idx("pillar"), True)
    torch = cell(idx("torch"), True)
    rows = [[floor for _ in range(w)] for _ in range(h)]
    for y in range(h):
        for x in range(w):
            # Large stone slabs, four tiles to a block, so the floor is not a one-tile grid.
            if (x // 2 + y // 2) % 3 == 0:
                rows[y][x] = floor_b
            elif (x // 2 + y // 2) % 3 == 1:
                rows[y][x] = floor_c
    for y in range(h):
        rows[y][0] = wall if y % 2 == 0 else wall_b
        rows[y][w - 1] = wall_b if y % 2 == 0 else wall
    for x in range(w):
        rows[0][x] = window if x in (4, 8, 13, 17) else (wall if x % 2 == 0 else wall_b)
        rows[h - 1][x] = wall if x % 2 else wall_b
    # The player arrives at (18, 6), so the east wall is what fills the right
    # of that view. Put windows and a banner on it.
    for y in (3, 6, 9):
        rows[y][w - 1] = window
    rows[5][w - 1] = banner
    rows[4][15] = pillar
    rows[8][15] = pillar
    # Throne dais and the carpet runner.
    for x in range(8, 14):
        rows[1][x] = wood
    for y in range(2, 13):
        rows[y][10] = carpet
        rows[y][11] = carpet
        rows[y][12] = carpet
    # The arrival tile is (18, 6). A runner this far east is inside that view.
    for y in range(4, 8):
        for x in (14, 15, 16):
            rows[y][x] = carpet
    # Banners on the side walls, pillars inset so the aisle stays open.
    for x in (2, 5, 16, 19):
        rows[2][x] = banner
    for x, y in ((4, 4), (4, 8), (17, 4), (17, 8)):
        rows[y][x] = pillar
    for x, y in ((3, 6), (18, 6), (6, 11), (15, 11)):
        rows[y][x] = torch
    # The script walks (18,6) up, then left along y=5 to x=10, then up to (10,3).
    for x, y in [(18, 6), (18, 5)] + [(x, 5) for x in range(10, 19)] + [(10, 4), (10, 3), (10, 2)]:
        rows[y][x] = carpet if x in (10, 11, 12, 14, 15, 16) else floor
    return rows, wall


def paint_town(cat):
    w, h = 28, 20
    idx = cat.index

    def C(name, solid=False):
        return cell(idx(name), solid)

    grass, grass2 = C("grass"), C("grass2")
    rows = [[grass2 if (x * 3 + y * 5) % 7 == 0 else grass for x in range(w)] for y in range(h)]
    # Cliff along the west and south, trees along the north and east.
    for y in range(h):
        rows[y][0] = C("cliff", True)
    for x in range(w):
        rows[h - 1][x] = C("cliff", True)
        if x not in (11, 12):
            rows[0][x] = C("pine" if x % 2 == 0 else "tree", True)
    for y in range(1, h - 1):
        rows[y][w - 1] = C("tree" if y % 2 else "pine", True)

    def house(x, y):
        for i, name in enumerate(("roof_l", "roof_m", "roof_m", "roof_r")):
            rows[y][x + i] = C(name, True)
        rows[y + 1][x] = C("wall_shadow", True)
        rows[y + 1][x + 1] = C("window", True)
        rows[y + 1][x + 2] = C("wall_b", True)
        rows[y + 1][x + 3] = C("window", True)
        rows[y + 2][x] = C("wall", True)
        rows[y + 2][x + 1] = C("door", False)
        rows[y + 2][x + 2] = C("wall", True)
        rows[y + 2][x + 3] = C("wall_b", True)

    house(2, 3)
    house(18, 3)
    house(16, 15)
    # A cottage whose roof sits in the arrival view. The player lands at (12, 13).
    house(4, 9)

    # A two-tile dirt road. Edges pick up grass so it is not a hard stripe.
    road = {(x, y) for y in range(8, 16) for x in (11, 12)}
    road |= {(x, y) for x in range(4, 25) for y in (13, 14)}
    road |= {(8, y) for y in range(11, 14)}
    road |= {(18, 13)}
    for x, y in road:
        north = (x, y - 1) not in road
        south = (x, y + 1) not in road
        west = (x - 1, y) not in road
        east = (x + 1, y) not in road
        name = "path"
        if north and not south:
            name = "path_n"
        elif south and not north:
            name = "path_s"
        elif west and not east:
            name = "path_w"
        elif east and not west:
            name = "path_e"
        rows[y][x] = C(name, False)

    for x, y in (
        (5, 8), (6, 8), (19, 10), (20, 10), (21, 11), (9, 16), (10, 16),
        (9, 12), (14, 12), (15, 12), (13, 15), (8, 15),
    ):
        if rows[y][x] not in (grass, grass2):
            continue
        rows[y][x] = C("flowers" if (x + y) % 2 == 0 else "flowers_b", False)
    # A pond in the upper right of the arrival view, and a fence just south of the road.
    for y in (10, 11):
        for x in (16, 17):
            rows[y][x] = C("water", True)
    for x in (6, 7, 8, 9):
        rows[15][x] = C("fence", True)
    # Fenced garden in the south-west, with a gate on the road side.
    for x in range(3, 9):
        rows[16][x] = C("fence", True)
        rows[18][x] = C("fence", True)
    for y in (16, 17, 18):
        rows[y][3] = C("fence", True)
        rows[y][8] = C("fence", True)
    rows[17][4] = C("flowers", False)
    rows[17][5] = C("flowers_b", False)
    rows[17][6] = C("well", True)
    rows[16][6] = C("path", False)  # gate
    # Pond with a grass bank on its west side.
    for y in range(5, 8):
        for x in range(22, 26):
            rows[y][x] = C("water", True)
    for y in range(5, 8):
        rows[y][21] = C("bush", True)
    trees = {
        (4, 8): "pine",
        (7, 2): "tree",
        (10, 2): "bush",
        (15, 2): "tree",
        (15, 7): "pine",
        (21, 12): "tree",
        (9, 17): "pine",
        (14, 17): "bush",
        (24, 14): "pine",
        (25, 10): "tree",
        (2, 10): "bush",
        (26, 16): "tree",
    }
    for (x, y), name in trees.items():
        if rows[y][x] in (grass, grass2) or True:
            # Don't cover the road, doors, or the gate.
            if (x, y) in road or (x, y) in ((6, 16), (3, 5), (19, 5), (17, 17)):
                continue
            rows[y][x] = C(name, True)
    # Signs and the people stand on open ground.
    for x, y in ((8, 11), (10, 12), (11, 12), (12, 8), (12, 9), (15, 13), (5, 13), (18, 13)):
        if (x, y) not in road:
            rows[y][x] = C("path", False)
    rows[15][13] = C("sign", True)
    rows[5][12] = C("sign", True)
    return rows, C("grass")


def point_layouts():
    path = ENGINE / "data/layouts/layouts.json"
    data = json.loads(path.read_text())
    wanted = {
        "LAYOUT_SUMMONING_HALL": "gTileset_SigilHall",
        "LAYOUT_THISTLEBROOK": "gTileset_SigilTown",
    }
    for layout in data["layouts"]:
        if layout["id"] in wanted:
            layout["secondary_tileset"] = wanted[layout["id"]]
    path.write_text(json.dumps(data, indent=2) + "\n")


def prepare_blank_primary():
    """Keep the partner primary empty so town tiles are not reused from it."""
    src = ENGINE / "data/tilesets/primary/sigil_blank/porytiles_src"
    src.mkdir(parents=True, exist_ok=True)
    empty = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for name in ("bottom.png", "middle.png", "top.png"):
        empty.save(src / name)
    (src / "attributes.csv").write_text("id,behavior\n")
    anim = src / "anim"
    if anim.exists():
        shutil.rmtree(anim)


def main():
    prepare_blank_primary()
    compile_primary("gTileset_SigilBlank")
    hall = build_hall()
    town = build_town()
    hall_dir = ENGINE / "data/tilesets/secondary/sigil_hall"
    town_dir = ENGINE / "data/tilesets/secondary/sigil_town"
    hall.write(hall_dir)
    town.write(town_dir)
    print("hall metatiles", hall.names)
    print("town metatiles", town.names)
    compile_tileset("gTileset_SigilHall")
    compile_tileset("gTileset_SigilTown")
    force_secondary_palettes(hall_dir / "porytiles_bin/metatiles.bin")
    force_secondary_palettes(town_dir / "porytiles_bin/metatiles.bin")
    ensure_gbapal(hall_dir)
    ensure_gbapal(town_dir)
    ensure_gbapal(ENGINE / "data/tilesets/primary/sigil_blank")
    hall_rows, hall_border = paint_hall(hall)
    town_rows, town_border = paint_town(town)
    write_bin(ENGINE / "data/layouts/SummoningHall/map.bin", hall_rows, hall_border)
    write_bin(ENGINE / "data/layouts/Thistlebrook/map.bin", town_rows, town_border)
    point_layouts()
    # Full-map previews composited from the source layers, for the before/after set.
    for cat, rows, dest in (
        (hall, hall_rows, ROOT / "docs/screenshots/hall_after.png"),
        (town, town_rows, ROOT / "docs/screenshots/town_after.png"),
    ):
        render_map(cat, rows, dest)
    print("porytiles layers written")


def render_map(cat, rows, dest):
    h, w = len(rows), len(rows[0])
    img = Image.new("RGBA", (w * 16, h * 16), (0, 0, 0, 255))
    for y, row in enumerate(rows):
        for x, value in enumerate(row):
            meta = value & 0x3FF
            if meta >= 0x200:
                meta -= 0x200
            if meta >= len(cat.names):
                continue
            base = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
            for layer in (cat.bottom[meta], cat.middle[meta], cat.top[meta]):
                base.alpha_composite(layer)
            img.paste(base, (x * 16, y * 16), base)
    img.save(dest)
    print("preview", dest, img.size)


if __name__ == "__main__":
    main()
