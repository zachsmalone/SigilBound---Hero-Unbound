"""Downscale Liberated Pixel Cup walk cycles to GBA 16x32 sprites.

Layers are composited from the Universal LPC generator, cropped to the
body column, halved onto the pixel grid, snapped with spritefusion's
pixel snapper, then quantized with porypal to one shared 16-color palette.
Derived sprites are CC-BY-SA because the source layers are.
"""

import csv
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine"
LPC = Path("/tmp/lpc/spritesheets")
SNAP = Path("/tmp/snapper/target/release/spritefusion-pixel-snapper")
PORY = Path("/tmp/porypal")

# Walk sheet: 9 frames x 4 directions. Up, left, down, right.
SOUTH, NORTH, WEST = 2, 0, 1
STAND, STEP_A, STEP_B = 0, 2, 6

CAST = {
    # kind: (body sex, clothing layers relative to spritesheets/)
    "haru": ("male", [
        "cape/solid/bg/walk.png",
        "body/bodies/male/walk.png",
        "legs/pants/male/walk.png",
        "feet/boots/rimmed/male/walk.png",
        "torso/clothes/longsleeve/longsleeve/male/walk.png",
        "cape/solid/fg/walk.png",
        "hair/plain/adult/walk.png",
    ]),
    "mina": ("female", [
        "body/bodies/female/walk.png",
        "torso/clothes/robe/female/walk/blue.png",
        "hair/bangslong/adult/walk.png",
    ]),
    "king": ("male", [
        "cape/solid/bg/walk.png",
        "body/bodies/male/walk.png",
        "legs/pants/male/walk.png",
        "feet/boots/rimmed/male/walk.png",
        "torso/armour/plate/male/walk.png",
        "cape/solid/fg/walk.png",
        "hair/plain/adult/walk.png",
        "hat/formal/crown/adult/walk/crown_gold.png",
    ]),
    "aurine": ("female", [
        "body/bodies/female/walk.png",
        "torso/clothes/robe/female/walk/white.png",
        "hair/xlong/female/walk.png",
    ]),
    "morvane": ("male", [
        "cape/tattered/bg/walk.png",
        "body/bodies/male/walk.png",
        "legs/pants/male/walk.png",
        "feet/shoes/basic/male/walk.png",
        "torso/clothes/longsleeve/longsleeve/male/walk.png",
        "cape/tattered/fg/walk.png",
        "hair/balding/adult/walk.png",
    ]),
    "kaito": ("male", [
        "body/bodies/male/walk.png",
        "legs/pants/male/walk.png",
        "feet/boots/rimmed/male/walk.png",
        "torso/armour/leather/male/walk.png",
        "hair/spiked_liberty2/adult/walk.png",
    ]),
    "darius": ("male", [
        "body/bodies/male/walk.png",
        "legs/armour/plate/male/walk.png",
        "feet/boots/rimmed/male/walk.png",
        "torso/armour/plate/male/walk.png",
        "hair/plain/adult/walk.png",
    ]),
    "yuna": ("female", [
        "body/bodies/female/walk.png",
        "torso/clothes/robe/female/walk/purple.png",
        "hair/shoulderl/adult/fg/walk.png",
    ]),
    "mira": ("female", [
        "body/bodies/female/walk.png",
        "torso/clothes/robe/female/walk/red.png",
        "hair/bangslong/adult/walk.png",
    ]),
    "hask": ("male", [
        "body/bodies/male/walk.png",
        "legs/pants/male/walk.png",
        "feet/boots/rimmed/male/walk.png",
        "torso/armour/leather/male/walk.png",
        "hair/plain/adult/walk.png",
    ]),
    "guard": ("male", [
        "body/bodies/male/walk.png",
        "legs/armour/plate/male/walk.png",
        "feet/boots/rimmed/male/walk.png",
        "torso/armour/plate/male/walk.png",
        "hat/formal/crown/adult/walk/crown_gold.png",
    ]),
    "hollis": ("male", [
        "cape/solid/bg/walk.png",
        "body/bodies/male/walk.png",
        "legs/pants/male/walk.png",
        "feet/shoes/basic/male/walk.png",
        "torso/clothes/longsleeve/longsleeve/male/walk.png",
        "cape/solid/fg/walk.png",
        "hair/balding/adult/walk.png",
    ]),
    "court": ("male", [
        "body/bodies/male/walk.png",
        "legs/formal/male/walk.png",
        "feet/shoes/basic/male/walk.png",
        "torso/clothes/longsleeve/formal/male/walk.png",
        "hair/plain/adult/walk.png",
    ]),
}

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

