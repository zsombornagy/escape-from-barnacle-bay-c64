/* A cast advances in the main loop, independently of blocking action poses. */
/* Off the quay the two pointer sprites become the pole and line.
   Pruitt uses sprite 6, leaving 7 free for the float. Slots 26-28
   are scratch space for the beach foreground mask in other rooms. */
static u8 castStart;
static void castRod(void) {
    static const u8 pole[] = {0, 0, 31, 0,  0, 225, 0,  3, 1, 0,  12, 1, 0,   48, 1, 0,   192, 1,
                              3, 0, 1,  12, 0, 1,   48, 0, 1, 96, 0,  1, 192, 0,  1, 128, 0,   1};
    static const u8 bobber[] = {0, 16, 0, 0, 56, 0, 0, 56, 0, 0, 16, 0};
    u8 i;
    left = 0;
    sprites();
    VIC_SPRITE_ENABLE = HERO_MASK | PRUITT_MASK;
    memset((void *)0xc680, 0, 192);
    memcpy((void *)0xc680, pole, sizeof(pole));
    for (i = 38; i < 63; i += 3)
        REG(0xc680 + i) = 1;
    for (i = 1; i < 55; i += 3)
        REG(0xc6c0 + i) = 16;
    REG(0xc6c0 + 58) = 0xc7;
    REG(0xc6c0 + 60) = 3;
    REG(0xc6c0 + 62) = 192;
    memcpy((void *)0xc700, bobber, sizeof(bobber));
    SCREEN[1016] = 26;
    SCREEN[1017] = 27;
    SCREEN[1023] = 28;
    VIC_SPRITE_X_HIGH = faceHigh;
    REG(0xd000) = 179;
    REG(0xd001) = 122;
    REG(0xd002) = REG(0xd00e) = 191;
    REG(0xd027) = 7;
    REG(0xd028) = 1;
    REG(0xd02e) = 10;
    mode = FISHING;
    castStart = frame;
}
static void fishTick(void) {
    /* 20 beats of 100 ms. Drop, drift, two sharp tugs, lift. */
    static const u8 drop[] = {0,  6,  12, 17, 18, 17, 16, 17, 18, 17,
                              16, 17, 20, 16, 20, 18, 15, 10, 5,  0};
    u8 beat = (u8)(frame - castStart) / (PAL_FLAG ? 5 : 6);
    if (beat < sizeof(drop)) {
        REG(0xd003) = 125 + drop[beat];
        REG(0xd00f) = 141 + drop[beat];
        VIC_SPRITE_ENABLE = 255;
        return;
    }
    VIC_SPRITE_ENABLE = HERO_MASK | PRUITT_MASK;
    SCREEN[1016] = 24;
    SCREEN[1017] = 25;
    SCREEN[1023] = 31;
    REG(0xd028) = REG(0xd02e) = 0;
    mode = PLAY;
    run(WATER, USE, ROD);
}
