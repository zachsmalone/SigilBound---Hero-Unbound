#include "global.h"
#include "sigilbound.h"
#include "main.h"
#include "gpu_regs.h"
#include "palette.h"
#include "malloc.h"
#include "load_save.h"
#include "save.h"
#include "new_game.h"
#include "sound.h"
#include "m4a.h"
#include "naming_screen.h"
#include "overworld.h"
#include "string_util.h"
#include "event_data.h"
#include "script.h"
#include "main_menu.h"
#include "field_player_avatar.h"
#include "event_object_movement.h"
#include "sprite.h"
#include "task.h"
#include "constants/rgb.h"
#include "constants/songs.h"
#include "constants/species.h"
#include "pokemon.h"
#include "script_pokemon_util.h"
#include "decompress.h"
#include "data/sigilbound_title.h"

static const u32 sDigitGfx[] = INCGFX_U32("graphics/sigilbound/digits.png", ".4bpp");
static const u16 sDigitPal[] = INCGFX_U16("graphics/sigilbound/digits.pal", ".gbapal");
static const u32 sMoteGfx[] = INCGFX_U32("graphics/sigilbound/mote.png", ".4bpp");
static const u16 sMotePal[] = INCGFX_U16("graphics/sigilbound/mote.pal", ".gbapal");

#define TAG_SIGIL_DIGIT 0x5150
#define TAG_SIGIL_MOTE  0x5151

static void SpriteCB_Digit(struct Sprite *sprite)
{
    if (sprite->data[0]++ > 160)
        DestroySprite(sprite);
}

static void SpriteCB_Mote(struct Sprite *sprite)
{
    sprite->y -= 1;
    sprite->x2 = (sprite->data[0] & 8) ? 1 : -1;
    if (sprite->data[0]++ > 90)
        DestroySprite(sprite);
}

static const struct OamData sOam16 = {
    .shape = SPRITE_SHAPE(16x16),
    .size = SPRITE_SIZE(16x16),
    .priority = 0,
};

static const struct OamData sOam8 = {
    .shape = SPRITE_SHAPE(8x8),
    .size = SPRITE_SIZE(8x8),
    .priority = 0,
};

static const struct SpriteFrameImage sDigitImages[] = {
    {(u8 *)sDigitGfx + 0 * 128, 128},
    {(u8 *)sDigitGfx + 1 * 128, 128},
    {(u8 *)sDigitGfx + 2 * 128, 128},
    {(u8 *)sDigitGfx + 3 * 128, 128},
    {(u8 *)sDigitGfx + 4 * 128, 128},
    {(u8 *)sDigitGfx + 5 * 128, 128},
    {(u8 *)sDigitGfx + 6 * 128, 128},
    {(u8 *)sDigitGfx + 7 * 128, 128},
    {(u8 *)sDigitGfx + 8 * 128, 128},
    {(u8 *)sDigitGfx + 9 * 128, 128},
};

static const union AnimCmd sDigitAnim[] = {
    ANIMCMD_FRAME(0, 4),
    ANIMCMD_FRAME(9, 4),
    ANIMCMD_FRAME(8, 4),
    ANIMCMD_FRAME(7, 4),
    ANIMCMD_FRAME(6, 4),
    ANIMCMD_FRAME(5, 4),
    ANIMCMD_FRAME(4, 4),
    ANIMCMD_FRAME(3, 4),
    ANIMCMD_FRAME(2, 4),
    ANIMCMD_FRAME(1, 4),
    ANIMCMD_FRAME(0, 60),
    ANIMCMD_END,
};

static const union AnimCmd *const sDigitAnims[] = { sDigitAnim };

static const struct SpriteTemplate sDigitTemplate = {
    .tileTag = TAG_NONE,
    .paletteTag = TAG_SIGIL_DIGIT,
    .oam = &sOam16,
    .anims = sDigitAnims,
    .images = sDigitImages,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_Digit,
};

static const struct SpriteFrameImage sMoteImage[] = {
    {(u8 *)sMoteGfx, 32},
};

static const union AnimCmd sMoteAnim[] = {
    ANIMCMD_FRAME(0, 8),
    ANIMCMD_JUMP(0),
};

