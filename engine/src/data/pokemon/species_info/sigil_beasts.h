#define SIGIL_BEAST(id, name, hp, atk, def, spe, spa, spd, type, rate, yield, ability, color, cry, pic, iconpal, learn) \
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
        .frontPicSize = MON_COORDS_SIZE(64, 64), \
        .frontPicYOffset = 0, \
        .frontAnimFrames = ANIM_FRAMES(ANIMCMD_FRAME(0, 20),), \
        .frontAnimId = ANIM_V_JUMPS_SMALL, \
        .backPic = gMonBackPic_##pic, \
        .backPicSize = MON_COORDS_SIZE(64, 64), \
        .backPicYOffset = 0, \
        .backAnimId = BACK_ANIM_CONCAVE_ARC_SMALL, \
        .palette = gMonPalette_##pic, \
        .shinyPalette = gMonShinyPalette_##pic, \
        .iconSprite = gMonIcon_##pic, \
        .iconPalIndex = iconpal, \
        .levelUpLearnset = learn, \
        .teachableLearnset = sNoneTeachableLearnset, \
        .eggMoveLearnset = sNoneEggMoveLearnset, \
    },

    SIGIL_BEAST(EMBERKIT, "Emberkit", 39, 52, 43, 65, 60, 50, TYPE_FIRE, 45, 62, ABILITY_BLAZE, BODY_COLOR_RED, CRY_TORCHIC, SigilEmberkit, 0, sEmberkitLevelUpLearnset)
    SIGIL_BEAST(TIDEPUP, "Tidepup", 50, 50, 50, 50, 50, 50, TYPE_WATER, 45, 62, ABILITY_TORRENT, BODY_COLOR_BLUE, CRY_MUDKIP, SigilTidepup, 0, sTidepupLevelUpLearnset)
    SIGIL_BEAST(SEEDRAKE, "Seedrake", 45, 55, 50, 45, 55, 50, TYPE_GRASS, 45, 62, ABILITY_OVERGROW, BODY_COLOR_GREEN, CRY_TREECKO, SigilSeedrake, 1, sSeedrakeLevelUpLearnset)
    SIGIL_BEAST(BURROWBUN, "Burrowbun", 38, 40, 35, 70, 30, 35, TYPE_NORMAL, 200, 50, ABILITY_RUN_AWAY, BODY_COLOR_BROWN, CRY_ZIGZAGOON, SigilBurrowbun, 2, sBurrowbunLevelUpLearnset)
    SIGIL_BEAST(CHIRPWING, "Chirpwing", 35, 45, 30, 70, 35, 35, TYPE_FLYING, 200, 50, ABILITY_KEEN_EYE, BODY_COLOR_BLUE, CRY_TAILLOW, SigilChirpwing, 2, sChirpwingLevelUpLearnset)
    SIGIL_BEAST(SLIMELING, "Slimeling", 50, 40, 45, 30, 40, 50, TYPE_POISON, 220, 45, ABILITY_LIQUID_OOZE, BODY_COLOR_GREEN, CRY_GULPIN, SigilSlimeling, 1, sSlimelingLevelUpLearnset)
    SIGIL_BEAST(LUMIFLY, "Lumifly", 35, 30, 35, 65, 55, 45, TYPE_BUG, 200, 52, ABILITY_SWARM, BODY_COLOR_RED, CRY_LEDYBA, SigilLumifly, 0, sLumiflyLevelUpLearnset)
    SIGIL_BEAST(RIPPLET, "Ripplet", 40, 40, 40, 70, 45, 40, TYPE_WATER, 200, 52, ABILITY_SWIFT_SWIM, BODY_COLOR_BLUE, CRY_POLIWAG, SigilRipplet, 2, sRippletLevelUpLearnset)
    SIGIL_BEAST(GRUBGOB, "Grubgob", 45, 60, 40, 45, 30, 35, TYPE_FIGHTING, 180, 55, ABILITY_GUTS, BODY_COLOR_BROWN, CRY_MACHOP, SigilGrubgob, 1, sGrubgobLevelUpLearnset)
    SIGIL_BEAST(WISPET, "Wispet", 30, 35, 30, 70, 55, 50, TYPE_GHOST, 180, 58, ABILITY_LEVITATE, BODY_COLOR_PURPLE, CRY_GASTLY, SigilWispet, 2, sWispetLevelUpLearnset)
    SIGIL_BEAST(PIXLING, "Pixling", 35, 30, 30, 60, 55, 55, TYPE_FAIRY, 150, 55, ABILITY_CUTE_CHARM, BODY_COLOR_PINK, CRY_RALTS, SigilPixling, 0, sPixlingLevelUpLearnset)
    SIGIL_BEAST(FERNFAWN, "Fernfawn", 45, 45, 40, 65, 45, 45, TYPE_GRASS, 180, 58, ABILITY_CHLOROPHYLL, BODY_COLOR_GREEN, CRY_ODDISH, SigilFernfawn, 1, sFernfawnLevelUpLearnset)
    SIGIL_BEAST(ASHPUP, "Ashpup", 40, 55, 35, 65, 45, 40, TYPE_FIRE, 180, 58, ABILITY_FLASH_FIRE, BODY_COLOR_BLACK, CRY_HOUNDOUR, SigilAshpup, 0, sAshpupLevelUpLearnset)
    SIGIL_BEAST(DELVEMOLE, "Delvemole", 30, 55, 45, 50, 25, 35, TYPE_GROUND, 180, 55, ABILITY_SAND_VEIL, BODY_COLOR_BROWN, CRY_DIGLETT, SigilDelvemole, 1, sDelvemoleLevelUpLearnset)
    SIGIL_BEAST(PEBBRUTE, "Pebbrute", 45, 70, 80, 20, 30, 35, TYPE_ROCK, 180, 55, ABILITY_STURDY, BODY_COLOR_BROWN, CRY_GEODUDE, SigilPebbrute, 2, sPebbruteLevelUpLearnset)

#undef SIGIL_BEAST
