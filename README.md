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

The ROM is written to `release/sigilbound-prologue.gba`. A manual GitHub Actions workflow (`.github/workflows/build-prologue.yml`) rebuilds it on demand so routine pushes do not spend CI minutes.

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

## Stand-in music

| Moment | Track |
| --- | --- |
| Earth street | Petalburg Woods |
| Summoning Hall and title mood | Hall of Fame, then silence and the stock door chime for the Sage |
| Exile cart | Route 101 |
| Thistlebrook | Littleroot Town |

No original music is in this build. Sound effects for the circle, the spinning digits, and the Sage's chime are stock engine effects.

## Stand-in graphics

Original placeholder sheets replace the player, the hall cast, Hollis, the orb, and the prologue tileset (`unused_1`, repurposed). These engine graphics are still the ones you would see if a later system used them, and they were not redrawn:

- Bike, surf, fish, and field-move player frames
- Every tileset other than the prologue set, including the primary `general` tileset (it is loaded, but the prologue maps only draw the new secondary tiles)
- Battle sprites, bags, and the naming-screen keyboard
- The Start-menu window frame

The king is the only overworld sprite with the shadow disabled.
