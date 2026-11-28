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

void Sigilbound_UndimHall(struct ScriptContext *ctx)
{
    SetGpuReg(REG_OFFSET_BLDCNT, 0);
    SetGpuReg(REG_OFFSET_BLDY, 0);
}
