/* Translate keyboard and joystick actions into verbs, item choices and movement. */
static void inventory(u8 i) {
    if (verb == USE || verb == GIVE) {
        if (item == i && verb == USE) {
            run(END + i - STICK, USE, 0);
            return;
        }
        if (!item || item == i) {
            item = item ? 0 : i;
            draw();
            return;
        }
        run(END + item - STICK, verb, i);
    } else
        run(END + i - STICK, verb, 0);
}
static u8 pendingTap = NONE, firstTapFrame;
/* CIA 1 port A also reads joystick 2. Its output latch stays low.
   Drive just one keyboard row at a time, then return all pins to inputs.
   Ignore columns already pulled low by a joystick or another key. */
/* Number pairs 1/2, 3/4, 5/6 and 7/8 share column bits 0 and 3. */
#define REPLY 16
static u8 shortcut(void) {
    u8 free = CIA1_PORT_B, a, b, q, d;
    CIA1_DIRECTION_A = 2;
    a = ~CIA1_PORT_B & free;
    CIA1_DIRECTION_A = 4;
    b = ~CIA1_PORT_B & free;
    CIA1_DIRECTION_A = 128;
    q = ~CIA1_PORT_B & free;
    CIA1_DIRECTION_A = 8;
    d = ~CIA1_PORT_B & free;
    CIA1_DIRECTION_A = 0;
    if (q & 1)
        return REPLY;
    if (q & 8)
        return REPLY + 1;
    if (a & 1)
        return REPLY + 2;
    if (a & 8)
        return REPLY + 3;
    if (b & 1)
        return REPLY + 4;
    if (b & 8)
        return REPLY + 5;
    if (d & 1)
        return REPLY + 6;
    if (d & 8)
        return REPLY + 7;
    if (q & 64)
        return GIVE;
    if (a & 2)
        return PICK;
    if (a & 64)
        return USE;
    if (a & 4)
        return UNCORK;
    if (a & 32)
        return EXAMINE;
    if (b & 4)
        return SHOVE;
    if (a & 16)
        return CLOSE;
    if (b & 128)
        return SPEAK;
    if (b & 16)
        return WALK;
    return NONE;
}
static void press(void) {
    u8 previous = pendingTap;
    pendingTap = NONE;
    randomByte += frame;
    if (!randomByte)
        randomByte = 1;
    if (mode == TITLE) {
        cursorX = 80;
        cursorY = 56;
        visit(BEACH);
        entry(INTRO);
        resume();
        return;
    }
    if (mode == WON) {
        memset(lastAnswer, 0, sizeof(lastAnswer));
        memset(storyState, 0, sizeof(storyState));
        memset(seen, 0, sizeof(seen));
        introduced = 0;
        mode = TITLE;
        moving = 0;
        visit(BEACH);
        song = 0;
        draw();
        return;
    }
    if (mode == SPEECH) {
        resume();
        return;
    }
    if (mode == CHAT || mode == BATTLE) {
        if (hover == NONE && mode == BATTLE)
            return;
        if (mode == CHAT && hover != NONE && hover < count - 1 && askedCount < 8)
            asked[askedCount++] = labelsAt[hover];
        scriptPC = options[hover == NONE ? count - 1 : hover];
        resume();
        return;
    }
    if (room == ISLAND) {
        if (cursorY < 120)
            sceneClick();
        return;
    }
    if (moving) {
        moving = 0;
        resetVerb();
        draw();
    }
    if (defaultLook()) {
        if (mainVerb(hover) == EXAMINE) {
            target = hover;
            verb = EXAMINE;
            arrive();
            return;
        }
        if (previous != hover) {
            pendingTap = hover;
            firstTapFrame = frame;
            return;
        }
        if (hover >= POCKET) {
            u8 i = hover - POCKET;
            if (mainVerb(hover) == UNCORK) {
                run(END + i - STICK, UNCORK, 0);
                return;
            }
            verb = USE;
        } else {
            verb = mainVerb(hover);
            sentence();
        }
    }
    if (cursorY < 120) {
        sceneClick();
        return;
    }
    if (hover == NONE)
        resetVerb();
    else if (hover >= POCKET) {
        inventory(hover - POCKET);
        return;
    } else {
        verb = hover - BUTTON;
        item = 0;
        verbSelected = 1;
    }
    draw();
}
static void pointer(u8 joystick, u8 speed) {
    u8 old = hover;
    if (joystick & JOY_UP)
        cursorY = cursorY < speed ? 0 : cursorY - speed;
    if (joystick & JOY_DOWN)
        cursorY = cursorY > 199 - speed ? 199 : cursorY + speed;
    if (joystick & JOY_LEFT)
        cursorX = cursorX < speed ? 0 : cursorX - speed;
    if (joystick & JOY_RIGHT)
        cursorX = cursorX > 159 - speed ? 159 : cursorX + speed;
    hover = hit();
    if (old != hover) {
        if (mode == PLAY) {
            if (!verbSelected && verb == WALK) {
                u8 v = mainVerb(old);
                if (v != NONE)
                    highlight(BUTTON + v, 0);
                v = mainVerb(hover);
                if (v != NONE)
                    highlight(BUTTON + v, 0);
            }
            highlight(old, 0);
            highlight(hover, 1);
            if (!moving || room == ISLAND)
                sentence();
        } else {
            if (old != NONE)
                put(replyStartRow[old], 1, 7, " ");
            if (hover != NONE)
                put(replyStartRow[hover], 1, 7, ">");
        }
    }
    sprites();
}
