/* Map a walking pose and the cursor to VIC-II sprite slots. */
extern const u8 depthRows[];
extern u8 heroPage;
void __fastcall__ clipHero(const u8 *rows);

static u8 oldX=NONE;
static u8 heroBase(void){
    static u8 oldY,oldBase,oldMouth;
    u8 base=(left?7:0)+(moving?1+stride/4:0);
    base=base<12?204+4*base:16+4*(base-12);
    if(room!=BEACH || hx<117 || hy>109 || (hx>140 && hy>105)) return base;
    /* Pointer movement also calls sprites(). Reuse the clipped pose. */
    if(hx!=oldX || hy!=oldY || base!=oldBase || (pose&CHEF_TALK)!=oldMouth){
        oldMouth=pose&CHEF_TALK;
        oldX=hx;oldY=hy;oldBase=base;
        heroPage=0xc0+(base>>2);
        clipHero(depthRows+74u*(hx-117)+(hy-78));
    }
    return 26;
}
#include "data/mapchef.h"
static u8 mapPose;
static void sprites(void){
    u8 i,base,msb=0;
    unsigned px=16+2u*cx;
    if(departed){
        REG(0xd010)=faceHigh;
        REG(0xd015)=faceEnable;
        return;
    }
    REG(0xd000)=px;REG(0xd002)=px+1;
    REG(0xd001)=43+cy;REG(0xd003)=44+cy;
    if(px>=256) msb=3;
    REG(0xd027)=hover==NONE?1:7;
    px=12+2u*hx;
    if(px>=256) msb|=60;
    REG(0xd010)=msb|faceHigh;
    if(room==ISLAND){
        /* White hat and apron on sprite 2, multicolor body on 4. */
        i=2*left+(moving && (stride&4));
        if(i!=mapPose){
            mapPose=i;
            memcpy((void*)0xc780,mapChef[i],128);
        }
        SCREEN[1018]=30; SCREEN[1020]=31;
        REG(0xd004)=REG(0xd008)=px;
        REG(0xd005)=REG(0xd009)=35+hy;
        REG(0xd015)=mode==SPEECH?20:23;
        return;
    }
    base=heroBase();
    for(i=0;i<4;i++){
        SCREEN[1018+i]=base+i;
        REG(0xd004+i*2)=px;
        REG(0xd005+i*2)=9+hy+21*(i&1);
    }
    /* Sprites 0 and 1 are the crosshair and shadow. */
    REG(0xd015)=faceEnable|((mode==TITLE || mode==SPEECH)?60:63);
}
