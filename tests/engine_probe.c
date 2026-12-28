/* Host-only probe. Run the cartridge interpreter and menu/visibility logic,
   replacing the bank window, hardware writes and presentation effects. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#define __fastcall__
#include "engine/state.h"

static u8 story[32768], pose, talking, speaker, mouthOpen, stampDue, spriteEnable;
volatile u8 song;
#undef REG
#define REG(a) (*(volatile u8 *)(uintptr_t)(a))
#undef VIC_SPRITE_ENABLE
#define VIC_SPRITE_ENABLE spriteEnable
u8 storyByte(unsigned offset) {
    if (offset >= sizeof story)
        abort();
    return story[offset];
}
void loadRoom(u8 id) {
}
static void setPose(u8 value) {
}
static void visit(u8 id) {
    room = id;
}
static void sprites(void) {
}
#include "engine/text.inc.c"
#include "engine/scenery.inc.c"
#include "engine/targets.inc.c"
#include "engine/panel.inc.c"
#include "engine/story.inc.c"
#include "engine/dialogue.inc.c"

#define draw() ((void)0)
#define updateObjects() ((void)0)
#define animateLine(line) ((void)0)
#define dismissLine() ((void)0)
#define stamp() ((void)0)
#define jig() ((void)0)
#define feed() ((void)0)
#define dropNut() ((void)0)
#define scuttle() ((void)0)
#define rockBoat() ((void)0)
#define rowOut() ((void)0)
#define unlock() ((void)0)
void sea(u8 offset) {
}
#include "engine/interpreter.inc.c"

int main(int argc, char **argv) {
    unsigned i;
    uint64_t visible = 0;
    if (argc != 9 || fread(story, 1, sizeof story, stdin) != sizeof story ||
        fread(storyState, 1, STATES, stdin) != STATES)
        return 2;
    loadDictionary();
    room = atoi(argv[1]);
    randomByte = atoi(argv[2]);
    if (atoi(argv[3])) {
        scriptPC = atoi(argv[3]);
        for (i = 7; i < 9; i++)
            if (atoi(argv[i]))
                asked[askedCount++] = atoi(argv[i]);
        resume();
    } else {
        run(atoi(argv[4]), atoi(argv[5]), atoi(argv[6]));
    }
    for (i = 0; mode == SPEECH && i < 512; i++)
        resume();
    if (mode == SPEECH)
        return 3;
    for (i = 0; i < END; i++)
        if (!hidden(i))
            visible |= UINT64_C(1) << i;
    printf("%u %u %llu ", room, mode == WON, (unsigned long long)visible);
    for (i = 0; i < STATES; i++)
        printf("%u", storyState[i]);
    if (mode == CHAT || mode == BATTLE)
        for (i = 0; i < count; i++)
            printf(" %u", options[i]);
    puts("");
    return 0;
}
