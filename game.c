#include <string.h>
typedef unsigned char u8;
#define REG(a) (*(volatile u8 *)(a))
#define SCREEN ((u8*)0xc000)
#define COLOR ((u8*)0xd800)
#define BASE 600
#define NONE 255
extern const u8 hero[], icons[], changes[];
extern volatile u8 frame, song;
void setup(void);
void showPanel(void);
void __fastcall__ loadRoom(u8 id);

enum { BEACH, DOCK, PUB, SHOP, WOODS };
enum { LOCK, BOAT, SEA, CRAB, GLASS, TWIG, FOREST, NUT, PALM, PORT,
       SHORE, BAR, STORE, WATER, POLE, CLERK, BARREL, GULL,
       CAPTAIN, OUT, BIRD, MOLLY, DARTS, GROG, COUNTER, TABLE,
       EXIT, MERCHANT, HEAD, FISH, JAR, CASE, SHELVES,
       BACK, HERMIT, HUT, SIGN, END };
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
 {"barrel",97,68,106,88,97,90,LOOK},
 {"seagull",149,38,159,61,143,93,LOOK},
 {"hardtack",25,43,47,86,56,98,TALK},
 {"docks",56,32,77,87,66,93,GO},
 {"parrot",80,27,94,51,84,93,TALK},
 {"molly",123,38,141,74,121,93,TALK},
 {"dartboard",14,26,27,46,22,102,LOOK},
 {"grog",105,19,159,52,120,93,LOOK},
 {"counter",101,67,159,91,120,93,LOOK},
 {"table",14,78,50,98,56,98,LOOK},
 {"docks",4,32,23,91,15,94,GO},
 {"mr quibble",104,43,121,75,96,94,TALK},
 {"shrunken head",67,33,76,46,70,94,LOOK},
 {"swordfish",101,11,142,42,120,94,LOOK},
 {"biscuit jar",83,53,96,72,90,94,LOOK},
 {"glass case",122,54,144,72,127,94,LOOK},
 {"shelves",29,10,96,62,60,94,LOOK},
 {"beach",0,71,11,119,6,99,GO},
 {"barnaby",82,46,98,98,75,98,TALK},
 {"hut",100,17,152,83,125,87,LOOK},
 {"sign",31,50,55,85,43,90,LOOK}
};
static const u8 first[]={LOCK,SHORE,CAPTAIN,EXIT,BACK,END};

static char *verbs[]={"look","pick up","talk","walk","push","ask about hardtack",
 "boast battle","open bottle","search boot","read note","stick","coconut","bottle",
 "cork","note","rod","boot","doubloon","form 7-b","signed","biscuit","key","oars","compass"};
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
extern volatile u8 talking,syllables[];
static u8 speaker=NONE;
static void speak(const char *text){
    u8 pitch,n=0,c,letters=0;
    switch(speaker){
        case CAPTAIN: pitch=14; break;
        case HERMIT: pitch=18; break;
        case CLERK: pitch=22; break;
        case MERCHANT: pitch=28; break;
        case MOLLY: pitch=34; break;
        case BIRD: pitch=46; break;
        default: pitch=25;
    }
    talking=0;
    while(*text && n<31){
        c=*text++;
        if(c=='.' || c==',' || c=='!' || c=='?'){
            if(n && syllables[n-1]) syllables[n++]=0;
            letters=0;
        } else if(c!=' '){
            if(!letters) syllables[n++]=pitch+(c&7);
            if(++letters==3) letters=0;
        }
    }
    syllables[n]=255;
    talking=1;
    speaker=NONE;
}
static u8 *chars=SCREEN,*inks=COLOR;