static const union AnimCmd *const sMoteAnims[] = { sMoteAnim };

static const struct SpriteTemplate sMoteTemplate = {
    .tileTag = TAG_NONE,
    .paletteTag = TAG_SIGIL_MOTE,
    .oam = &sOam8,
    .anims = sMoteAnims,
    .images = sMoteImage,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_Mote,
};

static const struct SpritePalette sSigilPals[] = {
    { sDigitPal, TAG_SIGIL_DIGIT },
    { sMotePal, TAG_SIGIL_MOTE },
    { NULL, 0 },
};

void Sigilbound_SpawnMotes(void)
{
    u8 i;
    LoadSpritePalettes(sSigilPals);
    for (i = 0; i < 8; i++)
    {
        u8 id = CreateSprite(&sMoteTemplate, 20 + i * 28, 140 - (i & 3) * 12, 0);
        if (id < MAX_SPRITES)
            gSprites[id].data[0] = i * 5;
    }
}

static const u8 sNickEmberkit[] = _("Emberkit");
static const u8 sNickTidepup[] = _("Tidepup");
static const u8 sNickSeedrake[] = _("Seedrake");

void Sigilbound_GiveStarter(struct ScriptContext *ctx)
{
    enum Species species;
    const u8 *nick;
    u8 slot;

    switch (gSpecialVar_Result)
    {
    case 1:
        species = SPECIES_TIDEPUP;
        nick = sNickTidepup;
        break;
    case 2:
        species = SPECIES_SEEDRAKE;
        nick = sNickSeedrake;
        break;
    default:
        species = SPECIES_EMBERKIT;
        nick = sNickEmberkit;
        break;
    }
    ScriptGiveMon(species, 5, ITEM_NONE);
    VarSet(VAR_SIGIL_STARTER, gSpecialVar_Result);
    slot = CalculatePlayerPartyCount();
    if (slot == 0)
        return;
    SetMonData(&gPlayerParty[slot - 1], MON_DATA_NICKNAME, nick);
}

void Sigilbound_OrbSpin(struct ScriptContext *ctx)
{
    u8 i;
    LoadSpritePalettes(sSigilPals);
    for (i = 0; i < 3; i++)
        CreateSprite(&sDigitTemplate, 96 + i * 18, 36, 0);
    PlaySE(SE_SIGIL_ORB);
}

static const u8 sNameHaru[] = _("Haru");
static const u8 sNameMina[] = _("Mina");

void CB2_SigilboundBoot(void)
{
    // Skip the Game Freak / Nintendo copyright cinematic. Still load the
    // save so Continue works, matching the end of the stock boot path.
    SetSaveBlocksPointers(GetSaveBlocksPointersBaseOffset());
    ResetMenuAndMonGlobals();
    Save_ResetSaveCounters();
    LoadGameSave(SAVE_NORMAL);
    if (gSaveFileStatus == SAVE_STATUS_EMPTY || gSaveFileStatus == SAVE_STATUS_CORRUPT)
        Sav2_ClearSetDefault();
    SetPokemonCryStereo(gSaveBlock2Ptr->optionsSound);
    InitHeap(gHeap, HEAP_SIZE);
    gMain.state = 0;
    SetMainCallback2(CB2_SigilboundTitle);
}

void CB2_SigilboundTitle(void)
{
    switch (gMain.state)
    {
    case 0:
        SetVBlankCallback(NULL);
        SetGpuReg(REG_OFFSET_DISPCNT, 0);
        DmaFill16(3, 0, VRAM, VRAM_SIZE);
        DmaFill16(3, 0, PLTT, PLTT_SIZE);
        DmaCopy16(3, sSigilboundTitlePal, PLTT, sizeof(sSigilboundTitlePal));
        DmaCopy16(3, sSigilboundTitleBmp, VRAM, sizeof(sSigilboundTitleBmp));
        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_4 | DISPCNT_BG2_ON);
        PlayBGM(MUS_SIGIL_TITLE);
        gMain.state++;
        break;
    case 1:
        // Blink PRESS START (palette 14) and pulse the orb ring (palette 13).
        if ((gMain.vblankCounter1 & 32) == 0)
            ((u16 *)PLTT)[14] = RGB(29, 24, 8);
        else
            ((u16 *)PLTT)[14] = RGB(4, 3, 8);
        {
            u8 wave = gMain.vblankCounter1 & 31;
            u8 lift = wave < 16 ? wave : 31 - wave;
            ((u16 *)PLTT)[13] = RGB(8 + lift / 2, 16 + lift / 3, 28);
        }
        if (JOY_NEW(A_BUTTON) || JOY_NEW(START_BUTTON))
            SetMainCallback2(CB2_InitMainMenu);
        break;
    }
}

