"""Rebuild prologue visuals from licensed fantasy tiles.

Surt's town tiles are CC0. DawnLike is CC-BY 4.0 (DragonDePlatino,
palette by DawnBringer). See CREDITS.md. Pokémon rips were not used.
"""

import struct
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine"
SRC = ROOT / "assets/licensed"

# Surt sheet is 10 columns by 3 rows of 16x16.
S_GRASS, S_GRASS2 = 10, 11
S_WALL, S_WALL2, S_WINDOW, S_DOOR = 3, 5, 4, 2
S_ROOF_L, S_ROOF_M, S_ROOF_R = 20, 21, 25
S_TREE, S_PINE, S_BUSH = 17, 16, 18
S_WELL, S_FENCE, S_WATER = 15, 14, 19
S_STONE = 6


def gba_pal_from_image(im):
    pal = im.getpalette() or []
    colors = []
    for i in range(16):
        if i * 3 + 2 < len(pal):
            colors.append((pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2]))
        else:
            colors.append((0, 0, 0))
    return colors


def save_pal(path, colors):
    lines = ["JASC-PAL", "0100", "16"]
    for r, g, b in colors[:16]:
        lines.append(f"{r} {g} {b}")
    path.write_text("\n".join(lines) + "\n")


def darken(colors, factor=0.42, blue=18):
    out = []
    for i, (r, g, b) in enumerate(colors):
        if i == 0:
            out.append((8, 10, 22))
            continue
        out.append((min(255, int(r * factor)), min(255, int(g * factor)), min(255, int(b * factor) + blue)))
    return out


def slice_indexed(im, cols):
    tiles = []
    rows = im.height // 16
    for r in range(rows):
        for c in range(cols):
            tiles.append(im.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16)))
    return tiles


def quantize_to_palette(im, colors):
    """Map an RGBA tile onto the nearest of 16 colors. Index 0 stays empty."""
    im = im.convert("RGBA")
    out = Image.new("P", im.size)
    pal = []
    for r, g, b in colors:
        pal.extend((r, g, b))
    pal.extend([0, 0, 0] * (256 - len(colors)))
    out.putpalette(pal)
    src = im.load()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = src[x, y]
            if a < 128:
                dst[x, y] = 0
                continue
            best, bestd = 1, 1e9
            for i, (cr, cg, cb) in enumerate(colors[1:], start=1):
                d = (r - cr) ** 2 + (g - cg) ** 2 + (b - cb) ** 2
                if d < bestd:
                    best, bestd = i, d
            dst[x, y] = best
    return out


