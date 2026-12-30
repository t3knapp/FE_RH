/* Runs the game without a window and takes orders on standard input. tests/game.py builds and drives it.

     w N          let N frames pass
     k KEYS N     hold keys for N frames, then let go   (A B L R U D, S start, s select, l and r the shoulders)
     x            switch off and on again
     p ADDR HEX   write bytes
     r ADDR N     print N bytes
     s FILE       save a screenshot as .ppm
     d FILE       write down where everything is now, down to the last byte
     u FILE       go back to that */

#include <fcntl.h>
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba/core/serialize.h>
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

static void state(const char * path, int save)
{
    struct VFile * file = VFileOpen(path, save ? O_CREAT | O_TRUNC | O_RDWR : O_RDONLY);

    if (!file)
        return;
    if (save)
        mCoreSaveStateNamed(core, file, SAVESTATE_SAVEDATA);
    else
        mCoreLoadStateNamed(core, file, SAVESTATE_SAVEDATA);
    file->close(file);
}

int main(int argc, char ** argv)
{
    static char line[8192], word[8000];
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
        else if (line[0] == 'x') /* the save memory stays */
            core->reset(core);
        else if (sscanf(line, "p %x %7999s", &address, word) == 2)
            for (i = 0; sscanf(word + i * 2, "%2x", &value) == 1; i++)
                core->busWrite8(core, address + i, value);
        else if (sscanf(line, "o %x %7999s", &address, word) == 2) /* over the game's own numbers, in this copy only */
            for (i = 0; sscanf(word + i * 2, "%2x", &value) == 1; i++)
                core->rawWrite8(core, address + i, -1, value);
        else if (sscanf(line, "r %x %d", &address, &n) == 2)
        {
            for (i = 0; i < n; i++)
                printf("%02x", core->busRead8(core, address + i));
            puts("");
            fflush(stdout);
        }
        else if (sscanf(line, "s %7999s", word) == 1)
            screenshot(word);
        else if (sscanf(line, "d %7999s", word) == 1)
            state(word, 1);
        else if (sscanf(line, "u %7999s", word) == 1)
            state(word, 0);
    }

    return 0;
}
