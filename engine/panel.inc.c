/* Build the sentence, inventory rows and contextual verb highlights. */
static char *itemLabels[] = {ITEM_LABELS};
static char *names[] = {CAST_NAMES};
/* Fennimore has no room hotspot. END represents his lines. */
static const u8 actors[] = {END, HERMIT, CAPTAIN, CLERK, MERCHANT, MOLLY, BIRD, GULL, NONE};
static char *strangers[] = {STRANGERS};
static u8 introduced;
static char *actorName(u8 id) {
    if (*strangers[id] && !(introduced & (1 << (id - 1))))
        return strangers[id];
    return names[id];
}
static char *targetName(u8 id) {
    u8 i;
    for (i = 1; i < 6; i++)
        if (actors[i] == id && *strangers[i])
            return actorName(i);
    return spots[id].name;
}
static u8 defaultLook(void) {
    return verb == WALK && !verbSelected && hover != NONE &&
           (hover >= POCKET || (hover < END && spots[hover].verb != GO));
}
static const char *itemName(u8 i) {
    return i == ROD ? spots[POLE].name : itemLabels[i - STICK];
}
static void sentence(void) {
    u8 shown = defaultLook() ? EXAMINE : verb;
    u8 col = 1;
    u8 direct = chars == SCREEN;
    chars = PANEL_TEXT;
    inks = PANEL_INK;
    memset(chars + PANEL_OFFSET, 32, 40);
    if (room != ISLAND) {
        put(0, col, 3, labels[shown]);
        col += strlen(labels[shown]) + 1;
    }
    if (item) {
        put(0, col, 7, itemName(item));
        col += strlen(itemName(item)) + 1;
        put(0, col, 3, verb == GIVE ? "to" : "with");
        col += verb == GIVE ? 3 : 5;
    }
    if (hover < END)
        put(0, col, 1, targetName(hover));
    else if (hover >= POCKET && hover != NONE)
        put(0, col, 1, itemName(hover - POCKET));
    if (direct) {
        memcpy(SCREEN + PANEL_OFFSET, chars + PANEL_OFFSET, 40);
        memcpy(COLOR + PANEL_OFFSET, inks + PANEL_OFFSET, 40);
        chars = SCREEN;
        inks = COLOR;
    }
}
static u8 mainVerb(u8 h) {
    static const u8 primary[] = {EXAMINE, PICK, SPEAK, WALK, USE};
    if (h == NONE)
        return NONE;
    if (h >= POCKET)
        return h == POCKET + BOTTLE || (h == POCKET + BOOT && !storyState[F_bootEmpty]) ? UNCORK
                                                                                        : USE;
    if (h >= END)
        return NONE;
    if (h == GLASS && !crabGone)
        return EXAMINE;
    return primary[spots[h].verb];
}
static u8 litVerb(void) {
    if (verbSelected || verb != WALK)
        return verb;
    return mainVerb(hover);
}
static void highlight(u8 h, u8 on) {
    u8 i;
    if (room == ISLAND || h == NONE || h < BUTTON)
        return;
    if (h < POCKET) {
        i = h - BUTTON;
        put(5 + 2 * (i / 3), columns[i % 3], on ? 1 : litVerb() == i ? 7 : 13, labels[i]);
    } else {
        for (i = 0; i < ITEM_COUNT; i++)
            if (slots[i] == h - POCKET) {
                put(pocketRow + (i >> 1), i & 1 ? 32 : 22,
                    on                 ? 1
                    : item == slots[i] ? 7
                                       : 15,
                    itemLabels[slots[i] - STICK]);
                break;
            }
    }
}
static void panel(void) {
    u8 i, n = 0, x, y;
    if (room == ISLAND) {
        hover = hit();
        sentence();
        return;
    }
    memset(slots, 0, sizeof(slots));
    /* Expand upwards only when the five normal rows are full. */
    /* The form changes state in place. Both halves of its row select it. */
    if (storyState[FORM] || storyState[SIGNED]) {
        slots[0] = slots[1] = storyState[SIGNED] ? SIGNED : FORM;
        n = 2;
    }
    for (i = STICK; i < ITEM_LIMIT; i++)
        if (i != FORM && i != SIGNED && storyState[i])
            slots[n++] = i;
    pocketRow = n <= 10 ? 5 : 10 - ((n + 1) >> 1);
    for (n = 0; n < ITEM_COUNT && slots[n]; n++) {
        i = slots[n];
        if (n == 1 && i == slots[0])
            continue;
        x = n & 1 ? 31 : 21;
        y = pocketRow + (n >> 1);
        chars[PANEL_OFFSET + 40 * y + x] = 64 + i - STICK;
        inks[PANEL_OFFSET + 40 * y + x] = 7;
        put(y, x + 1, item == i ? 7 : 15, itemLabels[i - STICK]);
    }

    hover = hit();
    for (i = 0; i < VERB_COUNT; i++)
        put(5 + 2 * (i / 3), columns[i % 3], litVerb() == i ? 7 : 13, labels[i]);
    highlight(hover, 1);
    sentence();
}
