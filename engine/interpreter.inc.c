/* Run story bytecode until a line of speech, menu or ending needs input. */
void __fastcall__ sea(u8 offset);
static void finale(u8 cue) {
    dismissLine();
    switch (cue) {
    case CUE_BOAT_BUDGES:
        rockBoat();
        return;
    case CUE_TAVERN:
        rowOut();
        visit(PUB);
        break;
    case CUE_SHOP:
        visit(SHOP);
        break;
    case CUE_JUNGLE:
        visit(WOODS);
        break;
    case CUE_BARNABY_JIGS:
        jig();
        return;
    case CUE_DOCK:
        visit(DOCK);
        break;
    case CUE_STAMP:
        stamp();
        return;
    default:
        room = STILL;
        faceHigh = faceEnable = VIC_SPRITE_ENABLE = 0;
        if (cue == CUE_SUPPER)
            loadRoom(10);
        else
            sea(cue == CUE_FOG ? 0 : 3);
        song = 8;
        return;
    }
    song = 1;
}

/* Consume effects in web order, yielding at a speech line or a choice. */
static void resume(void) {
    u8 op, key, k, n, changed = 0;
    unsigned off;
    talking = 0;
    mouthOpen = 0;
    speaker = NONE;
    setPose(0);
    mode = PLAY;
    if (stampDue) {
        stampDue = 0;
        stamp();
    }
    for (;;) {
        op = next();
        if (op == OP_STOP)
            break;
        if (op == OP_CUE) {
            finale(next());
            continue;
        }
        if (op == OP_WIN) {
            mode = WON;
            song = 7;
            break;
        }
        if (op == OP_MUSIC) {
            song = next() ? 6 : room + 1;
            continue;
        }
        if (op == OP_ENTER) {
            visit(next());
            continue;
        }
        if (op == OP_RETURN) {
            who = next();
            entry(MENUS + who);
            continue;
        }
        if (op == OP_TEST) {
            key = next();
            if (storyState[key])
                scriptPC += 2;
            scriptPC = address();
            continue;
        }
        if (op == OP_SET) {
            key = next();
            storyState[key] = next();
            changed = 1;
            /* The signed form is taken before the inspection line.
               Wait for the player to dismiss it before stamping. */
            if (key == SIGNED && !storyState[key] && room == DOCK)
                stampDue = 1;
            if (storyState[key])
                switch (key) {
                case F_happy:
                    jig();
                    break;
                case F_fed:
                    feed();
                    break;
                case F_cocoDown:
                    dropNut();
                    break;
                case F_crabGone:
                    scuttle();
                    break;
                case F_plugged:
                    rockBoat();
                    break;
                case F_unchained:
                    unlock();
                    break;
                }
            continue;
        }
        if (op == OP_MENU || op == OP_BOUT) {
            choices(op == OP_BOUT);
            if (mode == CHAT && count == 1) {
                scriptPC = options[0];
                continue;
            }
            break;
        }
        who = next();
        if (op == OP_AGAIN) {
            key = next();
            off = address();
            if (lastAnswer[key] != off) {
                lastAnswer[key] = off;
                ++scriptPC;
                n = next();
                scriptPC += 2 * n;
                continue;
            }
        }
        if (op != OP_SAY) {
            key = next();
            n = next();
            if (op == OP_RANDOM)
                k = roll(n);
            else {
                k = seen[key];
                seen[key] = (k + 1 == n) ? (op == OP_GREET) : k + 1;
            }
            scriptPC += 2 * k;
            off = address();
            scriptPC += 2 * (n - k - 1);
        } else
            off = address();
        k = loadText(off);
        if (who)
            introduced |= k;
        mode = SPEECH;
        break;
    }
    if (changed)
        updateObjects();
    draw();
    if (mode == SPEECH) {
        speaker = actors[who];
        animateLine(speech);
    }
}
static void run(u8 obj, u8 v, u8 it) {
    unsigned id = (unsigned)obj * STRIDE + v;
    if (it)
        id = (unsigned)obj * STRIDE + VERB_COUNT + (v == GIVE ? 0 : ITEM_COUNT) + it - STICK;
    resetVerb();
    askedCount = 0;
    entry(id);
    resume();
}
