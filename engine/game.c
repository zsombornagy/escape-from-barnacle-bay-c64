/* Keep one cc65 translation unit. Include order preserves the addresses
   of static data and routines in the three resident cartridge banks.
   The frame loop below is the entry point for tracing player input. */
#include "state.h"
#include "animation.inc.c"
#include "text.inc.c"
#include "scenery.inc.c"
#include "targets.inc.c"
#include "sprites.inc.c"
#include "rooms.inc.c"
#include "panel.inc.c"
#include "story.inc.c"
#include "dialogue.inc.c"

/* CIA 1 port A is active low. Invert it once per input sample. */
enum {
    JOY_UP = 1,
    JOY_DOWN = 2,
    JOY_LEFT = 4,
    JOY_RIGHT = 8,
    FIRE_BUTTON = 16,
    DIRECTIONS = 15,
    JOYSTICK_MASK = 31
};
enum { FIRST_ACCEL = 6, SECOND_ACCEL = 16, PAL_TAP_FRAMES = 18, NTSC_TAP_FRAMES = 21 };
static u8 suppressFire;
#include "interactions.h"
#include "interpreter.inc.c"
#include "fishing.inc.c"
#include "movement.inc.c"
#include "input.inc.c"

int main(void) {
    u8 previousJoystick = JOYSTICK_MASK, joystick, last, held = 0, key, previousKey = NONE;
    setup();
    /* Before input starts, reuse the joystick byte as a dictionary index.
       It wraps to zero after all 256 bytes. */
    joystick = 0;
    do {
        pairs[joystick] = storyByte(DICTIONARY + joystick);
    } while (++joystick);
    memcpy((void *)0xca00, icons, 8 * ITEM_COUNT);
    visit(BEACH);
    song = 0;
    draw();
    /* The raster IRQ owns frame. Wait for its next tick before sampling input. */
    for (;;) {
        last = frame;
        while (last == frame) {
        }
        animate();
        joystick = ~CIA1_PORT_A & JOYSTICK_MASK;
        /* Blocking poses skip input samples. Require a release after them. */
        if (suppressFire) {
            previousJoystick |= FIRE_BUTTON;
            suppressFire = 0;
        }
        if (mode == FISHING) {
            fishTick();
            previousJoystick = joystick;
            continue;
        }
        key = shortcut();
        if (key == previousKey)
            key = NONE;
        else
            previousKey = key;
        if ((mode == CHAT || mode == BATTLE) && key >= REPLY && key < REPLY + count) {
            hover = key - REPLY;
            press();
            previousJoystick = joystick;
            continue;
        }
        if (mode == PLAY && room != ISLAND && key < REPLY) {
            moving = item = 0;
            verbSelected = 1;
            pendingTap = NONE;
            verb = key;
            draw();
        }
        if ((joystick & DIRECTIONS) && mode != TITLE && mode != WON && mode != SPEECH) {
            if ((joystick & DIRECTIONS) != (previousJoystick & DIRECTIONS))
                held = 0;
            pointer(joystick, held < FIRST_ACCEL ? 1 : held < SECOND_ACCEL ? 2 : 3);
            if (held < SECOND_ACCEL)
                ++held;
        }
        if ((joystick & FIRE_BUTTON) && !(previousJoystick & FIRE_BUTTON))
            press();
        else if (mode == SPEECH) {
            previousJoystick = joystick;
            continue;
        } else if (pendingTap != NONE &&
                   (u8)(frame - firstTapFrame) >= (PAL_FLAG ? PAL_TAP_FRAMES : NTSC_TAP_FRAMES)) {
            u8 h = pendingTap;
            pendingTap = NONE;
            if (h >= POCKET)
                run(END + h - POCKET - STICK, EXAMINE, 0);
            else {
                target = h;
                verb = EXAMINE;
                arrive();
            }
        } else if (moving)
            walk();
        previousJoystick = joystick;
    }
    return 0;
}
