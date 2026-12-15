#include <string.h>
typedef unsigned char u8;
#define REG(a) (*(volatile u8 *)(a))
#define SCREEN ((u8*)0xc000)
#define COLOR ((u8*)0xd800)
#define BASE 560
extern const u8 rooms[];
extern volatile u8 frame, song;
void setup(void);

enum { BEACH, DOCK, PUB, SHOP, WOODS };
enum { LOCK, BOAT, SEA, CRAB, GLASS, TWIG, FOREST, NUT, PALM, PORT,
       SHORE, BAR, STORE, WATER, POLE, CLERK, CAPTAIN, OUT, BIRD, MOLLY,
       EXIT, MERCHANT, BACK, HERMIT, END };
enum { LOOK, TAKE, TALK, GO, PUSH, ASK, DUEL, OPEN, SEARCH, READ,
       STICK, COCONUT, BOTTLE, CORK, NOTE, ROD, BOOT, COIN, FORM, SIGNED,
       BISCUIT, KEY, OARS, COMPASS, COUNT };
enum { TITLE, PLAY, BATTLE, WON };
typedef struct { char *name; u8 x,y,verb; } Spot;
static const Spot spots[] = {
 {"padlock",5,83,LOOK},{"rowboat",29,78,PUSH},{"sea",32,50,LOOK},
 {"crab",74,86,LOOK},{"bottle",81,88,TAKE},{"driftwood",101,99,TAKE},
 {"jungle path",102,56,GO},{"coconut",120,96,TAKE},{"palm tree",132,21,LOOK},
 {"docks",153,73,GO},{"beach",4,75,GO},{"rusty anchor",28,34,GO},
 {"quibble's curios",84,43,GO},{"harbour",95,104,LOOK},
 {"fishing rod",109,53,TAKE},{"pruitt",129,48,TALK},
 {"hardtack",35,47,TALK},{"docks",67,43,GO},{"parrot",89,31,TALK},
 {"molly",132,42,TALK},{"docks",14,40,GO},{"mr quibble",111,44,TALK},
 {"beach",43,51,GO},{"barnaby",90,51,TALK}
};
static const u8 first[]={LOCK,SHORE,CAPTAIN,EXIT,BACK,END};
static char *places[]={"barnacle bay","the docks","rusty anchor","curios","jungle"};
static char *verbs[]={"look","pick up","talk","walk","push","ask about hardtack",
 "boast battle","open bottle","search boot","read note","stick","coconut","bottle",
 "cork","note","rod","boot","doubloon","form 7-b","signed form","biscuit","key","oars","compass"};
static char *boasts[]={
 "i once wrestled a sea serpent with my bare hands!",
 "grown men tremble at the very sound of my name!",
 "my ship is the fastest vessel on the seven seas!"};
static char *answers[]={
 "it was a garden hose. the hose won!",
 "they're trying so hard not to laugh!",
 "pity it spends its time running away.",
 "oh yeah? well... so's your face!",
 "my mum says i'm very brave.",
 "nice hat, though."};
static u8 room,target,mode,choice,count,options[COUNT],roundNo,seed;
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
    u8 r=5,c=1,n;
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
static void picture(u8 id){
    const u8 *src=rooms+5600u*id;
    REG(0xd015)=0;
    memcpy((void*)0xe000,src,4480);
    memcpy(SCREEN,src+4480,560);
    memcpy(COLOR,src+5040,560);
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
static void move(u8 right){
    do {
        if(right){
            if(++target==first[room+1]) target=first[room];
        } else {
            if(target==first[room]) target=first[room+1];
            --target;
        }
    } while(hidden());
    choice=0;
}
static void visit(u8 id){
    room=id;
    song=id+1;
    target=first[id];
    if(hidden()) move(1);
    picture(id);
    line="left/right selects a target. up/down changes the action. fire to do it.";
    if(id==PUB){
        heard=1;
        line="hardtack: who dares face me in a boast battle? the prize is my compass!";
    }
}
static void menu(void){
    u8 i,k;
    count=0;
    if(mode==BATTLE){
        for(i=0;i<6;i++){
            k=(seed+i)%6;
            if(k>=3 || known[k]) options[count++]=k;
        }
        return;
    }
    options[count++]=spots[target].verb;
    if(target==CAPTAIN && rules && !bag[COMPASS]) options[count++]=DUEL;
    if(target==HERMIT && heard) options[count++]=ASK;
    if(options[0]!=LOOK) options[count++]=LOOK;
    if(bag[BOTTLE]) options[count++]=OPEN;
    if(bag[BOOT] && !empty) options[count++]=SEARCH;
    if(bag[NOTE]) options[count++]=READ;
    if(options[0]!=GO){
        for(i=STICK;i<COUNT;i++)
            if(bag[i] && i!=BOTTLE && i!=NOTE) options[count++]=i;
    }
}
static void draw(void){
    u8 a,i,x;
    unsigned px;
    memset(SCREEN+BASE,32,440);
    REG(0xd015)=0;
    if(mode==TITLE || mode==WON){
        put(1,8,7,"escape from barnacle bay");
        if(mode==TITLE){
            put(3,2,3,"fennimore pike, cook, gilded gull");
            say("i dozed off in our dinghy. the rope came loose. my crew sailed off with my secret chowder recipe! i've got my apron and my wits. mostly the apron.");
            put(10,6,13,"joystick 2   *   fire to play");
        } else {
            put(3,5,3,"you escaped!  the end... or is it?");
            say("compass aglow, i row into the fog after the gilded gull and my chowder recipe. barnaby's feet are warm. the crab is very happy with its coconut.");
            put(10,9,13,"fire to play again");
        }
        return;
    }
    menu();
    a=options[choice];
    if(mode==BATTLE){
        put(0,1,7,"boast battle   /   captain hardtack");
        put(2,1,3,"<");
        put(2,2,13,answers[a]);
        put(2,38,3,">");
        say(boasts[roundNo]);
        put(9,1,7,"* * *");
        put(9,1+2*roundNo,13,"+");
        put(9,11,3,"choose a reply, then fire");
        return;
    }
    px=20+2u*spots[target].x;
    REG(0xd000)=px;
    REG(0xd010)=px>>8;
    REG(0xd001)=43+spots[target].y;
    REG(0xd015)=1;
    put(0,1,7,places[room]);
    put(0,16,3,"<");
    put(0,18,1,spots[target].name);
    put(0,38,3,">");
    put(2,1,3,"+/-");
    if(a>=STICK) put(2,5,13,spots[target].verb==TALK?"give":"use");
    put(2,a>=STICK?10:5,13,verbs[a]);
    put(2,31,7,"[fire]");
    say(line);
    put(8,1,3,"bag");
    x=6;
    a=8;
    for(i=STICK;i<COUNT;i++) if(bag[i]){
        if(x+strlen(verbs[i])>39){ x=6; ++a; }
        put(a,x,15,verbs[i]);
        x+=strlen(verbs[i])+2;
    }
}
