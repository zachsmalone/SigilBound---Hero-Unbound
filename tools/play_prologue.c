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
            uint8_t r = (c >> 16) & 0xFF;
            uint8_t g = (c >> 8) & 0xFF;
            uint8_t b = c & 0xFF;
            fputc(r, f);
            fputc(g, f);
            fputc(b, f);
        }
    }
    fclose(f);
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
    run(90);
    snprintf(path, sizeof path, "%s/01_title.ppm", dir);
    shot(path);

    tap(GBA_KEY_START, 8, 90);
    snprintf(path, sizeof path, "%s/02_menu.ppm", dir);
    shot(path);

    tap(GBA_KEY_A, 8, 180);
    snprintf(path, sizeof path, "%s/03_after_newgame.ppm", dir);
    shot(path);

    /* Two narration boxes, then the walk. */
    tap(GBA_KEY_A, 6, 50);
    tap(GBA_KEY_A, 6, 360);
    snprintf(path, sizeof path, "%s/04_after_walk.ppm", dir);
    shot(path);

    tap(GBA_KEY_A, 6, 40);
    snprintf(path, sizeof path, "%s/05_choice.ppm", dir);
    shot(path);
    tap(GBA_KEY_A, 6, 80);
    snprintf(path, sizeof path, "%s/06_naming.ppm", dir);
    shot(path);

    tap(GBA_KEY_START, 6, 20);
    tap(GBA_KEY_A, 6, 120);
    snprintf(path, sizeof path, "%s/07_hall.ppm", dir);
    shot(path);

    /* Ceremony boxes. Advance and sample a few. */
    for (int i = 0; i < 28; i++) {
        tap(GBA_KEY_A, 4, 36);
        if (i == 8 || i == 16 || i == 20 || i == 24) {
            snprintf(path, sizeof path, "%s/08_hall_%02d.ppm", dir, i);
            shot(path);
        }
    }
    run(200);
    snprintf(path, sizeof path, "%s/09_mid.ppm", dir);
    shot(path);

    for (int i = 0; i < 40; i++) {
        tap(GBA_KEY_A, 4, 36);
        if (i == 4 || i == 10 || i == 16 || i == 24 || i == 32) {
            snprintf(path, sizeof path, "%s/10_late_%02d.ppm", dir, i);
            shot(path);
        }
    }
    for (int i = 0; i < 24; i++) {
        tap(GBA_KEY_A, 4, 50);
        snprintf(path, sizeof path, "%s/12_tail_%02d.ppm", dir, i);
        shot(path);
    }
    gCore->setKeys(gCore, 1u << GBA_KEY_DOWN);
    for (int i = 0; i < 48; i++) {
        gCore->runFrame(gCore);
        gFrame++;
    }
    gCore->setKeys(gCore, 0);
    run(8);
    snprintf(path, sizeof path, "%s/13_walked.ppm", dir);
    shot(path);
    tap(GBA_KEY_A, 6, 40);
    snprintf(path, sizeof path, "%s/14_hollis.ppm", dir);
    shot(path);
    printf("done frame %d\n", gFrame);
    return 0;
}
