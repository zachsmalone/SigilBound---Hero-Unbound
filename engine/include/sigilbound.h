#ifndef GUARD_SIGILBOUND_H
#define GUARD_SIGILBOUND_H

struct ScriptContext;

void CB2_SigilboundBoot(void);
void CB2_SigilboundTitle(void);
void Sigilbound_ApplyLook(struct ScriptContext *ctx);
void Sigilbound_StartNaming(struct ScriptContext *ctx);
void Sigilbound_RefreshAvatar(struct ScriptContext *ctx);
void Sigilbound_OrbFlash(struct ScriptContext *ctx);
void Sigilbound_OrbSpin(struct ScriptContext *ctx);
void Sigilbound_BeginSage(struct ScriptContext *ctx);
void Sigilbound_EndSage(struct ScriptContext *ctx);
void Sigilbound_SpawnMotes(void);
void Sigilbound_GiveStarter(struct ScriptContext *ctx);

#endif
