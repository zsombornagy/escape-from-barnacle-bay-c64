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
enum { GIVE, PICK, USE, UNCORK, EXAMINE, SHOVE, CLOSE, SPEAK, WALK };
#define NONE 255
#define BUTTON 32
#define POCKET 48
static char *labels[]={"give","pick up","use","open","look at","push","close","talk to","walk to"};
static const u8 columns[]={0,6,14};
static const u8 floors[]={78,83,91,91,86}, bottoms[]={116,100,116,116,116};
static u8 cx=80,cy=56,hx,hy,dx,dy,left,stride,moving;
static u8 verb=WALK,item,hover=NONE,slots[10],pending,chat;

static u8 hit(void){
    u8 i,r;
    const Spot *s;
    if(mode==BATTLE || mode==CHAT){
        if(cy<152) return NONE;
        i=(cy-152)>>3;
        return i<count?i:NONE;
    }
    if(cy<120){
        for(i=first[room],s=spots+i;i<first[room+1];i++,s++){
            if(cx>=s->l && cx<=s->r && cy>=s->t && cy<=s->b){
                target=i;
                if(!hidden()) return i;
            }
        }
    } else if(cy>=156){
        if(cx<84){
            r=(cy-156)>>4;
            return BUTTON+r*3+(cx<22?0:cx<54?1:2);
        }
        i=((cy-160)>>3)*2+(cx>=122);
        if(cy>=160 && slots[i]) return POCKET+slots[i];
    }
    return NONE;
}
static void sprites(void){
    u8 i,base,msb=0;
    unsigned px=16+2u*cx;
    REG(0xd000)=px;REG(0xd002)=px+1;
    REG(0xd001)=43+cy;REG(0xd003)=44+cy;
    if(px>=256) msb=3;
    REG(0xd027)=hover==NONE?1:7;
    px=12+2u*hx;
    if(px>=256) msb|=60;
    REG(0xd010)=msb;
    base=(left?7:0)+(moving?1+stride/4:0);
    base=base<12?204+4*base:16+4*(base-12);
    for(i=0;i<4;i++){
        SCREEN[1018+i]=base+i;
        REG(0xd004+i*2)=px;
        REG(0xd005+i*2)=9+hy+21*(i&1);
    }
    REG(0xd015)=63;
}
static void visit(u8 id){
    static const u8 start[]={56,8,66,15,8};
    hx=start[id];hy=bottoms[id]-6;
    if(id==BEACH && room==DOCK) hx=150;
    if(id==BEACH && room==WOODS){hx=102;hy=81;}
    if(id==DOCK && room==PUB) hx=29;
    if(id==DOCK && room==SHOP) hx=85;
    room=id;
    left=hx>100;
    song=id+1;
    picture(id);
    updateObjects();
    line="choose a verb, then click in the scene. use or give? pick an item first.";
    if(id==PUB){
        heard=1;
        line="hardtack: who dares face me in a boast battle? the prize is my compass!";
    }
}
static void sentence(void){
    u8 col=1;
    memset(SCREEN+BASE,32,40);
    put(0,col,3,labels[verb]);col+=strlen(labels[verb])+1;
    if(item){
        put(0,col,7,verbs[item]);col+=strlen(verbs[item])+1;
        put(0,col,3,verb==GIVE?"to":"with");col+=verb==GIVE?3:5;
    }
    if(hover<END) put(0,col,1,spots[hover].name);
    else if(hover>=POCKET && hover!=NONE) put(0,col,1,verbs[hover-POCKET]);
}
static void panel(void){
    u8 i,n=0,x,y;
    memset(slots,0,sizeof(slots));
    for(i=0;i<9;i++)
        put(5+2*(i/3),columns[i%3],verb==i?7:13,labels[i]);
    for(i=STICK;i<COUNT;i++) if(bag[i]){
        slots[n]=i;
        x=n&1?31:21;y=5+(n>>1);
        SCREEN[BASE+40*y+x]=64+i-STICK;
        COLOR[BASE+40*y+x]=7;
        put(y,x+1,item==i?7:15,verbs[i]);
        ++n;
    }
    say(line);
    hover=hit();
    sentence();
}