def blit_tile(sheet, tile, index):
    px, sp = sheet.load(), tile.load()
    dx, dy = (index % 16) * 8, (index // 16) * 8
    # A 16x16 indexed tile becomes four 8x8 tiles stored left-to-right, top-to-bottom.
    for sub in range(4):
        sx, sy = (sub % 2) * 8, (sub // 2) * 8
        tid = index * 4 + sub
        ox, oy = (tid % 16) * 8, (tid // 16) * 8
        for y in range(8):
            for x in range(8):
                px[ox + x, oy + y] = sp[sx + x, sy + y]


def pack_meta(meta, attr, index, pal, behavior=0):
    words = []
    for sub in range(4):
        words.append(((index * 4 + sub) + 512) | (pal << 12))
    words += [0, 0, 0, 0]
    struct.pack_into("<8H", meta, index * 16, *words)
    struct.pack_into("<H", attr, index * 2, behavior)


def build():
    SRC.mkdir(parents=True, exist_ok=True)
    surt_src = Image.open("/tmp/artsrc/town_tiles.png")
    floor = Image.open("/tmp/artsrc/dawnlike/Objects/Floor.png")
    wall = Image.open("/tmp/artsrc/dawnlike/Objects/Wall.png")
    decor = Image.open("/tmp/artsrc/dawnlike/Objects/Decor0.png")
    players = Image.open("/tmp/artsrc/dawnlike/Characters/Player0.png").convert("RGBA")
    for name, im in (
        ("surt_town_tiles.png", surt_src),
        ("dawnlike_floor.png", floor),
        ("dawnlike_wall.png", wall),
        ("dawnlike_decor.png", decor),
        ("dawnlike_player0.png", players),
    ):
        im.save(SRC / name)

    surt_colors = gba_pal_from_image(surt_src)
    hall_colors = gba_pal_from_image(floor)
    night_colors = darken(surt_colors)

    surt_tiles = slice_indexed(surt_src, 10)
    # DawnLike tiles, remapped onto the floor sheet's own 16-color palette.
    def grab(im, c, r):
        return quantize_to_palette(im.crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16)), hall_colors)

    hall_floor = grab(floor, 1, 4)
    hall_floor2 = grab(floor, 4, 7)  # wood
    hall_wall = grab(wall, 0, 3)
    hall_rug = grab(decor, 0, 15)
    hall_torch = grab(decor, 6, 9)
    hall_door = grab(decor, 4, 11) if decor.height > 11 * 16 else hall_wall

    # Metatile order. Town tiles use palette 8, street uses 7 with the same pixels,
    # hall tiles use palette 6.
    order = []
    pixels = []

    def add(tile, name):
        order.append(name)
        pixels.append(tile)
        return len(order) - 1

    idx = {}
    for i, tile in enumerate(surt_tiles):
        idx[f"s{i}"] = add(tile, f"s{i}")
    idx["floor"] = add(hall_floor, "floor")
    idx["wood"] = add(hall_floor2, "wood")
    idx["hwall"] = add(hall_wall, "hwall")
    idx["rug"] = add(hall_rug, "rug")
    idx["torch"] = add(hall_torch, "torch")
    idx["hdoor"] = add(hall_door, "hdoor")

    folder = ENGINE / "data/tilesets/secondary/unused_1"
    sheet = Image.new("P", (128, 128))
    dummy = []
    for r, g, b in surt_colors:
        dummy.extend((r, g, b))
    dummy.extend([0, 0, 0] * 240)
    sheet.putpalette(dummy)
    for i, tile in enumerate(pixels):
        blit_tile(sheet, tile, i)
    sheet.save(folder / "tiles.png")

    for n in range(16):
        save_pal(folder / f"palettes/{n:02d}.pal", surt_colors)
    save_pal(folder / "palettes/06.pal", hall_colors)
    save_pal(folder / "palettes/07.pal", night_colors)
    save_pal(folder / "palettes/08.pal", surt_colors)

    # Palette nibble: 6 hall, 7 street (night surt), 8 town (surt).
    hall_names = {"floor", "wood", "hwall", "rug", "torch", "hdoor"}
    meta = bytearray(512 * 16)
    attr = bytearray(512 * 2)
    for i, name in enumerate(order):
        pal = 6 if name in hall_names else 8
        pack_meta(meta, attr, i, pal, 0)
        # Street copies of the surt tiles sit in the upper half of the metatile table
        # so a map can request the night palette without a second pixel sheet.
        if name not in hall_names:
            pack_meta(meta, attr, i + 64, 7, 0)
    (folder / "metatiles.bin").write_bytes(meta)
    (folder / "metatile_attributes.bin").write_bytes(attr)

    solid = {S_WALL, S_WALL2, S_WINDOW, S_DOOR, S_ROOF_L, S_ROOF_M, S_ROOF_R, S_TREE, S_PINE, S_BUSH, S_WELL, S_FENCE, S_WATER}
    # extra roof tiles in the sheet are solid too
    for i in range(20, 30):
        solid.add(i)

    def cell(surt_index, night=False, force_solid=None):
        base = surt_index + (64 if night else 0)
        solid_bit = surt_index in solid if force_solid is None else force_solid
        coll = 3 if solid_bit else 0
        return (0x200 + base) | (coll << 10) | (3 << 12)

    def hcell(name, solid_tile=False):
        coll = 3 if solid_tile else 0
        return (0x200 + idx[name]) | (coll << 10) | (3 << 12)

    def write_bin(path, rows, border):
        h, w = len(rows), len(rows[0])
        data = bytearray()
        for row in rows:
            for value in row:
                data += struct.pack("<H", value)
        path.write_bytes(data)
        path.with_name("border.bin").write_bytes(struct.pack("<4H", *([border] * 4)))
        return w, h

    def town():
        w, h = 28, 20
        g = cell(S_GRASS)
        g2 = cell(S_GRASS2)
        rows = [[g2 if (x + y) % 4 == 0 else g for x in range(w)] for y in range(h)]
        def stamp_house(x, y):
            roofs = [S_ROOF_L, S_ROOF_M, S_ROOF_M, S_ROOF_R]
            for i, t in enumerate(roofs):
                rows[y][x + i] = cell(t)
            rows[y + 1][x] = cell(S_WALL)
            rows[y + 1][x + 1] = cell(S_WINDOW)
            rows[y + 1][x + 2] = cell(S_WALL2)
            rows[y + 1][x + 3] = cell(S_WINDOW)
            rows[y + 2][x] = cell(S_WALL)
            rows[y + 2][x + 1] = cell(S_DOOR)
            rows[y + 2][x + 2] = cell(S_WALL)
            rows[y + 2][x + 3] = cell(S_WALL2)
        stamp_house(3, 8)
        stamp_house(16, 8)
        stamp_house(18, 15)
        path = cell(S_STONE, force_solid=False)
        for y in range(8, 17):
            rows[y][12] = path
        for x in range(4, 24):
            rows[13][x] = path
        for x in range(8, 13):
            rows[11][x] = path
        rows[12][8] = path
        rows[10][8] = path
        for x, y in ((11, 12), (13, 12), (11, 14), (13, 14), (7, 13)):
            rows[y][x] = cell(S_BUSH, force_solid=False)
        rows[16][6] = cell(S_WELL)
        rows[15][6] = cell(S_FENCE)
        rows[14][5] = cell(S_TREE)
        rows[9][15] = cell(S_PINE)
        for y in range(14, 17):
            for x in range(21, 25):
                rows[y][x] = cell(S_WATER)
        for x, y in ((12, 13), (8, 11), (8, 12), (12, 12), (12, 11)):
            rows[y][x] = path
        return rows

    def street():
        w, h = 20, 12
        road = cell(S_STONE, night=True, force_solid=False)
        wall = cell(S_WALL, night=True)
        win = cell(S_WINDOW, night=True)
        door = cell(S_DOOR, night=True)
        roof = cell(S_ROOF_M, night=True)
        rows = [[road for _ in range(w)] for _ in range(h)]
        for x in range(w):
            rows[0][x] = roof
            rows[1][x] = win if x % 3 == 0 else wall
            rows[2][x] = door if x % 5 == 2 else wall
            rows[8][x] = roof
            rows[9][x] = win if x % 4 == 1 else wall
            rows[10][x] = door if x % 5 == 1 else wall
            rows[11][x] = wall
        for x in range(0, 9):
            rows[5][x] = road
        rows[6][8] = road
        return rows

    def hall():
        w, h = 22, 14
        floor_c = hcell("floor")
        wall_c = hcell("hwall", True)
        rug = hcell("rug")
        wood = hcell("wood")
        torch = hcell("torch", True)
        door = hcell("hdoor", True)
        rows = [[floor_c for _ in range(w)] for _ in range(h)]
        for y in range(h):
            rows[y][0] = wall_c
            rows[y][w - 1] = wall_c
        for x in range(w):
            rows[0][x] = wall_c
            rows[h - 1][x] = wall_c
        for x in range(8, 14):
            rows[1][x] = wood
            rows[2][x] = wood
        for y in range(3, 13):
            rows[y][10] = rug
            rows[y][11] = rug
        rows[4][2] = torch
        rows[4][19] = torch
        rows[8][4] = torch
        rows[8][17] = torch
        rows[12][10] = door
        rows[12][11] = door
        # Keep the walk from (18,6) to (10,3) open.
        for x, y in [(18, 6), (18, 5)] + [(x, 5) for x in range(10, 19)] + [(10, 4), (10, 3)]:
            rows[y][x] = rug if x in (10, 11) else floor_c
        return rows

    def exile():
        g = cell(S_GRASS)
        path = cell(S_STONE, force_solid=False)
        rows = [[g for _ in range(16)] for _ in range(8)]
        for x in range(16):
            rows[0][x] = cell(S_TREE)
            rows[1][x] = cell(S_PINE) if x % 2 == 0 else cell(S_BUSH)
            rows[3][x] = path
            rows[4][x] = path
            rows[7][x] = cell(S_TREE)
        return rows

    maps = {
        "EarthStreet": (street(), cell(S_WALL, night=True)),
        "SummoningHall": (hall(), hcell("hwall", True)),
        "ExileRoad": (exile(), cell(S_GRASS)),
        "Thistlebrook": (town(), cell(S_GRASS)),
    }
    for name, (rows, border) in maps.items():
        write_bin(ENGINE / f"data/layouts/{name}/map.bin", rows, border)

    write_title(surt_src, players)
    print("licensed tiles", len(order), "rug", idx["rug"])
    import lpc_cast
    lpc_cast.build()


def write_sprites(players, fallback_colors):
    # (col, row) on the 8-wide Player0 sheet. One frame; the step frames nudge it.
    cast = {
        "haru": (4, 0),
        "mina": (0, 2),
        "king": (6, 4),
        "aurine": (1, 2),
        "morvane": (3, 1),
        "kaito": (2, 0),
        "darius": (5, 0),
        "yuna": (7, 2),
        "mira": (1, 4),
        "hask": (2, 4),
        "guard": (3, 4),
        "hollis": (4, 2),
        "court": (5, 2),
    }
    sheets = {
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
    pals = {
        "haru": "graphics/object_events/palettes/brendan.pal",
        "mina": "graphics/object_events/palettes/may.pal",
        "king": "graphics/object_events/palettes/npc_4.pal",
        "aurine": "graphics/object_events/palettes/npc_1.pal",
        "morvane": "graphics/object_events/palettes/npc_3.pal",
        "kaito": "graphics/object_events/palettes/npc_3.pal",
        "darius": "graphics/object_events/palettes/npc_2.pal",
        "yuna": "graphics/object_events/palettes/npc_3.pal",
        "mira": "graphics/object_events/palettes/npc_3.pal",
        "hask": "graphics/object_events/palettes/npc_1.pal",
        "guard": "graphics/object_events/palettes/npc_1.pal",
        "hollis": "graphics/object_events/palettes/npc_3.pal",
        "court": "graphics/object_events/palettes/npc_3.pal",
    }
    # Several NPCs share npc_3. Quantize them onto one shared 16-color palette
    # built from the first sprite, then map the others onto it.
    shared = None
    for kind, (col, row) in cast.items():
        tile = players.crop((col * 16, row * 16, col * 16 + 16, row * 16 + 16))
        colors = fallback_colors
        indexed = quantize_to_palette(tile, colors)
        sheet = Image.new("P", (144, 32))
        pal = []
        for r, g, b in colors:
            pal.extend((r, g, b))
        pal.extend([0, 0, 0] * 240)
        sheet.putpalette(pal)
        sp, dp = indexed.load(), sheet.load()
        for frame, nudge in enumerate((0, 0, 0, -1, 1, -1, 1, -1, 1)):
            for y in range(16):
                for x in range(16):
                    xx = x + nudge
                    if 0 <= xx < 16:
                        dp[frame * 16 + xx, 16 + y] = sp[x, y]
        sheet.save(ENGINE / sheets[kind])
        save_pal(ENGINE / pals[kind], colors)
        # Reflections reuse the same palette file in several cases.
        ref = pals[kind].replace(".pal", "_reflection.pal")
        if (ENGINE / ref).exists() or kind in ("haru", "mina"):
            save_pal(ENGINE / ref, colors)


def palette_from_rgba(im):
    colors = [(0, 0, 0)]
    seen = {}
    for r, g, b, a in im.convert("RGBA").getdata():
        if a < 128:
            continue
        key = (r, g, b)
        seen[key] = seen.get(key, 0) + 1
    for key, _ in sorted(seen.items(), key=lambda kv: -kv[1])[:15]:
        colors.append(key)
    while len(colors) < 16:
        colors.append((0, 0, 0))
    return colors


def write_title(surt, players):
    w, h = 240, 160
    canvas = Image.new("RGBA", (w, h), (12, 10, 28, 255))
    # A cottage and trees from the CC0 town sheet, and a licensed hero.
    tiles = slice_indexed(surt.convert("RGBA"), 10)
    def paste(tile, x, y, scale=2):
        t = tile.resize((tile.width * scale, tile.height * scale), Image.NEAREST)
        canvas.paste(t, (x, y), t)
    paste(tiles[20], 36, 48)
    paste(tiles[21], 68, 48)
    paste(tiles[25], 100, 48)
    paste(tiles[3], 36, 80)
    paste(tiles[2], 68, 80)
    paste(tiles[4], 100, 80)
    paste(tiles[17], 150, 64)
    paste(tiles[16], 182, 72)
    hero = players.crop((4 * 16, 0, 5 * 16, 16)).resize((32, 32), Image.NEAREST)
    canvas.paste(hero, (78, 78), hero)
    q = canvas.convert("RGB").quantize(64, method=Image.MEDIANCUT)
    pal = q.getpalette()[: 64 * 3]
    colors = [(pal[i], pal[i + 1], pal[i + 2]) for i in range(0, len(pal), 3)]
    while len(colors) < 256:
        colors.append((0, 0, 0))
    # Force the wordmark colors into unused slots.
    colors[1] = (232, 196, 96)
    colors[14] = (232, 196, 96)
    header_img = q.copy()
    header_img.putpalette(sum((list(c) for c in colors), []))
    draw_px = header_img.load()
    # Block wordmark, palette index 1.
    text = "SIGILBOUND"
    glyph = {
        "S": ("01110", "10000", "01110", "00001", "01110"),
        "I": ("111", "010", "010", "010", "111"),
        "G": ("0111", "1000", "1011", "1001", "0111"),
        "L": ("100", "100", "100", "100", "111"),
        "B": ("110", "101", "110", "101", "110"),
        "O": ("010", "101", "101", "101", "010"),
        "U": ("101", "101", "101", "101", "010"),
        "N": ("1001", "1101", "1011", "1001", "1001"),
        "D": ("110", "101", "101", "101", "110"),
    }
    x0 = 28
    for ch in text:
        g = glyph[ch]
        for yy, row in enumerate(g):
            for xx, bit in enumerate(row):
                if bit == "1":
                    for dy in range(2):
                        for dx in range(2):
                            draw_px[x0 + xx * 2 + dx, 18 + yy * 2 + dy] = 1
        x0 += (len(g[0]) + 1) * 2
    for xx in range(64, 176):
        draw_px[xx, 146] = 14
        if xx % 8 < 5:
            draw_px[xx, 148] = 14
    data = header_img.tobytes()
    words = []
    for r, g, b in colors:
        words.append((b >> 3) << 10 | (g >> 3) << 5 | (r >> 3))
    def fmt(buf):
        nums = [str(b) for b in buf]
        return ",\n".join(", ".join(nums[i:i + 24]) for i in range(0, len(nums), 24)) + ","
    (ENGINE / "src/data/sigilbound_title.h").write_text(
        "\n".join([
            "#ifndef SIGILBOUND_TITLE_H",
            "#define SIGILBOUND_TITLE_H",
            "static const u8 sSigilboundTitleBmp[] __attribute__((aligned(4))) = {",
            fmt(data),
            "};",
            "static const u16 sSigilboundTitlePal[] __attribute__((aligned(4))) = {",
            ", ".join(f"0x{wrd:04X}" for wrd in words) + ",",
            "};",
            "#endif",
            "",
        ])
    )


if __name__ == "__main__":
    build()
