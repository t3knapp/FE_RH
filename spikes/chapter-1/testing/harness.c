/* Runs the game without a window and takes orders on standard input.
   Build: gcc -O2 -DM_CORE_GBA -DENABLE_VFS -o ../build/harness harness.c -lmgba   (needs libmgba-dev)
   Use:   ../build/harness rom.gba

     w N         let N frames pass
     k KEYS N    hold keys for N frames, then let go   (A B L R U D, S start, s select)
     x           switch off and on again
     p ADDR VAL  write a byte
     r ADDR N    print N bytes
     s FILE      save a screenshot as .ppm */

#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba-util/vfs.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static struct mCore * core;
static color_t * screen;

static void quiet(struct mLogger * l, int c, enum mLogLevel v, const char * f, va_list a) {}
static struct mLogger logger = { .log = quiet };

static void wait_frames(int n)
{
    while (n-- > 0)
        core->runFrame(core);
}

static int key_bits(const char * keys)
{
    static const char order[] = "ABsSRLUDrl"; /* the console's own bit order */
    int bits = 0;

    for (; *keys; keys++)
    {
        const char * found = strchr(order, *keys);
        if (found)
            bits |= 1 << (found - order);
    }

    return bits;
}

static void screenshot(const char * path)
{
    FILE * f = fopen(path, "wb");
    int i;

    if (!f)
        return;

    fprintf(f, "P6 240 160 255\n");
    for (i = 0; i < 240 * 160; i++)
    {
        fputc(screen[i] & 255, f);
        fputc(screen[i] >> 8 & 255, f);
        fputc(screen[i] >> 16 & 255, f);
    }
    fclose(f);
}

int main(int argc, char ** argv)
{
    char line[512], word[400];
    unsigned address, value;
    int n, i;

    if (argc != 2)
        return 2;

    mLogSetDefaultLogger(&logger);
    core = mCoreFind(argv[1]);
    if (!core)
        return 1;
    core->init(core);
    screen = calloc(240 * 160, sizeof(*screen));
    core->setVideoBuffer(core, screen, 240);
    mCoreInitConfig(core, NULL);
    if (!mCoreLoadFile(core, argv[1]))
        return 1;
    core->loadSave(core, VFileMemChunk(NULL, 0x8000));
    core->reset(core);

    while (fgets(line, sizeof(line), stdin))
    {
        if (sscanf(line, "w %d", &n) == 1)
            wait_frames(n);
        else if (sscanf(line, "k %399s %d", word, &n) == 2)
        {
            core->setKeys(core, key_bits(word));
            wait_frames(n);
            core->setKeys(core, 0);
        }
        else if (line[0] == 'x') /* off and on again; the save memory stays */
            core->reset(core);
        else if (sscanf(line, "p %x %x", &address, &value) == 2)
            core->busWrite8(core, address, value);
        else if (sscanf(line, "r %x %d", &address, &n) == 2)
        {
            for (i = 0; i < n; i++)
                printf("%02x", core->busRead8(core, address + i));
            puts("");
            fflush(stdout);
        }
        else if (sscanf(line, "s %399s", word) == 1)
            screenshot(word);
    }

    return 0;
}
