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
static u8 pace;
enum { WALK_CYCLE = 6 * 4, STEPS_PER_SECOND = 30 };

/* All three trails share step zero. A change of branch first walks
   back to that fork, then continues out along the destination trail. */
static void stepOnMap(void) {
    u8 startX = heroX;
    if (!trailStep)
        trailBranch = goalX;
    if (trailBranch != goalX || trailStep > goalY)
        --trailStep;
    else if (trailStep < goalY)
        ++trailStep;
    mapPosition();
    if (startX != heroX)
        left = heroX < startX;
    ++stride;
    if (trailBranch == goalX && trailStep == goalY)
        arrive();
    else
        sprites();
}

static void stepInRoom(void) {
    u8 x = goalX, y = goalY;
    /* Walk around the crab's feet. Keep the final destination so that
       changing direction halfway through a detour needs no route queue. */
    if (room == BEACH && !crabGone) {
        if (heroX > CRAB_LEFT && heroX < CRAB_RIGHT) {
            if (heroY <= CRAB_BACK && goalY > CRAB_BACK)
                y = CRAB_BACK;
            if (heroY >= CRAB_FRONT && goalY < CRAB_FRONT)
                y = CRAB_FRONT;
            if (y != goalY && goalX > CRAB_LEFT && goalX < CRAB_RIGHT)
                x = heroX < CRAB_CENTER_X ? CRAB_LEFT : CRAB_RIGHT;
        } else {
            u8 crossing = heroX <= CRAB_LEFT ? goalX > CRAB_LEFT : goalX < CRAB_RIGHT;
            if (crossing) {
                if (goalY > CRAB_BACK && goalY < CRAB_FRONT)
                    y = heroY < CRAB_CENTER_Y ? CRAB_BACK : CRAB_FRONT;
                /* Reach a clear row before crossing the crab's edge. */
                if ((heroY > CRAB_BACK && heroY < CRAB_FRONT) ||
                    (heroY == CRAB_BACK && y > CRAB_BACK) ||
                    (heroY == CRAB_FRONT && y < CRAB_FRONT))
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
    if (++stride == WALK_CYCLE)
        stride = 0;
    if (heroX == goalX && heroY == goalY)
        arrive();
    else
        sprites();
}

/* Accumulate 30 double-pixel steps per second on either video standard. */
static void walk(void) {
    u8 frameRate = PAL_FLAG ? 50 : 60;
    pace += STEPS_PER_SECOND;
    if (pace < frameRate)
        return;
    pace -= frameRate;
    if (room == ISLAND)
        stepOnMap();
    else
        stepInRoom();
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
    if (room == BEACH && !crabGone && goalX > CRAB_LEFT && goalX < CRAB_RIGHT &&
        goalY > CRAB_BACK && goalY < CRAB_FRONT)
        goalY = goalY < CRAB_CENTER_Y ? CRAB_BACK : CRAB_FRONT;
    if (room == WOODS && goalX > LOG_LEFT && goalX < LOG_RIGHT && goalY < LOG_FRONT)
        goalY = LOG_FRONT;
    moving = 1;
    stride = pace = 0;
}