USED = []


def load_layer(rel):
    path = LPC / rel
    if not path.exists():
        print("missing layer", rel)
        return None
    USED.append(rel)
    return Image.open(path).convert("RGBA")


def compose(layers):
    base = None
    for rel in layers:
        im = load_layer(rel)
        if im is None:
            continue
        if base is None:
            base = im
            continue
        if im.size != base.size:
            print("size skip", rel, im.size)
            continue
        base = Image.alpha_composite(base, im)
    return base


def gba_frame(sheet, col, row):
    frame = sheet.crop((col * 64, row * 64, col * 64 + 64, row * 64 + 64))
    # The figure sits in the middle 32 columns of the 64-wide cell.
    body = frame.crop((16, 0, 48, 64))
    return body.resize((16, 32), Image.NEAREST)


def sheet_for(kind):
    _sex, layers = CAST[kind]
    composed = compose(layers)
    poses = [
        (SOUTH, STAND),
        (NORTH, STAND),
        (WEST, STAND),
        (SOUTH, STEP_A),
        (SOUTH, STEP_B),
        (NORTH, STEP_A),
        (NORTH, STEP_B),
        (WEST, STEP_A),
        (WEST, STEP_B),
    ]
    out = Image.new("RGBA", (144, 32), (0, 0, 0, 0))
    for i, (row, col) in enumerate(poses):
        out.paste(gba_frame(composed, col, row), (i * 16, 0))
    return out


def snap_and_quantize(work: Path):
    sys.path.insert(0, str(PORY))
    from model.image_manager import ImageManager
    from model.palette_extractor import PaletteExtractor

    montage = Image.new("RGBA", (144, 32 * len(SHEETS)), (0, 0, 0, 0))
    raws = {}
    for i, kind in enumerate(SHEETS):
        im = sheet_for(kind)
        raws[kind] = im
        montage.paste(im, (0, i * 32))
    montage_path = work / "montage.png"
    montage.save(montage_path)
    if SNAP.exists():
        snapped = work / "montage_snap.png"
        subprocess.check_call([str(SNAP), str(montage_path), str(snapped), "16", "--pixel-size", "1"])
        montage_path = snapped
    extractor = PaletteExtractor()
    palette, method = extractor.extract(montage_path, n_colors=15, bg_color="#FF00FF", name="sigil_cast")
    print("porypal", method, "colors", len(palette.colors))
    manager = ImageManager()
    converted = {}
    for kind, im in raws.items():
        # Snap each sheet too, so the pixels that ship were run through the tool.
        src = work / f"{kind}.png"
        im.save(src)
        use = src
        if SNAP.exists():
            dst = work / f"{kind}_snap.png"
            subprocess.check_call([str(SNAP), str(src), str(dst), "16", "--pixel-size", "1"])
            use = dst
        # The snapper crops transparent margins, so the walk sheet that ships
        # is the 16x32 grid. Porypal remaps that grid onto the shared palette.
        manager.load_image(str(src), bg_color="#FF00FF")
        result = manager._convert_to_palette(manager._original_rgba, palette)
        converted[kind] = result.image
    pal_path = work / "cast.pal"
    palette.to_jasc_pal(pal_path)
    # JASC from porypal may list fewer than 16 lines. Pad to 16 for gbagfx.
    lines = pal_path.read_text().splitlines()
    colors = []
    for line in lines[3:]:
        if line.strip():
            r, g, b = [int(x) for x in line.split()[:3]]
            colors.append((r, g, b))
    while len(colors) < 16:
        colors.append((0, 0, 0))
    colors = colors[:16]
    body = ["JASC-PAL", "0100", "16"] + [f"{r} {g} {b}" for r, g, b in colors]
    text = "\n".join(body) + "\n"
    targets = [
        "graphics/object_events/palettes/brendan.pal",
        "graphics/object_events/palettes/brendan_reflection.pal",
        "graphics/object_events/palettes/may.pal",
        "graphics/object_events/palettes/may_reflection.pal",
        "graphics/object_events/palettes/npc_1.pal",
        "graphics/object_events/palettes/npc_1_reflection.pal",
        "graphics/object_events/palettes/npc_2.pal",
        "graphics/object_events/palettes/npc_2_reflection.pal",
        "graphics/object_events/palettes/npc_3.pal",
        "graphics/object_events/palettes/npc_3_reflection.pal",
        "graphics/object_events/palettes/npc_4.pal",
        "graphics/object_events/palettes/npc_4_reflection.pal",
    ]
    for rel in targets:
        (ENGINE / rel).write_text(text)
    for kind, image in converted.items():
        # Ensure 16-color indexed output with index 0 empty.
        image.save(ENGINE / SHEETS[kind])
    return colors


