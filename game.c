#include <string.h>
#include "data/story.h"
typedef unsigned char u8;
#define REG(a) (*(volatile u8 *)(a))
#define SCREEN ((u8*)0xc000)
#define COLOR ((u8*)0xd800)
/* KERNAL video standard and CIA 1 joystick/keyboard registers. */
#define PAL_FLAG REG(0x02a6)
#define CIA1_PORT_A REG(0xdc00)
#define CIA1_PORT_B REG(0xdc01)
#define CIA1_DIRECTION_A REG(0xdc02)
/* Panel staging pages copied by showPanel in hardware.s. */
#define PANEL_TEXT ((u8*)0x7000)
#define PANEL_INK ((u8*)0x7400)
#define BASE 600
#define NONE 255
extern const u8 icons[], changes[];
extern volatile u8 frame, song;
void setup(void);
void showPanel(void);
void __fastcall__ loadRoom(u8 id);

enum { BEACH, DOCK, PUB, SHOP, WOODS, ISLAND, STILL };
enum { LOOK, TAKE, TALK, GO, MAIN_USE, ASK, DUEL, OPEN, SEARCH, READ,
       STICK, COCONUT, BOTTLE, CORK, NOTE, ROD, BOOT, COIN, FORM, SIGNED,
       BISCUIT, KEY, OARS, COMPASS, COUNT=STICK+ITEM_COUNT };
enum { TITLE, PLAY, BATTLE, WON, CHAT, SPEECH, FISHING };
/* Horizontal coordinates in double pixels, vertical in raster lines.
   Bounds followed by the point where Fennimore stands to interact. */
typedef struct { char *name; u8 l,t,r,b,x,y,verb; } Spot;
#include "data/world.h"

static char *verbs[]={"look","pick up","talk","walk","push","ask about hardtack",
 "boast battle","open bottle","search boot","read note",ITEM_LABELS};
static u8 room,target,mode,count,bag[STATES];
#define departed bag[F_launched]
#define freeBoat bag[F_unchained]
#define plug bag[F_plugged]
#define gone bag[F_crabGone]
#define down bag[F_cocoDown]
#define happy bag[F_happy]
extern volatile u8 talking,syllables[];
static u8 speaker=NONE;
static void animateLine(const char *text){
    u8 n=0,c,letters=0;
    talking=0;
    while(*text && n<31){
        c=*text++;
        if(c=='.' || c==',' || c=='!' || c=='?'){
            if(n && syllables[n-1]) syllables[n++]=0;
            letters=0;
        } else if(c!=' '){
            if(!letters) syllables[n++]=1;
            if(++letters==4) letters=0;
        }
    }
    syllables[n]=255;
    talking=1;
}
#include "data/poses.h"
extern volatile u8 mouthOpen;
enum { CHEF_TALK=64 };
static u8 pose;
static u8 heroBase(void);
static void setPose(u8 nextPose){
    u8 changed=pose^nextPose;
    if(!changed) return;
    pose=nextPose;
    if(changed&CHEF_TALK){
        chefTalk();
        if(room==BEACH) heroBase(); /* Refresh a copy clipped by the palm. */
    }
    switch(room){
    case BEACH:
        if(changed&1) crabLeft();
        if(changed&2) crabRight();
        if(changed&4) crabBlink();
        break;
    case DOCK:
        if(changed&1) pruittBlink();
        if(changed&2) pruittTalk();
        if(changed&4) gullWing();
        if(changed&8) gullTalk();
        break;
    case PUB:
        if(changed&1) captainBlink();
        if(changed&2) captainTalk();
        if(changed&4) mollyBlink();
        if(changed&8) mollyTalk();
        if(changed&16) wing();
        if(changed&32) beak();
        break;
    case SHOP:
        if(changed&1) quibbleBlink();
        if(changed&2) quibbleTalk();
        break;
    case WOODS:
        if(changed&1) barnabyBlink();
        if(changed&2) barnabyTalk();
    }
}
static void animate(void){
    u8 t=frame,p=0;
    u8 voice=mode==SPEECH && mouthOpen ? speaker : NONE;
    switch(room){
    case BEACH:
        if(mode==PLAY && !gone){
            if((u8)(t-36)<8 || (u8)(t-52)<8) p=1;
            if((u8)(t-65)<10 || (u8)(t-190)<8) p|=2;
            if((u8)(t-122)<6) p|=4;
        }
        break;
    case DOCK:
        if((u8)(t-48)<6) p=1;
        if(voice==CLERK) p|=2;
        if((u8)(t-142)<14 && speaker!=GULL) p|=4;
        if(voice==GULL) p|=8;
        break;
    case PUB:
        if((u8)(t-25)<6) p=1;
        if(voice==CAPTAIN) p|=2;
        if((u8)(t-176)<6) p|=4;
        if(voice==MOLLY) p|=8;
        if((u8)(t-85)<6 || (u8)(t-97)<6) p|=16;
        if(voice==BIRD) p|=32;
        break;
    case SHOP:
        if((u8)(t-72)<6) p=1;
        if(voice==MERCHANT) p|=2;
        break;
    case WOODS:
        if((u8)(t-113)<7) p=1;
        if(voice==HERMIT) p|=2;
    }
    if(voice==END && room!=ISLAND && !departed) p|=CHEF_TALK;
    setPose(p);
}
static u8 *chars=SCREEN,*inks=COLOR;

