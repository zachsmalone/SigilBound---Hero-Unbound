#define SIGIL_BEAST(id, name, hp, atk, def, spe, spa, spd, type, rate, yield, ability, color, cry, pic, learn, ipal, fw, fh, fy, bw, bh, by) \
    [SPECIES_##id] = \
    { \
        .baseHP = hp, .baseAttack = atk, .baseDefense = def, .baseSpeed = spe, \
        .baseSpAttack = spa, .baseSpDefense = spd, \
        .types = MON_TYPES(type), \
        .catchRate = rate, \
        .expYield = yield, \
        .genderRatio = PERCENT_FEMALE(50), \
        .eggCycles = 20, \
        .friendship = STANDARD_FRIENDSHIP, \
        .growthRate = GROWTH_MEDIUM_FAST, \
        .eggGroups = MON_EGG_GROUPS(EGG_GROUP_FIELD), \
        .abilities = { ability, ABILITY_NONE }, \
        .bodyColor = color, \
        .speciesName = _(name), \
        .cryId = cry, \
        .natDexNum = NATIONAL_DEX_NONE, \
        .categoryName = _("Beast"), \
        .height = 5, \
        .weight = 50, \
        .description = COMPOUND_STRING("A beast of Valdoria. The court\nnever wrote this one down."), \
        .frontPic = gMonFrontPic_##pic, \
        .frontPicSize = MON_COORDS_SIZE(fw, fh), \
        .frontPicYOffset = fy, \
        .frontAnimFrames = ANIM_FRAMES(ANIMCMD_FRAME(0, 20),), \
        .frontAnimId = ANIM_V_JUMPS_SMALL, \
        .backPic = gMonBackPic_##pic, \
        .backPicSize = MON_COORDS_SIZE(bw, bh), \
        .backPicYOffset = by, \
        .backAnimId = BACK_ANIM_CONCAVE_ARC_SMALL, \
        .palette = gMonPalette_##pic, \
        .shinyPalette = gMonShinyPalette_##pic, \
        .iconSprite = gMonIcon_##pic, \
        .iconPalIndex = ipal, \
        .levelUpLearnset = learn, \
        .teachableLearnset = sNoneTeachableLearnset, \
        .eggMoveLearnset = sNoneEggMoveLearnset, \
    },

    SIGIL_BEAST(EMBERKIT, "Emberkit", 39, 52, 43, 65, 60, 50, TYPE_FIRE, 45, 62, ABILITY_BLAZE, BODY_COLOR_RED, CRY_TORCHIC, Emberkit, sEmberkitLevelUpLearnset, 6, 64, 64, 4, 64, 64, 4)
    SIGIL_BEAST(TIDEPUP, "Tidepup", 50, 50, 50, 50, 50, 50, TYPE_WATER, 45, 62, ABILITY_TORRENT, BODY_COLOR_BLUE, CRY_MUDKIP, Tidepup, sTidepupLevelUpLearnset, 7, 64, 64, 4, 64, 64, 4)
    SIGIL_BEAST(SEEDRAKE, "Seedrake", 45, 55, 50, 45, 55, 50, TYPE_GRASS, 45, 62, ABILITY_OVERGROW, BODY_COLOR_GREEN, CRY_TREECKO, Seedrake, sSeedrakeLevelUpLearnset, 7, 64, 64, 4, 64, 64, 4)
    SIGIL_BEAST(BURROWBUN, "Burrowbun", 38, 40, 35, 70, 30, 35, TYPE_NORMAL, 200, 50, ABILITY_RUN_AWAY, BODY_COLOR_BROWN, CRY_ZIGZAGOON, Zigzagoon, sBurrowbunLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(CHIRPWING, "Chirpwing", 35, 45, 30, 70, 35, 35, TYPE_FLYING, 200, 50, ABILITY_KEEN_EYE, BODY_COLOR_BLUE, CRY_TAILLOW, Taillow, sChirpwingLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(SLIMELING, "Slimeling", 50, 40, 45, 30, 40, 50, TYPE_POISON, 220, 45, ABILITY_LIQUID_OOZE, BODY_COLOR_GREEN, CRY_GULPIN, Gulpin, sSlimelingLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(LUMIFLY, "Lumifly", 35, 30, 35, 65, 55, 45, TYPE_BUG, 200, 52, ABILITY_SWARM, BODY_COLOR_RED, CRY_LEDYBA, Ledyba, sLumiflyLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(RIPPLET, "Ripplet", 40, 40, 40, 70, 45, 40, TYPE_WATER, 200, 52, ABILITY_SWIFT_SWIM, BODY_COLOR_BLUE, CRY_POLIWAG, Poliwag, sRippletLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(GRUBGOB, "Grubgob", 45, 60, 40, 45, 30, 35, TYPE_FIGHTING, 180, 55, ABILITY_GUTS, BODY_COLOR_BROWN, CRY_MACHOP, Machop, sGrubgobLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(WISPET, "Wispet", 30, 35, 30, 70, 55, 50, TYPE_GHOST, 180, 58, ABILITY_LEVITATE, BODY_COLOR_PURPLE, CRY_GASTLY, Gastly, sWispetLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(PIXLING, "Pixling", 35, 30, 30, 60, 55, 55, TYPE_FAIRY, 150, 55, ABILITY_CUTE_CHARM, BODY_COLOR_PINK, CRY_RALTS, Ralts, sPixlingLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(FERNFAWN, "Fernfawn", 45, 45, 40, 65, 45, 45, TYPE_GRASS, 180, 58, ABILITY_CHLOROPHYLL, BODY_COLOR_GREEN, CRY_ODDISH, Oddish, sFernfawnLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(ASHPUP, "Ashpup", 40, 55, 35, 65, 45, 40, TYPE_FIRE, 180, 58, ABILITY_FLASH_FIRE, BODY_COLOR_BLACK, CRY_HOUNDOUR, Houndour, sAshpupLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(DELVEMOLE, "Delvemole", 30, 55, 45, 50, 25, 35, TYPE_GROUND, 180, 55, ABILITY_SAND_VEIL, BODY_COLOR_BROWN, CRY_DIGLETT, Diglett, sDelvemoleLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)
    SIGIL_BEAST(PEBBRUTE, "Pebbrute", 45, 70, 80, 20, 30, 35, TYPE_ROCK, 180, 55, ABILITY_STURDY, BODY_COLOR_BROWN, CRY_GEODUDE, Geodude, sPebbruteLevelUpLearnset, 0, 32, 48, 10, 40, 48, 10)

#undef SIGIL_BEAST
