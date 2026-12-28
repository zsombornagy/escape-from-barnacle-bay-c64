/* Parallel arrays follow BEACH, DOCK, PUB, SHOP, WOODS, ISLAND.
   Keep the room index as a byte offset on the 6502. */
static const u8 floors[] = {78, 83, 91, 91, 86, 40}, bottoms[] = {116, 100, 116, 116, 116, 77};
enum { WALK_LEFT = 6, WALK_RIGHT = 154, ENTRY_INSET = 6 };
/* Returning from a side room places the cook at its door on the quay.
   The two beach paths also enter at different heights. */
enum {
    PUB_DOOR_X = 29,
    SHOP_DOOR_X = 85,
    BEACH_FROM_DOCK_X = 150,
    BEACH_FROM_DOCK_Y = 102,
    BEACH_FROM_WOODS_X = 102,
    BEACH_FROM_WOODS_Y = 81
};
/* Barnaby and his log reach the back edge of the walkable floor.
   Leave room for the wide hat and a strip of ground in front. */
enum { LOG_LEFT = 78, LOG_RIGHT = 115, LOG_FRONT = 102 };
/* Coordinates on the boundary are walkable. Both click projection
   and the frame-by-frame detour must use the same rectangle. */
enum {
    CRAB_LEFT = 65,
    CRAB_RIGHT = 85,
    CRAB_BACK = 91,
    CRAB_FRONT = 104,
    CRAB_CENTER_X = 75,
    CRAB_CENTER_Y = 98
};
