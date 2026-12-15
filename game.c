#include <string.h>
typedef unsigned char u8;
#define REG(a) (*(volatile u8 *)(a))
#define SCREEN ((u8*)0xc000)
#define COLOR ((u8*)0xd800)
#define BASE 600
extern const u8 hero[], icons[], changes[];
extern volatile u8 frame, song;
void setup(void);
void __fastcall__ loadRoom(u8 id);

enum { BEACH, DOCK, PUB, SHOP, WOODS };
enum { LOCK, BOAT, SEA, CRAB, GLASS, TWIG, FOREST, NUT, PALM, PORT,
       SHORE, BAR, STORE, WATER, POLE, CLERK, CAPTAIN, OUT, BIRD, MOLLY,
       EXIT, MERCHANT, BACK, HERMIT, END };
enum { LOOK, TAKE, TALK, GO, PUSH, ASK, DUEL, OPEN, SEARCH, READ,
       STICK, COCONUT, BOTTLE, CORK, NOTE, ROD, BOOT, COIN, FORM, SIGNED,
       BISCUIT, KEY, OARS, COMPASS, COUNT };
enum { TITLE, PLAY, BATTLE, WON, CHAT };
/* Horizontal coordinates in double pixels, vertical in raster lines.
   Bounds followed by the point where Fennimore stands to interact. */
typedef struct { char *name; u8 l,t,r,b,x,y,verb; } Spot;
static const Spot spots[] = {
 {"padlock",0,81,9,101,12,101,LOOK},
 {"rowboat",7,77,52,99,54,99,PUSH},
 {"sea",0,43,86,76,55,80,LOOK},
 {"crab",68,85,78,102,64,104,LOOK},
 {"bottle",79,87,85,105,70,104,TAKE},
 {"driftwood",92,102,110,115,100,114,TAKE},
 {"jungle path",91,48,113,80,102,79,GO},
 {"coconut",116,100,125,114,113,109,TAKE},
 {"palm tree",119,19,142,113,117,109,LOOK},
 {"docks",145,72,159,119,154,102,GO},
 {"beach",0,70,10,106,6,91,GO},
 {"rusty anchor",19,28,39,82,29,85,GO},
 {"quibble's curios",76,44,94,83,85,85,GO},
 {"harbour",0,102,159,119,75,100,LOOK},
 {"fishing rod",103,49,114,86,102,90,TAKE},
 {"pruitt",115,39,146,82,113,92,TALK},
 {"hardtack",27,48,45,86,56,98,TALK},
 {"docks",56,32,77,87,66,93,GO},
 {"parrot",80,27,94,51,84,93,TALK},
 {"molly",124,42,141,74,121,93,TALK},
 {"docks",4,32,23,91,15,94,GO},
 {"mr quibble",105,46,121,75,96,94,TALK},
 {"beach",0,71,11,119,6,99,GO},
 {"barnaby",82,52,98,98,75,98,TALK}
};
static const u8 first[]={LOCK,SHORE,CAPTAIN,EXIT,BACK,END};

static char *verbs[]={"look","pick up","talk","walk","push","ask about hardtack",
 "boast battle","open bottle","search boot","read note","stick","coconut","bottle",
 "cork","note","rod","boot","doubloon","form 7-b","signed form","biscuit","key","oars","compass"};
static char *answers[]={
 "it was a garden hose. the hose won!",
 "they're trying so hard not to laugh!",
 "pity it spends its time running away.",
 "oh yeah? well... so's your face!",
 "my mum says i'm very brave.",
 "nice hat, though."};
static u8 room,target,mode,count,options[COUNT],roundNo,seed;
static u8 bag[COUNT],known[3],down,gone,fished,empty,happy,heard,rules,plug,freeBoat;
static char *line;

static void put(u8 row,u8 col,u8 ink,const char *s){
    unsigned p=BASE+40*row+col;
    while (*s && p<1000){
        SCREEN[p]=*s++ & 63;
        COLOR[p++]=ink;
    }
}
static void say(char *s){
    u8 r=mode==PLAY?1:4,c=1,n;
    char word[40];
    while (*s){
        n=0;
        while (*s && *s!=' ') word[n++]=*s++;
        if (*s) ++s;
        word[n]=0;
        if(c+n>39){ ++r; c=1; }
        put(r,c,1,word);
        c+=n+1;
    }
}
/* Each record has a cell offset, eight bitmap bytes and two inks. */
enum { UNLOCK, PATCH_HULL, NO_CRAB, NO_BOTTLE, NO_STICK, BARE_PALM,
       NO_ROD, WARM_FEET, FALLEN, NO_NUT };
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
static void picture(u8 id){
    const u8 *src=(const u8*)0x6000;
    REG(0xd015)=0;
    loadRoom(id);
    memcpy((void*)0xe000,src,4800);
    memcpy(SCREEN,src+4800,600);
    memcpy(COLOR,src+5400,600);
}
static u8 hidden(void){
    switch(target){
    case LOCK:return freeBoat;
    case TWIG:return bag[STICK];
    case NUT:return !down || bag[COCONUT] || gone;
    case CRAB:return gone;
    case GLASS:return bag[BOTTLE] || bag[NOTE];
    case POLE:return bag[ROD];
    }
    return 0;
}