static void put(u8 row,u8 col,u8 ink,const char *s){
    unsigned p=BASE+40*row+col;
    while (*s && p<1000){
        chars[p]=*s++ & 63;
        inks[p++]=ink;
    }
}
static u8 wrap(char *s,u8 r,u8 start,u8 color){
    u8 c=start,n;
    char word[40];
    while (*s){
        n=0;
        while (*s && *s!=' ') word[n++]=*s++;
        if (*s) ++s;
        word[n]=0;
        if(c+n>39){ ++r; c=start; }
        put(r,c,color,word);
        c+=n+1;
    }
    return r+1;
}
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
enum { GIVE, PICK, USE, UNCORK, EXAMINE, SHOVE, CLOSE, SPEAK, WALK };
#define BUTTON 40
#define POCKET 50
static char *labels[]={"give","pick up","use","open","look at","push","close","talk to","walk to"};
static const u8 columns[]={0,6,14};
static const u8 floors[]={78,83,91,91,86,40}, bottoms[]={116,100,116,116,116,77};
static u8 cx=80,cy=56,hx,hy,dx,dy,left,stride,moving;
static u8 drawAt[8],lastY[8];
static u8 verb=WALK,chosen,item,hover=NONE,slots[ITEM_COUNT],pocketRow;

static u8 hit(void){
    u8 i,r;
    const Spot *s;
    if(mode==BATTLE || mode==CHAT){
        if(cy<128) return NONE;
        r=(cy-120)>>3;
        for(i=0;i<count;i++) if(r>=drawAt[i] && r<lastY[i]) return i;
        return NONE;
    }
    if(room==ISLAND && cy>=120) return NONE;
    if(cy<120){
        for(i=first[room],s=spots+i;i<first[room+1];i++,s++){
            if(cx>=s->l && cx<=s->r && cy>=s->t && cy<=s->b){
                /* The rod passes above the barrel, then down its right side. */
                if(i==POLE && cy>=spots[BARREL].t && cx<106) continue;
                if(!hidden(i)) return i;
            }
        }
    } else if(cx<84){
        if(cy>=156){
            r=(cy-156)>>4;
            return BUTTON+r*3+(cx<22?0:cx<54?1:2);
        }
    } else {
        r=(cy-120)>>3;
        if(r>=pocketRow){
            i=(r-pocketRow)*2+(cx>=122);
            if(i<ITEM_COUNT && slots[i]) return POCKET+slots[i];
        }
    }
    return NONE;
}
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
static u8 arm,distance;
static void mapPosition(void){
    const u8 *point=routes[arm]+2*distance;
    hx=point[0];hy=point[1];
}
static void visit(u8 id){
    static const u8 start[]={56,8,66,15,8,33};
    static u8 origin,exitX,exitY;
    if(id==ISLAND){exitX=hx;exitY=hy;}
    hx=start[id];hy=bottoms[id]-6;
    if(id==ISLAND){
        origin=room;
        arm=room==DOCK?1:room==WOODS?2:0;
        distance=lengths[arm];
        mapPosition();
    }
    if(room==ISLAND){
        room=origin;
        if(id==origin){hx=exitX;hy=exitY;}
    }
    if(id==BEACH && room==DOCK){hx=150;hy=102;}
    if(id==BEACH && room==WOODS){hx=102;hy=81;}
    /* One row inside the tavern door, facing Hardtack. */
    if(id==PUB){hx=spots[OUT].x;hy=spots[OUT].y+1;}
    if(id==DOCK && room==PUB) hx=29;
    if(id==DOCK && room==SHOP) hx=85;
    room=id;
    left=id==ISLAND?arm!=0:id==PUB || hx>100;
    song=id==ISLAND?0:id+1;
    picture(id);
    mapPose=NONE;
    updateObjects();
}
static char *names[]={CAST_NAMES};
/* Fennimore has no room hotspot. END represents his lines. */
static const u8 actors[]={END,HERMIT,CAPTAIN,CLERK,MERCHANT,MOLLY,BIRD,GULL,NONE};
static char *strangers[]={STRANGERS};
static u8 introduced;
static char *actorName(u8 id){
    if(*strangers[id] && !(introduced & (1<<(id-1)))) return strangers[id];
    return names[id];
}
static char *targetName(u8 id){
    u8 i;
    for(i=1;i<6;i++) if(actors[i]==id && *strangers[i]) return actorName(i);
    return spots[id].name;
}
static u8 defaultLook(void){
    return verb==WALK && !chosen && hover!=NONE &&
        (hover>=POCKET || (hover<END && spots[hover].verb!=GO));
}
static const char *itemName(u8 i){
    return i==ROD?spots[POLE].name:verbs[i];
}
static void sentence(void){
    u8 shown=defaultLook()?EXAMINE:verb;
    u8 col=1;
    u8 direct=chars==SCREEN;
    chars=PANEL_TEXT;
    inks=PANEL_INK;
    memset(chars+BASE,32,40);
    if(room!=ISLAND){
        put(0,col,3,labels[shown]);col+=strlen(labels[shown])+1;
    }
    if(item){
        put(0,col,7,itemName(item));col+=strlen(itemName(item))+1;
        put(0,col,3,verb==GIVE?"to":"with");col+=verb==GIVE?3:5;
    }
    if(hover<END) put(0,col,1,targetName(hover));
    else if(hover>=POCKET && hover!=NONE) put(0,col,1,itemName(hover-POCKET));
    if(direct){
        memcpy(SCREEN+BASE,chars+BASE,40);
        memcpy(COLOR+BASE,inks+BASE,40);
        chars=SCREEN;inks=COLOR;
    }
}
static u8 mainVerb(u8 h){
    static const u8 primary[]={EXAMINE,PICK,SPEAK,WALK,USE};
    if(h==NONE) return NONE;
    if(h>=POCKET)
        return h==POCKET+BOTTLE || (h==POCKET+BOOT && !bag[F_bootEmpty])?UNCORK:USE;
    if(h>=END) return NONE;
    if(h==GLASS && !gone) return EXAMINE;
    return primary[spots[h].verb];
}
static u8 litVerb(void){
    if(chosen || verb!=WALK) return verb;
    return mainVerb(hover);
}
static void highlight(u8 h,u8 on){
    u8 i;
    if(room==ISLAND || h==NONE || h<BUTTON) return;
    if(h<POCKET){
        i=h-BUTTON;
        put(5+2*(i/3),columns[i%3],on?1:litVerb()==i?7:13,labels[i]);
    } else {
        for(i=0;i<ITEM_COUNT;i++) if(slots[i]==h-POCKET){
            put(pocketRow+(i>>1),i&1?32:22,on?1:item==slots[i]?7:15,verbs[slots[i]]);
            break;
        }
    }
}
static void panel(void){
    u8 i,n=0,x,y;
    if(room==ISLAND){
        hover=hit();
        sentence();
        return;
    }
    memset(slots,0,sizeof(slots));
    /* Expand upwards only when the five normal rows are full. */
    /* The form changes state in place. Both halves of its row select it. */
    if(bag[FORM] || bag[SIGNED]){
        slots[0]=slots[1]=bag[SIGNED]?SIGNED:FORM;
        n=2;
    }
    for(i=STICK;i<COUNT;i++)
        if(i!=FORM && i!=SIGNED && bag[i]) slots[n++]=i;
    pocketRow=n<=10?5:10-((n+1)>>1);
    for(n=0;n<ITEM_COUNT && slots[n];n++){
        i=slots[n];
        if(n==1 && i==slots[0]) continue;
        x=n&1?31:21;y=pocketRow+(n>>1);
        chars[BASE+40*y+x]=64+i-STICK;
        inks[BASE+40*y+x]=7;
        put(y,x+1,item==i?7:15,verbs[i]);
    }

    hover=hit();
    for(i=0;i<9;i++)
        put(5+2*(i/3),columns[i%3],litVerb()==i?7:13,labels[i]);
    highlight(hover,1);
    sentence();
}
static char speech[256];
static unsigned asked[8],lastAnswer[QUESTIONS];
static u8 askedCount;
static u8 who,seen[SEEN],randomByte=1;
static unsigned pc,options[8],labelsAt[8];
extern u8 __fastcall__ storyByte(unsigned address);
static u8 next(void){return storyByte(pc++);}
static unsigned address(void){
    unsigned lo=next();
    return lo+256u*next();
}
static void entry(unsigned id){
    pc=id*2;
    pc=address();
}
static u8 pairs[256];
static u8 loadText(unsigned at){
    u8 n=0,c,mentions=0;
    c=storyByte(at++);
    if(c<32){mentions=c;c=storyByte(at++);}
    while(c){
        if(c>=128){
            c<<=1;
            speech[n++]=pairs[c];
            c=pairs[c+1];
        }
        speech[n++]=c;
        c=storyByte(at++);
    }
    speech[n]=0;
    return mentions;
}
static u8 roll(u8 n){
    /* The 3,5,4 xorshift visits all 255 nonzero byte values. */
    randomByte^=randomByte<<3;
    randomByte^=randomByte>>5;
    randomByte^=randomByte<<4;
    return randomByte%n;
}
static void shuffle(u8 *list,u8 n){
    u8 i,t;
    while(n>1){
        i=roll(n);--n;
        t=list[i];list[i]=list[n];list[n]=t;
    }
}
static void dialog(void){
    u8 i,y=1;
    if(mode==SPEECH){
        put(0,1,7,actorName(who));
        wrap(speech,2,1,1);
        put(9,30,3,"fire >");
        return;
    }
    put(0,1,7,mode==BATTLE?"boast battle":actorName(who));
    for(i=0;i<count;i++){
        loadText(labelsAt[i]);
        drawAt[i]=y;
        chars[BASE+40*y]='1'+i;
        inks[BASE+40*y]=3;
        y=wrap(speech,y,2,13);
        lastY[i]=y;
    }
    hover=hit();
    if(hover!=NONE) put(drawAt[hover],1,7,">");
}
static void draw(void){
    chars=PANEL_TEXT;
    inks=PANEL_INK;
    memset(chars+BASE,32,400);
    if(mode==TITLE || mode==WON){
        if(mode==TITLE){
            sprites();
            put(0,8,7,"escape from barnacle bay");
            put(5,11,3,"joystick in port 2");
            put(7,14,13,"fire to play");
        } else {
            REG(0xd015)=0;
            put(3,16,7,END_TAIL);
            put(9,11,13,"fire to play again");
        }
    } else {
        if(mode==PLAY) panel(); else dialog();
        sprites();
    }
    showPanel();
    chars=SCREEN;inks=COLOR;
}
static void resetVerb(void){ verb=WALK;item=chosen=0; }
static void choices(u8 battle){
    static const u8 learned[]={F_know_c1,F_know_c2,F_know_c3};
    u8 i,k,n=next(),list[8],lame[BATTLE_SIZE-3];
    unsigned base=pc;
    mode=battle?BATTLE:CHAT;
    count=0;
    if(battle){
        for(i=0;i<BATTLE_SIZE-3;i++) lame[i]=3+i;
        shuffle(lame,BATTLE_SIZE-3);
        for(i=0;i<3;i++){
            if(bag[learned[i]]) list[count++]=i;
            list[count++]=lame[i];
        }
        shuffle(list,count);
    } else {
        for(i=0;i<n;i++){
            unsigned label=address();
            for(k=0;k<askedCount;k++) if(asked[k]==label) break;
            if(k==askedCount) list[count++]=i;
            pc+=2;
        }
    }
    for(i=0;i<count;i++){
        k=list[i];
        pc=base+4*k;
        labelsAt[i]=address();
        options[i]=address();
    }
}
#define FIRE_BUTTON 16
static u8 suppressFire;
#include "interactions.h"
void __fastcall__ sea(u8 offset);
static void finale(u8 cue){
    dismissLine();
    switch(cue){
    case CUE_BOAT_BUDGES:rockBoat();return;
    case CUE_TAVERN:rowOut();visit(PUB);break;
    case CUE_SHOP:visit(SHOP);break;
    case CUE_JUNGLE:visit(WOODS);break;
    case CUE_BARNABY_JIGS:jig();return;
    case CUE_DOCK:visit(DOCK);break;
    case CUE_STAMP:stamp();return;
    default:
        room=STILL;
        faceHigh=faceEnable=REG(0xd015)=0;
        if(cue==CUE_SUPPER) loadRoom(10);
        else sea(cue==CUE_FOG?0:3);
        song=8;
        return;
    }
    song=1;
}

