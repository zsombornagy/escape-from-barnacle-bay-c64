/* Read compressed text and little-endian story offsets from the cartridge. */
static char speech[256];
static unsigned asked[MAX_REPLIES], lastAnswer[QUESTIONS];
static u8 askedCount;
static u8 who, seen[SEEN], randomByte = 1;
static unsigned scriptPC, options[MAX_REPLIES], labelsAt[MAX_REPLIES];
extern u8 __fastcall__ storyByte(unsigned address);
static u8 next(void) {
    return storyByte(scriptPC++);
}
static unsigned address(void) {
    unsigned lo = next();
    return lo + 256u * next();
}
static void entry(unsigned id) {
    scriptPC = id * 2;
    scriptPC = address();
}
static u8 pairs[256];
static u8 loadText(unsigned at) {
    u8 n = 0, c, mentions = 0;
    c = storyByte(at++);
    if (c < 32) {
        mentions = c;
        c = storyByte(at++);
    }
    while (c) {
        if (c >= 128) {
            c <<= 1;
            speech[n++] = pairs[c];
            c = pairs[c + 1];
        }
        speech[n++] = c;
        c = storyByte(at++);
    }
    speech[n] = 0;
    return mentions;
}
static u8 roll(u8 n) {
    /* The 3,5,4 xorshift visits all 255 nonzero byte values. */
    randomByte ^= randomByte << 3;
    randomByte ^= randomByte >> 5;
    randomByte ^= randomByte << 4;
    return randomByte % n;
}
static void shuffle(u8 *list, u8 n) {
    u8 i, t;
    while (n > 1) {
        i = roll(n);
        --n;
        t = list[i];
        list[i] = list[n];
        list[n] = t;
    }
}

static void loadDictionary(void) {
    u8 index = 0;
    /* The byte index wraps to zero after all 128 two-character pairs. */
    do {
        pairs[index] = storyByte(DICTIONARY + index);
    } while (++index);
}
