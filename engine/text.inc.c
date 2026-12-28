/* Character output shared by the verb panel and dialogue. */
static u8 *chars = SCREEN, *inks = COLOR;

static void put(u8 row, u8 col, u8 ink, const char *s) {
    unsigned p = PANEL_OFFSET + 40 * row + col;
    while (*s && p < 1000) {
        chars[p] = *s++ & 63;
        inks[p++] = ink;
    }
}
static u8 wrap(char *s, u8 r, u8 start, u8 color) {
    u8 c = start, n;
    char word[40];
    while (*s) {
        n = 0;
        while (*s && *s != ' ')
            word[n++] = *s++;
        if (*s)
            ++s;
        word[n] = 0;
        if (c + n > 39) {
            ++r;
            c = start;
        }
        put(r, c, color, word);
        c += n + 1;
    }
    return r + 1;
}