/* Consume effects in web order, yielding at a speech line or a choice. */
static void resume(void){
    u8 op,key,k,n,changed=0;
    unsigned off;
    talking=0;
    mouthOpen=0;
    speaker=NONE;
    setPose(0);
    mode=PLAY;
    if(stampDue){stampDue=0;stamp();}
    for(;;){
        op=next();
        if(op==OP_STOP) break;
        if(op==OP_CUE){finale(next());continue;}
        if(op==OP_WIN){mode=WON;song=7;break;}
        if(op==OP_MUSIC){song=next()?6:room+1;continue;}
        if(op==OP_ENTER){visit(next());continue;}
        if(op==OP_RETURN){who=next();entry(MENUS+who);continue;}
        if(op==OP_TEST){
            key=next();
            if(bag[key]) pc+=2;
            pc=address();
            continue;
        }
        if(op==OP_SET){
            key=next();bag[key]=next();changed=1;
            /* The signed form is taken before the inspection line.
               Wait for the player to dismiss it before stamping. */
            if(key==SIGNED && !bag[key] && room==DOCK) stampDue=1;
            if(bag[key]) switch(key){
            case F_happy:jig();break;
            case F_fed:feed();break;
            case F_cocoDown:dropNut();break;
            case F_crabGone:scuttle();break;
            case F_plugged:rockBoat();break;
            case F_unchained:unlock();break;
            }
            continue;
        }
        if(op==OP_MENU || op==OP_BOUT){
            choices(op==OP_BOUT);
            if(mode==CHAT && count==1){pc=options[0];continue;}
            break;
        }
        who=next();
        if(op==OP_AGAIN){
            key=next();off=address();
            if(lastAnswer[key]!=off){
                lastAnswer[key]=off;
                ++pc;
                n=next();pc+=2*n;
                continue;
            }
        }
        if(op!=OP_SAY){
            key=next();n=next();
            if(op==OP_RANDOM) k=roll(n);
            else {
                k=seen[key];
                seen[key]=(k+1==n)?(op==OP_GREET):k+1;
            }
            pc+=2*k;
            off=address();
            pc+=2*(n-k-1);
        } else off=address();
        k=loadText(off);
        if(who) introduced|=k;
        mode=SPEECH;
        break;
    }
    if(changed) updateObjects();
    draw();
    if(mode==SPEECH){
        speaker=actors[who];
        animateLine(speech);
    }
}
static void run(u8 obj,u8 v,u8 it){
    unsigned id=(unsigned)obj*STRIDE+v;
    if(it) id=(unsigned)obj*STRIDE+9+(v==GIVE?0:ITEM_COUNT)+it-STICK;
    resetVerb();
    askedCount=0;
    entry(id);
    resume();
}
/* Off the quay the two pointer sprites become the pole and line.
   Pruitt uses sprite 6, leaving 7 free for the float. Slots 26-28
   are scratch space for the beach foreground mask in other rooms. */
