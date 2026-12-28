/* Load a room, apply persistent bitmap changes and hide collected objects. */
/* Each record has a cell offset, eight bitmap bytes and two inks. */
enum { UNLOCK, PATCH_HULL, NO_CRAB, NO_BOTTLE, NO_STICK, BARE_PALM,
       NO_ROD, WARM_FEET, FALLEN, NO_NUT, LAUNCHED };
static void patch(u8 index){
    const u8 *p=changes;
    unsigned cell;
    u8 n;
    while(index--) p+=1+12u*(*p);
    n=*p++;
    while(n--){
        cell=p[0]+256u*p[1];
        memcpy((u8*)0xe000+cell*8,p+2,8);
        SCREEN[cell]=p[10];
        COLOR[cell]=p[11];
        p+=12;
    }
}
static void updateObjects(void){
    setPose(0);
    if(room==BEACH){
        if(freeBoat) patch(UNLOCK);
        if(plug) patch(PATCH_HULL);
        if(gone) patch(bag[BOTTLE] || bag[NOTE]?NO_BOTTLE:NO_CRAB);
        if(bag[STICK]) patch(NO_STICK);
        if(down){
            patch(BARE_PALM);
            patch(bag[COCONUT] || gone?NO_NUT:FALLEN);
        }
    }
    if(room==DOCK && bag[ROD]) patch(NO_ROD);
    if(room==WOODS && happy) patch(WARM_FEET);
}
#include "data/faces.h"
static u8 faceEnable,faceHigh;
static void picture(u8 id){
    const u8 *f=faceRegs[id];
    u8 i;
    REG(0xd015)=0;
    loadRoom(id==ISLAND?11:id);
    faceEnable=f[0];faceHigh=f[1];
    for(i=0;i<4;i++) REG(0xd00c+i)=f[2+i];
    SCREEN[1022]=30;SCREEN[1023]=31;
    REG(0xd02d)=0;REG(0xd02e)=0;
    pose=0;
}
static u8 hidden(u8 spot){
    switch(spot){
    case LOCK:return freeBoat;
    case TWIG:return bag[STICK];
    case NUT:return !down || bag[COCONUT] || gone;
    case CRAB:return gone;
    case GLASS:return bag[BOTTLE] || bag[NOTE];
    case POLE:return bag[ROD];
    }
    return 0;
}