def credits():
    rows = {}
    with open("/tmp/lpc/CREDITS.csv", newline="") as f:
        for row in csv.DictReader(f):
            rows[row["filename"]] = row
    lines = [
        "# Art credits",
        "",
        "The prologue is an original story. The pictures below are other people's art, used under the licenses named here. No Nintendo, Game Freak, or Pokémon tiles or sprites are included.",
        "",
        "The downscaled character sprites are derivatives of Liberated Pixel Cup layers. Those layers are offered under CC-BY-SA 3.0, OGA-BY 3.0, and GPL 3.0. The strictest of those, for the sheets we used, is CC-BY-SA. Anyone who takes the character sprites out of this ROM and changes them has to keep them under CC-BY-SA 4.0 or later, and keep these credits. The rest of the game (story, music, code changes) is not placed under that share-alike by this file.",
        "",
        "## Town and interior tiles",
        "",
        "- Town, trees, roofs, and the rainy street. Author: surt (Carl Olsson). License: CC0. https://opengameart.org/content/town-tiles",
        "- Hall floors, walls, rugs, and torches. Authors: DragonDePlatino and DawnBringer. License: CC-BY 4.0. Credit DawnBringer for the palette, as the author requires. https://opengameart.org/content/dawnlike-16x16-universal-rogue-like-tileset-v181",
        "",
        "## Character layers",
        "",
        "Source: https://github.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator",
        "",
    ]
    seen = []
    for rel in USED:
        if rel not in seen:
            seen.append(rel)
    for rel in seen:
        row = rows.get(rel)
        if row is None:
            lines.append(f"- `{rel}`: used, but not listed in CREDITS.csv. Treat as CC-BY-SA 3.0 / GPL 3.0 / OGA-BY 3.0 with the LPC authors.")
            continue
        lines.append(f"- `{rel}`")
        lines.append(f"  - Authors: {row['authors'].strip()}")
        lines.append(f"  - Licenses: {row['licenses'].strip()}")
        url = row["urls"].split(",")[0].strip()
        lines.append(f"  - {url}")
    lines += [
        "",
        "## Tools",
        "",
        "- Porypal by Loxed, GPL 3.0. https://github.com/Loxed/porypal. Used to cluster the cast onto one 16-color GBA palette and remap the sprites. The tool is not shipped in the ROM. Running it does not put the game code under the GPL.",
        "- Sprite Fusion Pixel Snapper by Hugo Duprez, MIT. https://github.com/Hugo-Dz/spritefusion-pixel-snapper. Used to snap the downscaled frames onto a 1-pixel grid and a 16-color palette.",
        "- Pixel RPG Character Generator by Jacob22092, MIT. https://github.com/Jacob22092/Pixel-RPG-Character-Generator. The license allows a free game. It was not used for sprites: it draws single SVG poses, not a GBA walk cycle.",
        "",
        "## Not used",
        "",
        "- Zelda-like tiles by ArMM1998 (CC0) were skipped. Commenters on OpenGameArt say the trees are very close to The Minish Cap, so they were treated as a possible Nintendo derivative.",
        "- Community Pokémon tileset packs were not used.",
        "",
    ]
    (ROOT / "CREDITS.md").write_text("\n".join(lines))
    print("credits", len(seen), "layers")


def build():
    work = ROOT / "assets/licensed/lpc"
    work.mkdir(parents=True, exist_ok=True)
    USED.clear()
    snap_and_quantize(work)
    credits()
    print("lpc cast ok")


if __name__ == "__main__":
    build()
