/* Hit testing uses disjoint ranges for room objects, verbs and inventory slots. */
enum { GIVE, PICK, USE, UNCORK, EXAMINE, SHOVE, CLOSE, SPEAK, WALK };
#define BUTTON 40
#define POCKET 50
static char *labels[] = {"give", "pick up", "use",     "open",   "look at",
                         "push", "close",   "talk to", "walk to"};
static const u8 columns[] = {0, 6, 14};
static const u8 floors[] = {78, 83, 91, 91, 86, 40}, bottoms[] = {116, 100, 116, 116, 116, 77};
static u8 cursorX = 80, cursorY = 56, heroX, heroY, goalX, goalY, left, stride, moving;
static u8 replyStartRow[8], replyEndRow[8];
static u8 verb = WALK, verbSelected, item, hover = NONE, slots[ITEM_COUNT], pocketRow;

static u8 hit(void) {
    u8 i, r;
    const Spot *s;
    if (mode == BATTLE || mode == CHAT) {
        if (cursorY < 128)
            return NONE;
        r = (cursorY - 120) >> 3;
        for (i = 0; i < count; i++)
            if (r >= replyStartRow[i] && r < replyEndRow[i])
                return i;
        return NONE;
    }
    if (room == ISLAND && cursorY >= 120)
        return NONE;
    if (cursorY < 120) {
        for (i = first[room], s = spots + i; i < first[room + 1]; i++, s++) {
            if (cursorX >= s->l && cursorX <= s->r && cursorY >= s->t && cursorY <= s->b) {
                /* The rod passes above the barrel, then down its right side. */
                if (i == POLE && cursorY >= spots[BARREL].t && cursorX < 106)
                    continue;
                if (!hidden(i))
                    return i;
            }
        }
    } else if (cursorX < 84) {
        if (cursorY >= 156) {
            r = (cursorY - 156) >> 4;
            return BUTTON + r * 3 + (cursorX < 22 ? 0 : cursorX < 54 ? 1 : 2);
        }
    } else {
        r = (cursorY - 120) >> 3;
        if (r >= pocketRow) {
            i = (r - pocketRow) * 2 + (cursorX >= 122);
            if (i < ITEM_COUNT && slots[i])
                return POCKET + slots[i];
        }
    }
    return NONE;
}