static u8 castStart;
static void castRod(void){
    static const u8 pole[]={
        0,0,31, 0,0,225, 0,3,1, 0,12,1, 0,48,1,
        0,192,1, 3,0,1, 12,0,1, 48,0,1, 96,0,1,
        192,0,1, 128,0,1
    };
    static const u8 bobber[]={0,16,0, 0,56,0, 0,56,0, 0,16,0};
    u8 i;
    left=0;
    sprites();
    REG(0xd015)=124;
    memset((void*)0xc680,0,192);
    memcpy((void*)0xc680,pole,sizeof(pole));
    for(i=38;i<63;i+=3) REG(0xc680+i)=1;
    for(i=1;i<55;i+=3) REG(0xc6c0+i)=16;
    REG(0xc6c0+58)=0xc7;
    REG(0xc6c0+60)=3;REG(0xc6c0+62)=192;
    memcpy((void*)0xc700,bobber,sizeof(bobber));
    SCREEN[1016]=26;SCREEN[1017]=27;SCREEN[1023]=28;
    REG(0xd010)=faceHigh;
    REG(0xd000)=179;REG(0xd001)=122;
    REG(0xd002)=REG(0xd00e)=191;
    REG(0xd027)=7;REG(0xd028)=1;REG(0xd02e)=10;
    mode=FISHING;
    castStart=frame;
}
static void fishTick(void){
    /* 20 beats of 100 ms. Drop, drift, two sharp tugs, lift. */
    static const u8 drop[]={0,6,12,17,18,17,16,17,18,17,16,17,20,16,20,18,15,10,5,0};
    u8 beat=(u8)(frame-castStart)/(PAL_FLAG?5:6);
    if(beat<sizeof(drop)){
        REG(0xd003)=125+drop[beat];
        REG(0xd00f)=141+drop[beat];
        REG(0xd015)=255;
        return;
    }
    REG(0xd015)=124;
    SCREEN[1016]=24;SCREEN[1017]=25;SCREEN[1023]=31;
    REG(0xd028)=REG(0xd02e)=0;
    mode=PLAY;
    run(WATER,USE,ROD);
}
static void arrive(void){
    moving=0;
    if(target==WATER && verb==USE && item==ROD){castRod();return;}
    if(target!=END){
        left=hx>=spots[target].l+((spots[target].r-spots[target].l)>>1);
        if(verb!=WALK || spots[target].verb==GO){
            interact();
            run(target,verb,item);
            return;
        }
    }
    resetVerb();
    draw();
}
/* Barnaby and his log reach the back edge of the walkable floor.
   Leave room for the wide hat and a strip of ground in front. */