static void put(u8 row,u8 col,u8 ink,const char *s){
    unsigned p=BASE+40*row+col;
    while (*s && p<1000){
        chars[p]=*s++ & 63;
        inks[p++]=ink;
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
    REG(0xd015)=0;
    loadRoom(id);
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
enum { GIVE, PICK, USE, UNCORK, EXAMINE, SHOVE, CLOSE, SPEAK, WALK };
#define BUTTON 40
#define POCKET 50
static char *labels[]={"give","pick up","use","open","look at","push","close","talk to","walk to"};
static const u8 columns[]={0,6,14};
static const u8 floors[]={78,83,91,91,86}, bottoms[]={116,100,116,116,116};
static u8 cx=80,cy=56,hx,hy,dx,dy,left,stride,moving;
static u8 barrelOpen;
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
                if(!hidden(i)) return i;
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
    line="";
    if(id==PUB){
        heard=1;
        speaker=CAPTAIN;
        line="hardtack: who dares face me in a boast battle? the prize is my compass!";
    }
}
static void sentence(void){
    u8 col=1;
    u8 direct=chars==SCREEN;
    chars=(u8*)0x7000;
    inks=(u8*)0x7400;
    memset(chars+BASE,32,40);
    put(0,col,3,labels[verb]);col+=strlen(labels[verb])+1;
    if(item){
        put(0,col,7,verbs[item]);col+=strlen(verbs[item])+1;
        put(0,col,3,verb==GIVE?"to":"with");col+=verb==GIVE?3:5;
    }
    if(hover<END) put(0,col,1,spots[hover].name);
    else if(hover>=POCKET && hover!=NONE) put(0,col,1,verbs[hover-POCKET]);
    if(direct){
        memcpy(SCREEN+BASE,chars+BASE,40);
        memcpy(COLOR+BASE,inks+BASE,40);
        chars=SCREEN;inks=COLOR;
    }
}
static void highlight(u8 h,u8 on){
    u8 i;
    if(h==NONE || h<BUTTON) return;
    if(h<POCKET){
        i=h-BUTTON;
        put(5+2*(i/3),columns[i%3],on?1:verb==i?7:13,labels[i]);
    } else {
        for(i=0;i<10;i++) if(slots[i]==h-POCKET){
            put(5+(i>>1),i&1?32:22,on?1:item==slots[i]?7:15,verbs[slots[i]]);
            break;
        }
    }
}
static void panel(void){
    u8 i,n=0,x,y;
    memset(slots,0,sizeof(slots));
    for(i=0;i<9;i++)
        put(5+2*(i/3),columns[i%3],verb==i?7:13,labels[i]);
    for(i=STICK;i<COUNT;i++) if(bag[i]){
        slots[n]=i;
        x=n&1?31:21;y=5+(n>>1);
        chars[BASE+40*y+x]=64+i-STICK;
        inks[BASE+40*y+x]=7;
        put(y,x+1,item==i?7:15,verbs[i]);
        ++n;
    }
    say(line);
    hover=hit();
    highlight(hover,1);
    sentence();
}
static char *dialogue;
static void dialog(void){
    u8 i,k;
    count=0;
    if(mode==BATTLE){
        put(0,1,7,"boast battle  /  captain hardtack");
        put(1,1,3,roundNo==0?"round one":roundNo==1?"round two":"final round");
        for(i=0;i<6;i++){
            k=(seed+i)%6;
            if(k>=3 || known[k]) options[count++]=k;
        }
        for(i=0;i<count;i++) put(4+i,2,13,answers[options[i]]);
        /* The two lines of each boast fit above the six possible replies. */
        dialogue=roundNo==0?"i once wrestled a sea serpent with":
                  roundNo==1?"grown men tremble at the very sound":
                             "my ship is the fastest vessel on";
        put(2,1,1,dialogue);
        put(3,1,1,roundNo==0?"my bare hands!":roundNo==1?"of my name!":"the seven seas!");
    } else {
        put(0,1,7,spots[chat].name);
        dialogue=chat==HERMIT?"ah, the boot finder!":"what is it, cook?";
        put(2,1,1,dialogue);
        put(4,2,13,chat==HERMIT?"do you know captain hardtack?":
                    rules?"i challenge you!":"what's a boast battle?");
        put(5,2,13,"goodbye.");
        count=2;
    }
    hover=hit();
    if(hover!=NONE) put(4+hover,0,7,">");
}
static void draw(void){
    chars=(u8*)0x7000;
    inks=(u8*)0x7400;
    memset(chars+BASE,32,400);
    if(mode==TITLE || mode==WON){
        REG(0xd015)=0;
        put(0,8,7,"escape from barnacle bay");
        if(mode==TITLE){
            put(2,2,3,"fennimore pike, cook, gilded gull");
            say("i dozed off in our dinghy. the rope came loose. my crew sailed off with my secret chowder recipe! i've got my apron and my wits. mostly the apron.");
            put(9,6,13,"joystick 2   *   fire to play");
        } else {
            put(2,3,3,"you escaped!  the end... or is it?");
            say("compass aglow, i row into the fog after the gilded gull and my chowder recipe. barnaby's feet are warm. the crab is very happy with its coconut.");
            put(9,9,13,"fire to play again");
        }
    } else {
        if(mode==PLAY) panel(); else dialog();
        sprites();
    }
    showPanel();
    chars=SCREEN;inks=COLOR;
    if(mode==CHAT || mode==BATTLE){
        speaker=mode==CHAT?chat:CAPTAIN;
        speak(dialogue);
    } else if(mode==PLAY && speaker!=NONE) speak(line);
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
        case BARREL:return barrelOpen?"the fish are staring at me. professionally, i find that hurtful.":"a barrel of salted fish. as a cook, i disapprove of the salting.";
        case GULL:return "it's looking at me like i owe it money.";
        case DARTS:return "someone pinned a portrait of hardtack to the bullseye.";
        case GROG:return "grog, grog, extra-strong grog, and something labelled 'do not'.";
        case COUNTER:return "a sticky bar counter. my shoes are sticking to the floor in sympathy.";
        case TABLE:return "hardtack is the best, in his own hand. someone added 'at talking'.";
        case HEAD:return "did it just wink at me?";
        case FISH:return "the plaque reads 'the one that got away... eventually.'";
        case JAR:return "ship's biscuits. hard enough to dent the jar.";
        case CASE:return "a fine brass compass. five hundred doubloons?!";
        case SHELVES:return "spoons, bent spoons, very bent spoons. one says 'possibly cursed'. half price.";
        case HUT:return "a hut made of driftwood and stubbornness. one sock drying on the roof.";
        case SIGN:return "keep out!! the second exclamation mark feels personal.";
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
static void resetVerb(void){ verb=WALK;item=0; }
static void arrive(void){
    moving=0;
    if(target!=END){
        left=hx>=(spots[target].l+((spots[target].r-spots[target].l)>>1));
        if(verb==SPEAK && ((target==CAPTAIN && !bag[COMPASS]) ||
                          (target==HERMIT && happy && heard))){
            chat=target;
            mode=CHAT;
        } else if(pending!=NONE){
            if(pending==TALK || (pending>=STICK && spots[target].verb==TALK))
                speaker=target;
            else if(target==POLE && pending==TAKE) speaker=CLERK;
            line=act(pending);
            updateObjects();
        }
    }
    resetVerb();
    if(pending==NONE){
        if(hover!=target && !(hover==NONE && target==END)) sentence();
        sprites();
    } else draw();
}
static void walk(void){
    if(hx!=dx){left=hx>dx;hx+=left?-1:1;}
    if(hy!=dy) hy+=hy>dy?-1:1;
    if(++stride==24) stride=0;
    if(hx==dx && hy==dy) arrive();
    else sprites();
}
static void sceneClick(void){
    const Spot *s;
    pending=NONE;
    target=hover<END?hover:END;
    if(target==END){
        if(verb!=WALK){line="there's nothing there.";draw();return;}
        dx=cx<6?6:cx>154?154:cx;
        dy=cy<floors[room]?floors[room]:cy>bottoms[room]?bottoms[room]:cy;
    } else {
        s=spots+target;
        dx=s->x;dy=s->y;
        if(verb==WALK){
            if(s->verb==GO) pending=GO;
        } else if(verb==EXAMINE) pending=LOOK;
        else if(verb==PICK && s->verb==TAKE) pending=TAKE;
        else if(verb==SPEAK && s->verb==TALK) pending=TALK;
        else if(verb==SHOVE && target==BOAT) pending=PUSH;
        else if(verb==UNCORK && s->verb==GO) pending=GO;
        else if(verb==USE || verb==GIVE){
            if(!item){line="";draw();return;}
            pending=item;
        } else {
            if((verb==UNCORK || verb==CLOSE) && target==BARREL){
                barrelOpen=verb==UNCORK;
                line=barrelOpen?"i lift the lid. the smell nearly lifts me.":"lid down. i can breathe again!";
            }
            else if(verb==PICK && target==JAR) line="quibble: one doubloon a biscuit. no doubloon, no biscuit.";
            else if(verb==UNCORK && target==CASE) line="locked. and quibble is watching me like a hawk.";
            else if(verb==UNCORK && target==GLASS) line="i'd better pick it up first.";
            else if(verb==CLOSE) line=s->verb==GO?"i'd rather keep my escape route open.":"it isn't open.";
            else if(verb==PICK && target==CRAB) line="and lose a finger? i need those for chopping onions.";
            else if(verb==SHOVE && target==PALM) line="the coconut clings on, mocking me.";
            else if(verb==UNCORK && target==LOCK) line="i need the key.";
            else line="i can't do that.";
            resetVerb();draw();return;
        }
    }
    if(*line){
        line="";
        memset(SCREEN+BASE+40,32,160);
    }
    moving=1;stride=0;
}
static void inventory(u8 i){
    static char *descriptions[]={
        "a long stick. ideal for reaching things.",
        "a hairy little cannonball.",
        "a green bottle, corked tight. there's a note inside!",
        "a chunky cork. good for plugging things up.",
        "", "a fishing rod. the hook is rusty.",
        "a soggy left boot. something rattles inside.",
        "a gold doubloon. my entire fortune.",
        "application for departure. needs the senior resident's signature.",
        "barnaby's mark. ready for pruitt.",
        "a ship's biscuit. hard as a rock.",
        "the key to the padlock on the beach.",
        "two oars. one for each hand.",
        "hardtack's compass. now i can steer through the fog."
    };
    if(verb==USE || verb==GIVE){
        if(item!=i){item=i;line="";return;}
    }
    if((verb==UNCORK || verb==USE) && i==BOTTLE) line=act(OPEN);
    else if(i==BOOT && !empty && (verb==UNCORK || verb==EXAMINE || verb==USE)) line=act(SEARCH);
    else if(i==NOTE) line=act(READ);
    else if(i==BOOT && empty) line="empty. just seawater and regret.";
    else if(verb==CLOSE && i==BOTTLE) line="it's corked already.";
    else line=descriptions[i-STICK];
    resetVerb();
}
static void fire(void){
    if(mode==TITLE){mode=PLAY;cx=80;cy=56;visit(BEACH);}
    else if(mode==WON){
        memset(bag,0,COUNT);memset(known,0,3);
        barrelOpen=down=gone=fished=empty=happy=heard=rules=plug=freeBoat=0;
        mode=TITLE;song=0;picture(BEACH);
    } else if(mode==CHAT){
        if(hover==NONE) return;
        target=chat;mode=PLAY;
        if(!hover) speaker=chat;
        line=hover?"goodbye.":act(chat==HERMIT?ASK:rules?DUEL:TALK);
    } else if(mode==BATTLE){
        if(hover==NONE) return;
        if(options[hover]!=roundNo) line="har har! my grandmother has better comebacks. and she's a ship's figurehead. come back when you've got some real ones!";
        else if(++roundNo<3){seed=(seed+2)%6;draw();return;}
        else {
            bag[COMPASS]=1;
            line="impossible... beaten by a cook?! take the compass. may it point you far, far away from me!";
        }
        speaker=CAPTAIN;mode=PLAY;song=3;
    } else if(cy<120){sceneClick();return;}
    else if(hover==NONE){ resetVerb();line=""; }
    else if(hover>=POCKET) inventory(hover-POCKET);
    else {verb=hover-BUTTON;item=0;line="";}
    draw();
}
/* A second press can upgrade a walk even after a short walk has ended.
   Check expiry every frame so a wrapped frame counter cannot revive it. */
static u8 tapped=NONE, tapFrame;
static void press(void){
    static const u8 primary[]={EXAMINE,PICK,SPEAK,WALK,SHOVE};
    u8 previous=tapped;
    talking=0;
    tapped=NONE;
    if(mode==PLAY && verb==WALK && hover!=NONE &&
       ((hover<END && spots[hover].verb!=GO) ||
        hover==POCKET+BOTTLE || hover==POCKET+BOOT)){
        if(previous==hover){
            if(hover<END){
                verb=primary[spots[hover].verb];
                sentence();
                if(moving){
                    pending=spots[hover].verb;
                    return;
                }
            } else verb=UNCORK;
        } else {
            tapped=hover;
            tapFrame=frame;
        }
    }
    if(moving){
        moving=0;
        resetVerb();
        sentence();
    }
    fire();
}
static void pointer(u8 j,u8 speed){
    u8 old=hover;
    if(j&1) cy=cy<speed?0:cy-speed;
    if(j&2) cy=cy>199-speed?199:cy+speed;
    if(j&4) cx=cx<speed?0:cx-speed;
    if(j&8) cx=cx>159-speed?159:cx+speed;
    hover=hit();
    if(old!=hover){
        if(mode==PLAY){
            highlight(old,0);
            highlight(hover,1);
            if(!moving) sentence();
        }
        else {
            if(old!=NONE) put(4+old,0,7," ");
            if(hover!=NONE) put(4+hover,0,7,">");
        }
    }
    sprites();
}
int main(void){
    u8 old=31,j,last,held=0;
    setup();
    memcpy((void*)0xf300,hero,3072);
    memcpy((void*)0xc400,hero+3072,512);
    memcpy((void*)0xca00,icons,112);
    picture(BEACH);
    draw();
    for(;;){
        last=frame;
        while(last==frame){}
        j=~REG(0xdc00)&31;
        if((j&15) && mode!=TITLE && mode!=WON){
            if((j&15)!=(old&15)) held=0;
            pointer(j,held<6?1:held<16?2:3);
            if(held<16) ++held;
        }
        if(tapped!=NONE && (u8)(frame-tapFrame)>(REG(0x02a6)?20:24))
            tapped=NONE;
        if((j&16) && !(old&16)) press();
        else if(moving) walk();
        old=j;
    }
    return 0;
}
