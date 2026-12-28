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

#define FIRE_BUTTON 16
static u8 suppressFire;
#include "interactions.h"
#include "interpreter.inc.c"
#include "fishing.inc.c"
#include "movement.inc.c"
#include "input.inc.c"

int main(void){
    u8 old=31,j,last,held=0,key,previousKey=NONE;
    setup();
    j=0;do {pairs[j]=storyByte(DICTIONARY+j);} while(++j);
    memcpy((void*)0xca00,icons,8*ITEM_COUNT);
    visit(BEACH);
    song=0;
    draw();
    for(;;){
        last=frame;
        while(last==frame){}
        animate();
        j=~CIA1_PORT_A&31;
        /* Blocking poses skip input samples. Require a release after them. */
        if(suppressFire){
            old|=FIRE_BUTTON;
            suppressFire=0;
        }
        if(mode==FISHING){fishTick();old=j;continue;}
        key=shortcut();
        if(key==previousKey) key=NONE;
        else previousKey=key;
        if((mode==CHAT || mode==BATTLE) && key>=REPLY && key<REPLY+count){
            hover=key-REPLY;
            press();
            old=j;
            continue;
        }
        if(mode==PLAY && room!=ISLAND && key<REPLY){
            moving=item=0;chosen=1;
            tapped=NONE;
            verb=key;
            draw();
        }
        if((j&15) && mode!=TITLE && mode!=WON && mode!=SPEECH){
            if((j&15)!=(old&15)) held=0;
            pointer(j,held<6?1:held<16?2:3);
            if(held<16) ++held;
        }
        if((j&FIRE_BUTTON) && !(old&FIRE_BUTTON)) press();
        else if(mode==SPEECH) { old=j; continue; }
        else if(tapped!=NONE && (u8)(frame-tapFrame)>=(PAL_FLAG?18:21)){
            u8 h=tapped;
            tapped=NONE;
            if(h>=POCKET) run(END+h-POCKET-STICK,EXAMINE,0);
            else {target=h;verb=EXAMINE;arrive();}
        } else if(moving) walk();
        old=j;
    }
    return 0;
}
