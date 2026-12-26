/* Short, non-interactive actions. The raster IRQ keeps music and video
   running. No script instruction or joystick press advances during a pose. */
#include "data/motion.h"
void __fastcall__ holdPose(u8 ticks);
void __fastcall__ shiftArt(unsigned list);

static void beginAction(void){
    setPose(0);
    sprites();
    REG(0xd015)=faceEnable|60;
    memcpy((void*)0x6e00,(void*)0xc600,128);
    REG(0xd01c)=51;
}
static void finishAction(void){
    REG(0xd015)=faceEnable|60;
    REG(0xd01c)=48;
    REG(0xd028)=0;
    memcpy((void*)0xc600,(void*)0x6e00,128);
    oldX=NONE;
    sprites();
}
static void stance(u8 page){
    u8 i;
    memcpy((void*)0xc680,(const void*)(0xae00+256u*(page+left)),256);
    for(i=0;i<4;i++) SCREEN[1018+i]=26+i;
}
static void gesture(u8 end){
    u8 mid=end==KNEEL_POSE?BEND_POSE:HALF_POSE;
    beginAction();
    stance(mid);holdPose(5);
    stance(end);holdPose(9);
    stance(mid);holdPose(5);
    finishAction();
}
static void interact(void){
    if(verb==PICK && (target==TWIG || target==GLASS || target==NUT))
        gesture(KNEEL_POSE);
    else if(verb==PICK && target==POLE) gesture(REACH_POSE);
    else if(verb==GIVE && item && spots[target].verb==TALK)
        gesture(target==BIRD?UP_POSE:REACH_POSE);
}