enum { LOG_LEFT=78, LOG_RIGHT=115, LOG_FRONT=102 };
/* Feet use double pixels horizontally. The web game walks 60 pixels/s. */
static u8 pace;
static void walk(void){
    u8 x=dx,y=dy;
    pace+=30;
    if(pace<(PAL_FLAG?50:60)) return;
    pace-=PAL_FLAG?50:60;
    if(room==ISLAND){
        u8 oldX=hx;
        if(!distance) arm=dx;
        if(arm!=dx || distance>dy) --distance;
        else if(distance<dy) ++distance;
        mapPosition();
        if(oldX!=hx) left=hx<oldX;
        ++stride;
        if(arm==dx && distance==dy) arrive();
        else sprites();
        return;
    }
    /* Walk around the crab's feet. Keep the final destination so that
       changing direction halfway through a detour needs no route queue. */
    if(room==BEACH && !gone){
        if(hx>65 && hx<85){
            if(hy<=91 && dy>91) y=91;
            if(hy>=104 && dy<104) y=104;
            if(y!=dy && dx>65 && dx<85) x=hx<75?65:85;
        } else {
            u8 crossing=hx<=65 ? dx>65 : dx<85;
            if(crossing){
                if(dy>91 && dy<104) y=hy<98?91:104;
                if(hy<=91){
                    if(hy==91 && y>91) x=hx;
                } else if(hy>=104){
                    if(hy==104 && y<104) x=hx;
                } else x=hx;
            }
        }
    }
    if(room==WOODS && ((hx>LOG_LEFT && hx<LOG_RIGHT) ||
                       (hx<=LOG_LEFT && dx>LOG_LEFT) ||
                       (hx>=LOG_RIGHT && dx<LOG_RIGHT))){
        if(y<LOG_FRONT) y=LOG_FRONT;
        if(hy<LOG_FRONT && (hx==LOG_LEFT || hx==LOG_RIGHT)) x=hx;
    }
    if(hx!=x){left=hx>x;hx+=left?-1:1;}
    if(hy!=y) hy+=hy>y?-1:1;
    if(++stride==24) stride=0;
    if(hx==dx && hy==dy) arrive();
    else sprites();
}
/* On the island dx and dy are the destination branch and its offset
   from the fork. Only an explicit hotspot click enters another room. */
