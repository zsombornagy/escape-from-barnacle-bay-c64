/* Hardware addresses, story identifiers and shared game state. */
#include <string.h>
#include "data/story.h"
typedef unsigned char u8;
#define REG(a) (*(volatile u8 *)(a))
#define SCREEN ((u8 *)0xc000)
#define COLOR ((u8 *)0xd800)
/* KERNAL video standard and CIA 1 joystick/keyboard registers. */
#define PAL_FLAG REG(0x02a6)
#define CIA1_PORT_A REG(0xdc00)
#define CIA1_PORT_B REG(0xdc01)
#define CIA1_DIRECTION_A REG(0xdc02)
/* Panel staging pages copied by showPanel in hardware.s. */
#define PANEL_TEXT ((u8 *)0x7000)
#define PANEL_INK ((u8 *)0x7400)
#define VIC_SPRITE_X_HIGH REG(0xd010)
#define VIC_SPRITE_ENABLE REG(0xd015)
#define VIC_SPRITE_MULTICOLOR REG(0xd01c)
/* Each bit selects a VIC-II slot in both the enable and X-high registers. */
enum {
    POINTER_MASK = 0x03, /* crosshair and shadow */
    HERO_MASK = 0x3c,    /* four body layers, slots 2 through 5 */
    MAP_HERO_MASK = 0x14, /* slots 2 and 4 */
    PRUITT_MASK = 0x40
};
#define PANEL_OFFSET 600 /* 15 bitmap rows of 40 cells precede the text panel. */
#define NONE 255
extern const u8 icons[], changes[];
extern volatile u8 frame, song;
void setup(void);
void showPanel(void);
void __fastcall__ loadRoom(u8 id);

enum { BEACH, DOCK, PUB, SHOP, WOODS, ISLAND, STILL };
/* Slots 0–9 in the label table precede the inventory in storyState. */
enum {
    LOOK,
    TAKE,
    TALK,
    GO,
    MAIN_USE,
    STICK = 10,
    COCONUT,
    BOTTLE,
    CORK,
    NOTE,
    ROD,
    BOOT,
    COIN,
    FORM,
    SIGNED,
    BISCUIT,
    KEY,
    OARS,
    COMPASS,
    ITEM_LIMIT = STICK + ITEM_COUNT
};
enum { TITLE, PLAY, BATTLE, WON, CHAT, SPEECH, FISHING };
/* Horizontal coordinates in double pixels, vertical in raster lines.
   Bounds followed by the point where Fennimore stands to interact. */
typedef struct {
    char *name;
    u8 l, t, r, b, x, y, verb;
} Spot;
#include "data/world.h"

static char *verbs[] = {
    "look",         "pick up",     "talk",        "walk",      "push",     "ask about hardtack",
    "boast battle", "open bottle", "search boot", "read note", ITEM_LABELS};
static u8 room, target, mode, count, storyState[STATES];
#define departed storyState[F_launched]
#define freeBoat storyState[F_unchained]
#define hullPlugged storyState[F_plugged]
#define crabGone storyState[F_crabGone]
#define coconutDown storyState[F_cocoDown]
#define hermitHappy storyState[F_happy]
