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

Thistlebrook is a small town: houses with roofs, windows, doors and shadows, a stone path, flowers, tall grass, a fence, a well, a sign, a ledge, and a pond. The street is wet cobble between storefronts with awnings and lit windows. The hall is marble, a red and gold carpet, a dais, a throne, pillars, banners, benches, statues, and braziers. Flowers, the pond, and the brazier flames animate. The title picture has a wordmark, a sigil, and a blinking Press Start line. The title, hall, town, and rainy-street songs are original MIDI, converted with mid2agb and played on the engine's piano and pulse voices. The orb chime, the 000 toll, and the Sage shimmer are original short stings. The 000 moment spins three digit sprites, and the Sage spawns gold motes.

## What is still a stand-in

The bag, party, summary, options, and save screens still use the engine's layout. They pick up the parchment and gold window frame, and the New Game screen sits on a night field, but those screens were not redrawn as new layouts. The naming keyboard is still the engine screen, on a black field with the same gold motes. Menu clicks, text blips, rain, doors, and warps are the engine's effects. The character sprites are original and have a walk cycle, and they are still simpler than a hand-drawn Ruby or Sapphire sheet. Bike, surf, and battle sprites are unchanged because this prologue does not show them.