static void mapGoal(void){
    unsigned best=65535u,cost;
    u8 branch,n,x,y;
    const u8 *p;
    if(target!=END){
        dx=target-MAP_BEACH;
        dy=lengths[dx];
        return;
    }
    for(branch=0;branch<3;++branch){
        p=routes[branch];
        for(n=0;n<=lengths[branch];++n){
            x=*p++;y=*p++;
            cost=roadX[cx>x?cx-x:x-cx]+roadY[cy>y?cy-y:y-cy];
            if(cost<best){best=cost;dx=branch;dy=n;}
        }
    }
}
static void sceneClick(void){
    target=hover<END?hover:END;
    if(room==ISLAND) mapGoal();
    else if(target==END){
        resetVerb();sentence();
        dx=cx<6?6:cx>154?154:cx;
        dy=cy<floors[room]?floors[room]:cy>bottoms[room]?bottoms[room]:cy;
    } else {
        dx=spots[target].x;dy=spots[target].y;
        if(verb==EXAMINE){arrive();return;}
    }
    if(room==BEACH && !gone && dx>65 && dx<85 && dy>91 && dy<104)
        dy=dy<98?91:104;
    if(room==WOODS && dx>LOG_LEFT && dx<LOG_RIGHT && dy<LOG_FRONT)
        dy=LOG_FRONT;
    moving=1;stride=pace=0;
}