void Sigilbound_ApplyLook(struct ScriptContext *ctx)
{
    gSaveBlock2Ptr->playerGender = (gSpecialVar_Result == 0) ? MALE : FEMALE;
}

void Sigilbound_StartNaming(struct ScriptContext *ctx)
{
    const u8 *name = (gSaveBlock2Ptr->playerGender == MALE) ? sNameHaru : sNameMina;
    StringCopy(gSaveBlock2Ptr->playerName, name);
    DoNamingScreen(NAMING_SCREEN_PLAYER, gSaveBlock2Ptr->playerName, gSaveBlock2Ptr->playerGender, 0, 0, CB2_ReturnToFieldContinueScriptPlayMapMusic);
}

void Sigilbound_DimHall(struct ScriptContext *ctx)
{
    // Darken the field layers and sprites. Leave BG0 alone so the text box stays readable.
    SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_EFFECT_DARKEN | BLDCNT_TGT1_BG1 | BLDCNT_TGT1_BG2 | BLDCNT_TGT1_BG3 | BLDCNT_TGT1_OBJ);
    SetGpuReg(REG_OFFSET_BLDY, 10);
}

void Sigilbound_RefreshAvatar(struct ScriptContext *ctx)
{
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];
    gPlayerAvatar.gender = gSaveBlock2Ptr->playerGender;
    ObjectEventSetGraphicsId(player, GetPlayerAvatarGraphicsIdByStateIdAndGender(PLAYER_AVATAR_STATE_NORMAL, gSaveBlock2Ptr->playerGender));
}

static void Task_OrbFlash(u8 taskId)
{
    if (gPaletteFade.active)
        return;
    if (gTasks[taskId].data[0] == 0)
    {
        BeginNormalPaletteFade(PALETTES_BG | PALETTES_OBJECTS, 2, 8, 0, RGB(31, 26, 8));
        gTasks[taskId].data[0] = 1;
    }
    else
    {
        DestroyTask(taskId);
    }
}

void Sigilbound_OrbFlash(struct ScriptContext *ctx)
{
    BeginNormalPaletteFade(PALETTES_BG | PALETTES_OBJECTS, 1, 0, 8, RGB(31, 26, 8));
    CreateTask(Task_OrbFlash, 0);
    PlaySE(SE_M_ENCORE);
}

void Sigilbound_BeginSage(struct ScriptContext *ctx)
{
    // FadeOutBGM stops the song. FadeOutBGMTemporarily only pauses it, and a
    // later warp then waits forever for that pause to become a stop.
    FadeOutBGM(3);
    SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_EFFECT_BLEND | BLDCNT_TGT1_BG1 | BLDCNT_TGT1_BG2 | BLDCNT_TGT1_BG3 | BLDCNT_TGT1_OBJ | BLDCNT_TGT2_BD);
    SetGpuReg(REG_OFFSET_BLDALPHA, BLDALPHA_BLEND(9, 7));
    gPlttBufferUnfaded[0] = RGB(28, 20, 4);
    gPlttBufferFaded[0] = RGB(28, 20, 4);
    PlaySE(SE_SIGIL_SAGE);
    Sigilbound_SpawnMotes();
}

void Sigilbound_EndSage(struct ScriptContext *ctx)
{
    SetGpuReg(REG_OFFSET_BLDCNT, 0);
    SetGpuReg(REG_OFFSET_BLDALPHA, 0);
    gPlttBufferUnfaded[0] = RGB_BLACK;
    gPlttBufferFaded[0] = RGB_BLACK;
}
