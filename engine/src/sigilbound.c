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
#include "data/sigilbound_title.h"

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
        gMain.state++;
        break;
    case 1:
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
    PlaySE(SE_M_DETECT);
}

void Sigilbound_EndSage(struct ScriptContext *ctx)
{
    SetGpuReg(REG_OFFSET_BLDCNT, 0);
    SetGpuReg(REG_OFFSET_BLDALPHA, 0);
    gPlttBufferUnfaded[0] = RGB_BLACK;
    gPlttBufferFaded[0] = RGB_BLACK;
}
