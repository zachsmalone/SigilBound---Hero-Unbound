# Sigilbound: Isekai Hero — Prologue

A playable Game Boy Advance prologue for an original monster-bonding story. The engine is [pokeemerald-expansion](https://github.com/rh-hideout/pokeemerald-expansion) at commit `0c7181b2620105133e6ff6f3520ff59c23466f20`, vendored in `engine/`. The ROM is original writing and placeholder art on top of that engine. It does not show a Pokémon title, the Game Freak intro, or Pokémon menu names during the prologue.

## Build

```bash
./build.sh
```

Needs `gcc-arm-none-eabi`, `libnewlib-arm-none-eabi`, `libpng`, and Python 3. On Ubuntu:

```bash
sudo apt install build-essential gcc-arm-none-eabi libnewlib-arm-none-eabi libpng-dev python3
```

The ROM is written to `release/sigilbound-prologue.gba`. It is 16 MiB. The linker reports 15,591,880 bytes used. Generations 4–9, Megas, Gigantamax, Terastal forms, fusions, and regional forms are left out of this prologue build. Generations 1–3 stay, because the engine still references them. A manual GitHub Actions workflow (`.github/workflows/build-prologue.yml`) rebuilds the ROM on demand so routine pushes do not spend CI minutes.

Regenerate the placeholder sprites, tiles, and map bins with:

```bash
python3 tools/gen_sigilbound_assets.py
```

## Play it in Delta

1. Copy `release/sigilbound-prologue.gba` onto the phone (AirDrop, Files, or a cloud drive).
2. In Delta, tap `+`, choose `Games`, and import the `.gba` file.
3. The core is mGBA. Press Start on the title, then New Game.

The clock is the in-game timer (`OW_USE_FAKE_RTC`). The cartridge real-time clock is never read, so Delta's clock does not affect the prologue. There is no day/night tint. Shinies are disabled.

## What the prologue plays

Title, New Game, a rainy walk, Haru or Mina (either name can be edited, 7 letters), the Summoning Hall, the orb reading 000, the Great Sage, the king's exile, Mira's roll, Corporal Hask's cart, and a walkable Thistlebrook plaza. Control is handed to the player there. Talk to Warden Hollis and read the well sign. Save from the Start menu.

## What is original

The hall, the night street, and Thistlebrook are original tiles: marble with grout, a red-and-gold carpet, pillars, banners, braziers, a throne, wet cobbles, and cottages. The cast, the orb, and the title picture are original sprites. Naming is before the walk, so Haru and Mina are on screen from the first step. The text-frame colors are navy and gold instead of the green engine frame, and the Start menu background is night blue. The 000 moment flashes the screen gold. The Sage fades the hall music with a real stop (`FadeOutBGM`, not a pause) and tints the picture gold, so the warp afterward is not stuck.

## What is still a stand-in

The music is still the engine's: Petalburg Woods, Hall of Fame, Route 101, and Littleroot. A new score was not added. Menu clicks, text blips, the rain loop, puddle steps, doors, and warps are the engine's sounds, which are already the Ruby/Sapphire set. The bag, party, summary, options, and save screens keep that game's layout and pick up the new frame colors. The naming keyboard is still the engine screen on a darker field, not an animated gold-mote scene. Bike, surf, and battle sprites are unchanged because this prologue does not show them.
