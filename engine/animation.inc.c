/* The IRQ advances syllables. The frame loop applies only the changed pose bits. */
extern volatile u8 talking, syllables[];
static u8 speaker = NONE;
static void animateLine(const char *text) {
    u8 n = 0, c, letters = 0;
    talking = 0;
    while (*text && n < 31) {
        c = *text++;
        if (c == '.' || c == ',' || c == '!' || c == '?') {
            if (n && syllables[n - 1])
                syllables[n++] = 0;
            letters = 0;
        } else if (c != ' ') {
            if (!letters)
                syllables[n++] = 1;
            if (++letters == 4)
                letters = 0;
        }
    }
    syllables[n] = 255;
    talking = 1;
}
#include "data/poses.h"
extern volatile u8 mouthOpen;
enum { CHEF_TALK = 64 };
static u8 pose;
static u8 heroBase(void);
static void setPose(u8 nextPose) {
    u8 changed = pose ^ nextPose;
    if (!changed)
        return;
    pose = nextPose;
    if (changed & CHEF_TALK) {
        chefTalk();
        if (room == BEACH)
            heroBase(); /* Refresh a copy clipped by the palm. */
    }
    switch (room) {
    case BEACH:
        if (changed & 1)
            crabLeft();
        if (changed & 2)
            crabRight();
        if (changed & 4)
            crabBlink();
        break;
    case DOCK:
        if (changed & 1)
            pruittBlink();
        if (changed & 2)
            pruittTalk();
        if (changed & 4)
            gullWing();
        if (changed & 8)
            gullTalk();
        break;
    case PUB:
        if (changed & 1)
            captainBlink();
        if (changed & 2)
            captainTalk();
        if (changed & 4)
            mollyBlink();
        if (changed & 8)
            mollyTalk();
        if (changed & 16)
            wing();
        if (changed & 32)
            beak();
        break;
    case SHOP:
        if (changed & 1)
            quibbleBlink();
        if (changed & 2)
            quibbleTalk();
        break;
    case WOODS:
        if (changed & 1)
            barnabyBlink();
        if (changed & 2)
            barnabyTalk();
    }
}
/* The frame counter wraps every 256 ticks. Stagger blinks so the
   characters in the tavern never close their eyes together. */
#define BLINK_AT(tick, start) ((u8)((tick) - (start)) < 6)
static void animate(void) {
    u8 t = frame, p = 0;
    u8 voice = mode == SPEECH && mouthOpen ? speaker : NONE;
    switch (room) {
    case BEACH:
        if (mode == PLAY && !crabGone) {
            if ((u8)(t - 36) < 8 || (u8)(t - 52) < 8)
                p = 1;
            if ((u8)(t - 65) < 10 || (u8)(t - 190) < 8)
                p |= 2;
            if (BLINK_AT(t, 122))
                p |= 4;
        }
        break;
    case DOCK:
        if (BLINK_AT(t, 48))
            p = 1;
        if (voice == CLERK)
            p |= 2;
        if ((u8)(t - 142) < 14 && speaker != GULL)
            p |= 4;
        if (voice == GULL)
            p |= 8;
        break;
    case PUB:
        if (BLINK_AT(t, 25))
            p = 1;
        if (voice == CAPTAIN)
            p |= 2;
        if (BLINK_AT(t, 176))
            p |= 4;
        if (voice == MOLLY)
            p |= 8;
        if ((u8)(t - 85) < 6 || (u8)(t - 97) < 6)
            p |= 16;
        if (voice == BIRD)
            p |= 32;
        break;
    case SHOP:
        if (BLINK_AT(t, 72))
            p = 1;
        if (voice == MERCHANT)
            p |= 2;
        break;
    case WOODS:
        if ((u8)(t - 113) < 7)
            p = 1;
        if (voice == HERMIT)
            p |= 2;
    }
    if (voice == END && room != ISLAND && !departed)
        p |= CHEF_TALK;
    setPose(p);
}