static void inventory(u8 i){
    if(verb==USE || verb==GIVE){
        if(item==i && verb==USE){run(END+i-STICK,USE,0);return;}
        if(!item || item==i){item=item?0:i;draw();return;}
        run(END+item-STICK,verb,i);
    } else run(END+i-STICK,verb,0);
}
static u8 tapped=NONE, tapFrame;
/* CIA 1 port A also reads joystick 2. Its output latch stays low.
   Drive just one keyboard row at a time, then return all pins to inputs.
   Ignore columns already pulled low by a joystick or another key. */
/* Number pairs 1/2, 3/4, 5/6 and 7/8 share column bits 0 and 3. */
#define REPLY 16
static u8 shortcut(void){
    u8 free=CIA1_PORT_B,a,b,q,d;
    CIA1_DIRECTION_A=2;
    a=~CIA1_PORT_B&free;
    CIA1_DIRECTION_A=4;
    b=~CIA1_PORT_B&free;
    CIA1_DIRECTION_A=128;
    q=~CIA1_PORT_B&free;
    CIA1_DIRECTION_A=8;
    d=~CIA1_PORT_B&free;
    CIA1_DIRECTION_A=0;
    if(q&1) return REPLY;
    if(q&8) return REPLY+1;
    if(a&1) return REPLY+2;
    if(a&8) return REPLY+3;
    if(b&1) return REPLY+4;
    if(b&8) return REPLY+5;
    if(d&1) return REPLY+6;
    if(d&8) return REPLY+7;
    if(q&64) return GIVE;
    if(a&2) return PICK;
    if(a&64) return USE;
    if(a&4) return UNCORK;
    if(a&32) return EXAMINE;
    if(b&4) return SHOVE;
    if(a&16) return CLOSE;
    if(b&128) return SPEAK;
    if(b&16) return WALK;
    return NONE;
}
static void press(void){
    u8 previous=tapped;
    tapped=NONE;
    randomByte+=frame;
    if(!randomByte) randomByte=1;
    if(mode==TITLE){
        cx=80;cy=56;visit(BEACH);
        entry(INTRO);resume();return;
    }
    if(mode==WON){
        memset(lastAnswer,0,sizeof(lastAnswer));memset(bag,0,sizeof(bag));memset(seen,0,sizeof(seen));
        introduced=0;mode=TITLE;moving=0;visit(BEACH);song=0;draw();return;
    }
    if(mode==SPEECH){resume();return;}
    if(mode==CHAT || mode==BATTLE){
        if(hover==NONE && mode==BATTLE) return;
        if(mode==CHAT && hover!=NONE && hover<count-1 && askedCount<8)
            asked[askedCount++]=labelsAt[hover];
        pc=options[hover==NONE?count-1:hover];resume();return;
    }
    if(room==ISLAND){
        if(cy<120) sceneClick();
        return;
    }
    if(moving){moving=0;resetVerb();draw();}
    if(defaultLook()){
        if(mainVerb(hover)==EXAMINE){
            target=hover;verb=EXAMINE;arrive();return;
        }
        if(previous!=hover){
            tapped=hover;tapFrame=frame;
            return;
        }
        if(hover>=POCKET){
            u8 i=hover-POCKET;
            if(mainVerb(hover)==UNCORK){
                run(END+i-STICK,UNCORK,0);return;
            }
            verb=USE;
        } else {
            verb=mainVerb(hover);
            sentence();
        }
    }
    if(cy<120){sceneClick();return;}
    if(hover==NONE) resetVerb();
    else if(hover>=POCKET){inventory(hover-POCKET);return;}
    else {verb=hover-BUTTON;item=0;chosen=1;}
    draw();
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
            if(!chosen && verb==WALK){
                u8 v=mainVerb(old);
                if(v!=NONE) highlight(BUTTON+v,0);
                v=mainVerb(hover);
                if(v!=NONE) highlight(BUTTON+v,0);
            }
            highlight(old,0);
            highlight(hover,1);
            if(!moving || room==ISLAND) sentence();
        }
        else {
            if(old!=NONE) put(drawAt[old],1,7," ");
            if(hover!=NONE) put(drawAt[hover],1,7,">");
        }
    }
    sprites();
}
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
