/* Room transitions and arrival coordinates, including the island trail. */
static u8 trailBranch, trailStep;
static void mapPosition(void) {
    const u8 *point = routes[trailBranch] + 2 * trailStep;
    heroX = point[0];
    heroY = point[1];
}
static void visit(u8 id) {
    static const u8 start[] = {56, 8, 66, 15, 8, 33};
    static u8 origin, exitX, exitY;
    if (id == ISLAND) {
        exitX = heroX;
        exitY = heroY;
    }
    heroX = start[id];
    heroY = bottoms[id] - ENTRY_INSET;
    if (id == ISLAND) {
        origin = room;
        trailBranch = room == DOCK ? 1 : room == WOODS ? 2 : 0;
        trailStep = lengths[trailBranch];
        mapPosition();
    }
    if (room == ISLAND) {
        room = origin;
        if (id == origin) {
            heroX = exitX;
            heroY = exitY;
        }
    }
    if (id == BEACH && room == DOCK) {
        heroX = BEACH_FROM_DOCK_X;
        heroY = BEACH_FROM_DOCK_Y;
    }
    if (id == BEACH && room == WOODS) {
        heroX = BEACH_FROM_WOODS_X;
        heroY = BEACH_FROM_WOODS_Y;
    }
    /* One row inside the tavern door, facing Hardtack. */
    if (id == PUB) {
        heroX = spots[OUT].x;
        heroY = spots[OUT].y + 1;
    }
    if (id == DOCK && room == PUB)
        heroX = PUB_DOOR_X;
    if (id == DOCK && room == SHOP)
        heroX = SHOP_DOOR_X;
    room = id;
    left = id == ISLAND ? trailBranch != 0 : id == PUB || heroX > 100;
    song = id == ISLAND ? 0 : id + 1;
    picture(id);
    mapPose = NONE;
    updateObjects();
}
