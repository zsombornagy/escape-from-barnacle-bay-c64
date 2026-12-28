/* Resolve walking destinations, obstacle detours and interaction on arrival. */
static void arrive(void) {
    moving = 0;
    if (target == WATER && verb == USE && item == ROD) {
        castRod();
        return;
    }
    if (target != END) {
        left = heroX >= spots[target].l + ((spots[target].r - spots[target].l) >> 1);
        if (verb != WALK || spots[target].verb == GO) {
            interact();
            run(target, verb, item);
            return;
        }
    }
    resetVerb();
    draw();
}
/* Barnaby and his log reach the back edge of the walkable floor.
   Leave room for the wide hat and a strip of ground in front. */
enum { LOG_LEFT = 78, LOG_RIGHT = 115, LOG_FRONT = 102 };
/* Feet use double pixels horizontally. The web game walks 60 pixels/s. */
static u8 pace;
static void walk(void) {
    u8 x = goalX, y = goalY;
    pace += 30;
    if (pace < (PAL_FLAG ? 50 : 60))
        return;
    pace -= PAL_FLAG ? 50 : 60;
    if (room == ISLAND) {
        u8 cachedX = heroX;
        if (!trailStep)
            trailBranch = goalX;
        if (trailBranch != goalX || trailStep > goalY)
            --trailStep;
        else if (trailStep < goalY)
            ++trailStep;
        mapPosition();
        if (cachedX != heroX)
            left = heroX < cachedX;
        ++stride;
        if (trailBranch == goalX && trailStep == goalY)
            arrive();
        else
            sprites();
        return;
    }
    /* Walk around the crab's feet. Keep the final destination so that
       changing direction halfway through a detour needs no route queue. */
    if (room == BEACH && !crabGone) {
        if (heroX > 65 && heroX < 85) {
            if (heroY <= 91 && goalY > 91)
                y = 91;
            if (heroY >= 104 && goalY < 104)
                y = 104;
            if (y != goalY && goalX > 65 && goalX < 85)
                x = heroX < 75 ? 65 : 85;
        } else {
            u8 crossing = heroX <= 65 ? goalX > 65 : goalX < 85;
            if (crossing) {
                if (goalY > 91 && goalY < 104)
                    y = heroY < 98 ? 91 : 104;
                if (heroY <= 91) {
                    if (heroY == 91 && y > 91)
                        x = heroX;
                } else if (heroY >= 104) {
                    if (heroY == 104 && y < 104)
                        x = heroX;
                } else
                    x = heroX;
            }
        }
    }
    if (room == WOODS &&
        ((heroX > LOG_LEFT && heroX < LOG_RIGHT) || (heroX <= LOG_LEFT && goalX > LOG_LEFT) ||
         (heroX >= LOG_RIGHT && goalX < LOG_RIGHT))) {
        if (y < LOG_FRONT)
            y = LOG_FRONT;
        if (heroY < LOG_FRONT && (heroX == LOG_LEFT || heroX == LOG_RIGHT))
            x = heroX;
    }
    if (heroX != x) {
        left = heroX > x;
        heroX += left ? -1 : 1;
    }
    if (heroY != y)
        heroY += heroY > y ? -1 : 1;
    if (++stride == 24)
        stride = 0;
    if (heroX == goalX && heroY == goalY)
        arrive();
    else
        sprites();
}
/* On the island goalX and goalY are the destination branch and its offset
   from the fork. Only an explicit hotspot click enters another room. */
static void mapGoal(void) {
    unsigned best = 65535u, cost;
    u8 branch, n, x, y;
    const u8 *p;
    if (target != END) {
        goalX = target - MAP_BEACH;
        goalY = lengths[goalX];
        return;
    }
    for (branch = 0; branch < 3; ++branch) {
        p = routes[branch];
        for (n = 0; n <= lengths[branch]; ++n) {
            x = *p++;
            y = *p++;
            cost = roadX[cursorX > x ? cursorX - x : x - cursorX] +
                   roadY[cursorY > y ? cursorY - y : y - cursorY];
            if (cost < best) {
                best = cost;
                goalX = branch;
                goalY = n;
            }
        }
    }
}
static void sceneClick(void) {
    target = hover < END ? hover : END;
    if (room == ISLAND)
        mapGoal();
    else if (target == END) {
        resetVerb();
        sentence();
        goalX = cursorX < 6 ? 6 : cursorX > 154 ? 154 : cursorX;
        goalY = cursorY < floors[room]    ? floors[room]
                : cursorY > bottoms[room] ? bottoms[room]
                                          : cursorY;
    } else {
        goalX = spots[target].x;
        goalY = spots[target].y;
        if (verb == EXAMINE) {
            arrive();
            return;
        }
    }
    if (room == BEACH && !crabGone && goalX > 65 && goalX < 85 && goalY > 91 && goalY < 104)
        goalY = goalY < 98 ? 91 : 104;
    if (room == WOODS && goalX > LOG_LEFT && goalX < LOG_RIGHT && goalY < LOG_FRONT)
        goalY = LOG_FRONT;
    moving = 1;
    stride = pace = 0;
}
