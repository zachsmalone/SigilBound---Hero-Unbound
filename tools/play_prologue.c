#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <mgba/core/core.h>
#include <mgba/gba/core.h>
#include <mgba/internal/gba/input.h>

static color_t *gBuf;
static unsigned gW, gH;
static struct mCore *gCore;
static int gFrame;

static void shot(const char *path) {
    FILE *f = fopen(path, "wb");
    if (!f) {
        perror(path);
        return;
    }
    fprintf(f, "P6\n%u %u\n255\n", gW, gH);
    for (unsigned y = 0; y < gH; y++) {
        for (unsigned x = 0; x < gW; x++) {
            uint32_t c = gBuf[y * gW + x];
            /* mGBA 32-bit pixels are 0x00BBGGRR. */
            uint8_t r = c & 0xFF;
            uint8_t g = (c >> 8) & 0xFF;
            uint8_t b = (c >> 16) & 0xFF;
            fputc(r, f);
            fputc(g, f);
            fputc(b, f);
        }
    }
    fclose(f);
    FILE *raw = fopen("/tmp/rawpix.txt", "a");
    if (raw) {
        fprintf(raw, "%s", path);
        for (int i = 0; i < 6; i++)
            fprintf(raw, " %08X", gBuf[70 * gW + 16 + i]);
        fprintf(raw, "\n");
        fclose(raw);
    }
    printf("shot %s at frame %d\n", path, gFrame);
}

static void run(int n) {
    gCore->setKeys(gCore, 0);
    for (int i = 0; i < n; i++) {
        gCore->runFrame(gCore);
        gFrame++;
    }
}

static void tap(unsigned key, int hold, int after) {
    gCore->setKeys(gCore, 1u << key);
    for (int i = 0; i < hold; i++) {
        gCore->runFrame(gCore);
        gFrame++;
    }
    gCore->setKeys(gCore, 0);
    run(after);
}

int main(int argc, char **argv) {
    const char *rom = argc > 1 ? argv[1] : "/workspace/release/sigilbound-prologue.gba";
    const char *dir = argc > 2 ? argv[2] : "/tmp/shots";
    gCore = GBACoreCreate();
    if (!gCore || !gCore->init(gCore)) {
        fprintf(stderr, "init failed\n");
        return 1;
    }
    mCoreInitConfig(gCore, "harness");
    if (!mCoreLoadFile(gCore, rom)) {
        fprintf(stderr, "load failed\n");
        return 1;
    }
    gCore->desiredVideoDimensions(gCore, &gW, &gH);
    gBuf = calloc(gW * gH, sizeof(color_t));
    gCore->setVideoBuffer(gCore, gBuf, gW);
    gCore->setAudioBufferSize(gCore, 1024);
    gCore->reset(gCore);
    printf("video %u x %u\n", gW, gH);

    char path[256];
    run(80);
    snprintf(path, sizeof path, "%s/title.ppm", dir);
    shot(path);
    tap(GBA_KEY_START, 6, 70);
    snprintf(path, sizeof path, "%s/menu.ppm", dir);
    shot(path);
    tap(GBA_KEY_A, 6, 140);
    snprintf(path, sizeof path, "%s/who.ppm", dir);
    shot(path);
    tap(GBA_KEY_A, 6, 30);
    tap(GBA_KEY_A, 6, 50);
    snprintf(path, sizeof path, "%s/naming.ppm", dir);
    shot(path);
    tap(GBA_KEY_START, 6, 16);
    tap(GBA_KEY_A, 6, 160);
    snprintf(path, sizeof path, "%s/street.ppm", dir);
    shot(path);
    tap(GBA_KEY_A, 5, 40);
    tap(GBA_KEY_A, 5, 280);
    snprintf(path, sizeof path, "%s/circle.ppm", dir);
    shot(path);
    run(160);
    snprintf(path, sizeof path, "%s/hall.ppm", dir);
    shot(path);
    for (int i = 0; i < 48; i++) {
        tap(GBA_KEY_A, 4, 28);
        if (i == 6 || i == 14 || i == 20 || i == 26 || i == 32 || i == 38 || i == 44) {
            snprintf(path, sizeof path, "%s/line_%02d.ppm", dir, i);
            shot(path);
        }
    }
    for (int i = 0; i < 16; i++) {
        tap(GBA_KEY_A, 4, 40);
        snprintf(path, sizeof path, "%s/end_%02d.ppm", dir, i);
        shot(path);
    }
    gCore->setKeys(gCore, 1u << GBA_KEY_LEFT);
    for (int i = 0; i < 40; i++) {
        gCore->runFrame(gCore);
        gFrame++;
    }
    gCore->setKeys(gCore, 0);
    run(4);
    snprintf(path, sizeof path, "%s/walked.ppm", dir);
    shot(path);
    for (int i = 0; i < 28; i++) {
        tap(GBA_KEY_A, 4, 36);
        if (i == 8 || i == 14 || i == 20 || i == 26) {
            snprintf(path, sizeof path, "%s/town_%02d.ppm", dir, i);
            shot(path);
        }
    }
    run(180);
    snprintf(path, sizeof path, "%s/town_final.ppm", dir);
    shot(path);
    for (int i = 0; i < 16; i++) {
        tap(GBA_KEY_A, 4, 30);
        if (i == 4 || i == 8 || i == 12 || i == 15) {
            snprintf(path, sizeof path, "%s/erin_%02d.ppm", dir, i);
            shot(path);
        }
    }
    gCore->setKeys(gCore, 1u << GBA_KEY_UP);
    for (int i = 0; i < 48; i++) {
        gCore->runFrame(gCore);
        gFrame++;
    }
    gCore->setKeys(gCore, 0);
    snprintf(path, sizeof path, "%s/town_move.ppm", dir);
    shot(path);
    /* Leave the guild and walk the plaza: south to the road, west to the cottage, east to the pond. */
    for (int i = 0; i < 24; i++)
        tap(GBA_KEY_A, 6, 70);
    gCore->setKeys(gCore, 1u << GBA_KEY_DOWN);
    for (int i = 0; i < 140; i++) {
        gCore->runFrame(gCore);
        gFrame++;
    }
    gCore->setKeys(gCore, 0);
    run(8);
    snprintf(path, sizeof path, "%s/town_south.ppm", dir);
    shot(path);
    gCore->setKeys(gCore, 1u << GBA_KEY_LEFT);
    for (int i = 0; i < 70; i++) {
        gCore->runFrame(gCore);
        gFrame++;
    }
    gCore->setKeys(gCore, 0);
    run(8);
    snprintf(path, sizeof path, "%s/town_west.ppm", dir);
    shot(path);
    gCore->setKeys(gCore, 1u << GBA_KEY_RIGHT);
    for (int i = 0; i < 120; i++) {
        gCore->runFrame(gCore);
        gFrame++;
    }
    gCore->setKeys(gCore, 0);
    run(8);
    snprintf(path, sizeof path, "%s/town_east.ppm", dir);
    shot(path);
    printf("done frame %d\n", gFrame);
    return 0;
}
