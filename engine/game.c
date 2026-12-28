/* Build one cc65 translation unit so subsystems can share private state
   and the compiler can optimize across their boundaries. */
#include "state.h"
#include "animation.inc.c"
#include "text.inc.c"
#include "scenery.inc.c"
#include "geometry.h"
#include "targets.inc.c"
#include "sprites.inc.c"
#include "rooms.inc.c"
#include "panel.inc.c"
#include "story.inc.c"
#include "dialogue.inc.c"

static u8 suppressFire;
#include "interactions.h"
#include "interpreter.inc.c"
#include "fishing.inc.c"
#include "movement.inc.c"
#include "input.inc.c"

int main(void) {
    u8 lastFrame;
    setup();
    loadDictionary();
    memcpy((void *)0xca00, icons, 8 * ITEM_COUNT);
    visit(BEACH);
    song = 0;
    draw();

    /* The raster IRQ advances frame. Poll the joystick once per tick. */
    for (;;) {
        lastFrame = frame;
        while (lastFrame == frame) {
        }
        animate();
        inputTick();
    }
    return 0;
}
