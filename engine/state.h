/* Hardware addresses, story identifiers and shared game state. */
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
