/* Render speech and build the list of visible conversation or battle replies. */
static void dialog(void) {
    u8 i, y = 1;
    if (mode == SPEECH) {
        put(0, 1, 7, actorName(who));
        wrap(speech, 2, 1, 1);
        put(9, 30, 3, "fire >");
        return;
    }
    put(0, 1, 7, mode == BATTLE ? "boast battle" : actorName(who));
    for (i = 0; i < count; i++) {
        loadText(labelsAt[i]);
        replyStartRow[i] = y;
        chars[PANEL_OFFSET + 40 * y] = '1' + i;
        inks[PANEL_OFFSET + 40 * y] = 3;
        y = wrap(speech, y, 2, 13);
        replyEndRow[i] = y;
    }
    hover = hit();
    if (hover != NONE)
        put(replyStartRow[hover], 1, 7, ">");
}
static void draw(void) {
    chars = PANEL_TEXT;
    inks = PANEL_INK;
    memset(chars + PANEL_OFFSET, 32, 400);
    if (mode == TITLE || mode == WON) {
        if (mode == TITLE) {
            sprites();
            put(0, 8, 7, "escape from barnacle bay");
            put(5, 11, 3, "joystick in port 2");
            put(7, 14, 13, "fire to play");
        } else {
            VIC_SPRITE_ENABLE = 0;
            put(3, 16, 7, END_TAIL);
            put(9, 11, 13, "fire to play again");
        }
    } else {
        if (mode == PLAY)
            panel();
        else
            dialog();
        sprites();
    }
    showPanel();
    chars = SCREEN;
    inks = COLOR;
}
static void resetVerb(void) {
    verb = WALK;
    item = verbSelected = 0;
}
static void choices(u8 battle) {
    static const u8 learned[] = {F_know_c1, F_know_c2, F_know_c3};
    u8 i, k, n = next(), list[MAX_REPLIES], lame[BATTLE_SIZE - 3];
    unsigned base = scriptPC;
    mode = battle ? BATTLE : CHAT;
    count = 0;
    if (battle) {
        for (i = 0; i < BATTLE_SIZE - 3; i++)
            lame[i] = 3 + i;
        shuffle(lame, BATTLE_SIZE - 3);
        for (i = 0; i < 3; i++) {
            if (storyState[learned[i]])
                list[count++] = i;
            list[count++] = lame[i];
        }
        shuffle(list, count);
    } else {
        for (i = 0; i < n; i++) {
            unsigned label = address();
            for (k = 0; k < askedCount; k++)
                if (asked[k] == label)
                    break;
            if (k == askedCount)
                list[count++] = i;
            scriptPC += 2;
        }
    }
    for (i = 0; i < count; i++) {
        k = list[i];
        scriptPC = base + 4 * k;
        labelsAt[i] = address();
        options[i] = address();
    }
}
