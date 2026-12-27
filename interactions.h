/* Short, non-interactive actions. The raster IRQ keeps music and video
   running. No script instruction or joystick press advances during a pose. */
#include "data/motion.h"
void __fastcall__ holdPose(u8 ticks);
void __fastcall__ shiftArt(unsigned list);

static void beginAction(void){
    setPose(0);
    sprites();
    REG(0xd015)=faceEnable|(departed?0:60);
    memcpy((void*)0x6e00,(void*)0xc600,128);
    REG(0xd01c)=51;
}
static void finishAction(void){
    REG(0xd015)=faceEnable|(departed?0:60);
    REG(0xd01c)=48;
    REG(0xd028)=0;
    memcpy((void*)0xc600,(void*)0x6e00,128);
    oldX=NONE;
    sprites();
    REG(0xd015)=faceEnable|(departed?0:60);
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
static void shake(u8 stick);
static void interact(void){
    if(verb==SHOVE && target==PALM) shake(0);
    else if(verb==PICK && (target==TWIG || target==GLASS || target==NUT))
        gesture(KNEEL_POSE);
    else if(verb==PICK && target==POLE) gesture(REACH_POSE);
    else if(verb==GIVE && item && spots[target].verb==TALK)
        gesture(target==BIRD?UP_POSE:REACH_POSE);
}

/* Props borrow the pointer and shadow. X is in multicolour pixels. */
static void prop(u8 slot,u8 image,u8 ink){
    memcpy((void*)(0xc600+64u*slot),(const void*)(0xae00+64u*image),64);
    REG(0xd027+slot)=ink;
}
static void place(u8 slot,u8 x,u8 y){
    u8 bit=slot+1;
    REG(0xd000+2*slot)=24+2*x;
    REG(0xd001+2*slot)=50+y;
    if(x>=116) REG(0xd010)|=bit;
    else REG(0xd010)&=~bit;
    REG(0xd015)|=bit;
}
static void shake(u8 stick){
    u8 i;
    beginAction();
    stance(HALF_POSE);holdPose(5);
    stance(stick?UP_POSE:REACH_POSE);
    if(stick){
        prop(0,BRANCH,7);
        place(0,121,67);
    }
    for(i=0;i<6;i++){
        shiftArt(SWAY);
        holdPose(3+i);
    }
    finishAction();
}
static void dropNut(void){
    /* Accelerate towards his shoe, bounce off it, then roll to a stop. */
    static const u8 path[][2]={
        {129,31},{129,32},{129,34},{128,38},{128,43},{127,50},
        {126,59},{124,69},{122,80},{119,92},{116,102},{117,96},
        {118,93},{119,94},{120,98},{120,104},{119,102},{119,104}
    };
    u8 i;
    shake(1);
    beginAction();
    patch(BARE_PALM);
    prop(0,NUT_IMG,8);
    for(i=0;i<sizeof(path)/2;i++){
        place(0,path[i][0],path[i][1]);
        if(i==10) stance(BEND_POSE);
        holdPose(i==10?6:2);
    }
    finishAction();
}
static void dismissLine(void){
    /* The previous line has been acknowledged. Hide its Fire prompt. */
    memset(SCREEN+BASE,32,400);
}
static void scuttle(void){
    u8 i,x,y;
    dismissLine();
    beginAction();
    stance(BEND_POSE);
    prop(1,NUT_IMG,8);
    for(i=0;i<8;i++){
        place(1,66+(i>>1),92-2*i);
        holdPose(3);
    }
    /* Cover the bitmap crab before erasing it, even if the patch
       takes us across the raster line that displays its claws. */
    prop(0,RUN0,2);
    place(0,67,84);
    patch(NO_CRAB);
    /* Face the fleeing crab from the normal right-facing stance. */
    for(i=0;i<4;i++) SCREEN[1018+i]=204+i;
    for(i=0;i<44;i++){
        x=67+2*i;
        y=84+(i<20?i:20)+(i&1);
        if(i) prop(0,RUN0+(i&1),2);
        place(0,x,y);
        place(1,x+3,y-6);
        holdPose(2);
    }
    finishAction();
}
static void unlock(void){
    u8 i;
    beginAction();
    stance(BEND_POSE);
    patch(UNLOCK);
    prop(0,PADLOCK,7);
    prop(1,LINK,12);
    for(i=0;i<10;i++){
        place(0,3,88+(i*i>>2));
        place(1,1+i,85+2*i);
        holdPose(3);
    }
    finishAction();
}
static void rockBoat(void){
    u8 i;
    beginAction();
    stance(BEND_POSE);
    for(i=0;i<2;i++){
        shiftArt(ROCK);holdPose(7-i);
        shiftArt(ROCK);holdPose(3);
        shiftArt(ROLL);holdPose(6-i);
        shiftArt(ROLL);holdPose(3);
    }
    finishAction();
}

static void jig(void){
    u8 i;
    dismissLine();
    beginAction();
    patch(WARM_FEET);
    for(i=0;i<3;i++){
        /* Keep the high-resolution face registered to the bitmap body. */
        shiftArt(HOP);REG(0xd00d)-=2;holdPose(3);
        shiftArt(HOP);shiftArt(LEAP);REG(0xd00d)-=2;holdPose(5);
        shiftArt(LEAP);shiftArt(HOP);REG(0xd00d)+=2;holdPose(3);
        shiftArt(HOP);REG(0xd00d)+=2;holdPose(5);
    }
    finishAction();
}
static void feed(void){
    u8 i;
    beginAction();
    stance(UP_POSE);
    prop(0,COOKIE,7);
    for(i=0;i<6;i++){
        place(0,88+i,58-4*i);
        holdPose(2);
    }
    prop(1,DUST,7);
    for(i=0;i<3;i++){
        shiftArt(PECK);
        place(1,93,40);
        holdPose(4);
        shiftArt(PECK);
        /* Bite a row off the biscuit on each dip. */
        memset((void*)(0xc600+3*i),0,3);
        place(1,93,44);
        holdPose(4);
        REG(0xd015)&=253;
    }
    finishAction();
}
static u8 stampDue;
static void stamp(void){
    u8 i;
    dismissLine();
    beginAction();
    prop(1,PAPER,1);
    place(1,118,63);
    prop(0,SEAL,2);
    for(i=0;i<6;i++){
        place(0,118,50+(i*i>>2));
        holdPose(3);
    }
    place(0,118,58);holdPose(5);
    place(0,118,52);holdPose(4);
    prop(0,SEAL_MARK,2);
    place(0,121,65);holdPose(10);
    finishAction();
}
