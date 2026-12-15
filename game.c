#include <string.h>
typedef unsigned char u8;
#define REG(a) (*(volatile u8 *)(a))
#define SCREEN ((u8*)0xc000)
#define COLOR ((u8*)0xd800)
#define BASE 560
extern const u8 rooms[], changes[];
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
            put(3,3,3,"you escaped!  the end... or is it?");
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
    put(2,1,3,"^"); put(2,3,3,"v");
    if(a>=STICK) put(2,5,13,spots[target].verb==TALK?"give":"use");
    put(2,a>=STICK?10:5,13,verbs[a]);
    put(2,31,7,"[fire]");
    say(line);
    put(9,1,3,"bag");
    x=6;
    a=9;
    for(i=STICK;i<COUNT;i++) if(bag[i]){
        if(x+strlen(verbs[i])>39){ x=6; ++a; }
        put(a,x,15,verbs[i]);
        x+=strlen(verbs[i])+2;
    }
}
static char *act(u8 a){
    if(a==OPEN){
        bag[BOTTLE]=0; bag[NOTE]=bag[CORK]=1;
        return "i pull out the cork and shake the note free.";
    }
    if(a==READ){
        known[2]=1;
        return "boasting for beginners, lesson 3. a fast ship? pity it spends all its time running away.";
    }
    if(a==SEARCH){
        empty=bag[COIN]=1;
        return "i tip the boot upside down. out falls a gold doubloon!";
    }
    if(a==GO){
        visit(target==FOREST?WOODS:target==BAR?PUB:target==STORE?SHOP:
              target==SHORE||target==BACK?BEACH:DOCK);
        return line;
    }
    if(a==LOOK){
        switch(target){
        case CAPTAIN:return "a big hat. an even bigger opinion of himself.";
        case MOLLY:return "she runs the rusty anchor. even the captain calls her ma'am.";
        case BIRD:return "a scruffy parrot. he keeps looking at my pockets.";
        case CLERK:return "a man who looks like he was born holding a rubber stamp.";
        case MERCHANT:return "a biscuit jar and a compass. i hope that's the price of the shop.";
        case HERMIT:return happy?"two boots and a grin.":"one bare foot. no wonder he's grumpy.";
        case FOREST:return "a muddy path into the jungle.";
        case BAR:return "the rusty anchor. i can hear someone bragging from here.";
        case STORE:return "quibble's curios. even the sign looks expensive.";
        case PORT:return "a wooden sign points to the docks.";
        case SHORE:case BACK:return "back to my dinghy on the beach.";
        case EXIT:case OUT:return "the door leads back to the docks.";
        }
    }
    if(a>=STICK){
        if(target==BOAT && a==STICK) return "row with a stick? bold. stupid, but bold.";
        if(target==SEA && a==ROD) return "nothing bites in these shallows. i need deeper water.";
        if(target==CRAB && a==STICK) return "i poke the crab. the crab pokes back. harder.";
        if(!((target==BOAT && a==CORK) || (target==LOCK && a==KEY) ||
             (target==PALM && a==STICK) || (target==CRAB && a==COCONUT) ||
             (target==WATER && a==ROD) || (target==CLERK && (a==FORM || a==SIGNED)) ||
             (target==HERMIT && (a==BOOT || a==FORM)) ||
             (target==MERCHANT && a==COIN) || (target==BIRD && a==BISCUIT)))
            return "that won't work.";
    }
    switch(target){
    case SEA:return "fog so thick you could spread it on toast. i'll need a compass.";
    case TWIG:
        if(a==TAKE){bag[STICK]=1;return "every adventurer needs a good stick.";}
        return "driftwood. a little long for a spoon.";
    case PALM:
        if(down) return "nothing else to knock down. except my dignity.";
        if(a==STICK){down=1;return "thwack! a coconut lands on my foot.";}
        return "a coconut clings on, just out of reach.";
    case NUT:
        if(a==TAKE){bag[COCONUT]=1;return "one coconut, slightly dented by my foot.";}
        return "lunch for something with claws.";
    case CRAB:
        if(a==COCONUT){bag[a]=0;gone=1;return "he scuttles off with his prize. the bottle is mine!";}
        return "a hungry little guard with two very sharp opinions.";
    case GLASS:
        if(!gone) return "yeowch! the crab won't let me near it.";
        if(a==TAKE){bag[BOTTLE]=1;return "got it! there's a note inside.";}
        return "a corked bottle.";
    case POLE:
        if(a==TAKE){bag[ROD]=1;return "pruitt: thirty years, never caught a single fish. only junk.";}
        return "someone left a rod here.";
    case WATER:
        if(a==ROD && !fished){fished=bag[BOOT]=1;return "a bite! i reel in... a left boot. something rattles inside.";}
        return "deep harbour water. full of junk.";
    case CLERK:
        if(bag[OARS]) return "pruitt: you have your oars. why do you still have me?";
        if(a==SIGNED){
            bag[a]=0; bag[KEY]=bag[OARS]=1;
            return "ka-chunk! approved! here's your key and your oars. shoo.";
        }
        if(a==TALK || a==FORM){
            bag[FORM]=1;
            return "pruitt: dinghy impounded! get form 7-b signed by our senior resident, barnaby in the jungle. then you get the key and oars.";
        }
        break;
    case HERMIT:
        if(a==BOOT){
            happy=1;bag[a]=0;
            if(!empty){empty=bag[COIN]=1;return "me boot! warm toes at last! there's a doubloon in here. take it, lad.";}
            return "me beautiful left boot! warm toes at last!";
        }
        if(!happy) return "barnaby: lost me left boot in the harbour. can't sign a thing with me foot freezin'!";
        if(a==FORM){bag[a]=0;bag[SIGNED]=1;return "scribble. smudge. lick. there, that's me mark.";}
        if(a==ASK){known[0]=1;return "hardtack wrestled a sea serpent? i was there, lad. it was a garden hose, and the hose won!";}
        return "barnaby: ninety-seven years here and i've never had warmer toes!";
    case MERCHANT:
        if(a==COIN){bag[a]=0;bag[BISCUIT]=1;return "quibble: one biscuit. no refunds. especially after chewing.";}
        heard=1;
        return "quibble: compass, 500 doubloons. or beat hardtack for his. biscuits, one doubloon each.";
    case MOLLY:return "molly: for good comebacks try old barnaby. or feed my parrot. he repeats everything.";
    case BIRD:
        if(a==BISCUIT){bag[a]=0;known[1]=1;}
        return known[1]?"squawk! men tremble at my name! they're trying so hard not to laugh! ha ha ha!":"squawk! cracker! cracker!";
    case CAPTAIN:
        if(bag[COMPASS]) return "beaten by a cook! molly, another round!";
        if(a==DUEL){
            mode=BATTLE;song=6;roundNo=0;seed=frame%6;
            return "";
        }
        rules=1;
        return "hardtack: cut down all three boasts and my compass is yours! choose boast battle when you're ready, cook.";
    case LOCK:
        if(a==KEY){freeBoat=1;bag[a]=0;return "click! the chain clatters to the sand.";}
        return "locked tight. the dockmaster's seal.";
    case BOAT:
        if(a==CORK){plug=1;bag[a]=0;return "a perfect fit! well... a fit.";}
        if(!plug) return "a hole in the hull. i'd sink before i got my socks wet.";
        if(!freeBoat) return "somebody really doesn't want me taking my own boat. it's padlocked.";
        if(!bag[OARS]) return "i need oars.";
        if(!bag[COMPASS]) return "in that fog i'd row in circles. i need a compass.";
        if(a==PUSH){mode=WON;song=7;}
        return "barnacle bay... it's been damp.";
    }
    return a==LOOK?spots[target].name:"that won't work.";
}
static void fire(void){
    u8 a;
    if(mode==TITLE){mode=PLAY;visit(BEACH);return;}
    if(mode==WON){
        memset(bag,0,COUNT);memset(known,0,3);
        down=gone=fished=empty=happy=heard=rules=plug=freeBoat=0;
        mode=TITLE;song=0;picture(BEACH);return;
    }
    a=options[choice];
    choice=0;
    if(mode==BATTLE){
        if(a!=roundNo) line="har har! my grandmother has better comebacks. and she's a ship's figurehead. come back when you've got some real ones!";
        else if(++roundNo<3){seed=(seed+2)%6;return;}
        else {
            bag[COMPASS]=1;
            line="impossible... beaten by a cook?! take the compass. may it point you far, far away from me!";
        }
        mode=PLAY;song=3;
    } else {
        line=act(a);
        updateObjects();
        if(hidden()) move(1);
    }
}
int main(void){
    u8 old=31,j,last;
    setup();
    picture(BEACH);
    draw();
    for(;;){
        last=frame;
        while(last==frame){}
        j=~REG(0xdc00)&31;
        if(j && !old){
            if(j&16) fire();
            else if(mode==PLAY && (j&12)){
                move(j&8);
                line="up/down to browse actions. fire to select.";
            } else if(mode==PLAY || mode==BATTLE){
                if(j&10) choice=(choice+1)%count;
                else choice=choice?choice-1:count-1;
            }
            draw();
        }
        old=j;
    }
    return 0;
}
