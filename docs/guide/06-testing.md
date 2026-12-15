## Testing the escape

A successful playthrough answers one question. Can someone win? An adventure also needs a second check. Can someone *still* win after trying things in an unexpected order?

### Searching for dead ends

The story checker reads the scripts from the packaged CRT. Starting from the intro, it tries actions, inventory combinations and conversation replies. It records the decisions that lead from one state to another, then searches backwards from victory. Any reachable state missing from that reverse search is a dead end.

| Story check | Result for this build |
| --- | ---: |
| Actions and replies considered | 4,863,564 |
| Reachable decision states | 53,640 |
| States with no path to victory | 0 |

The search groups equivalent outcomes and ignores cosmetic variations such as rotating greetings. It cannot tell whether an object is hard to see, a joystick press is missed or a scanline flickers.

### Playing through the emulator

A second test drives VICE by supplying joystick values immediately after the game reads port 2. It inspects screen memory, sprite pointers and changing bitmap bytes. It checks dialogue choices, losing and retrying the battle, reaching the ending and starting again.

The display test compares a strip of pixels across 390 frames on each video standard. It moves the cursor across the split because sprite fetches can change the timing. Both PAL and NTSC runs passed in VICE. Physical C64 testing is still outstanding.

### Playing this page

The browser loads the EmulatorJS interface and downloads the VICE core from npm when you choose Play. It checks the archive's SHA-256 digest before loading the emulator. Keyboard and touch input act as a joystick on port 2.

The cartridge filename contains a digest of its contents. Updates often leave the ROM exactly the same size, so length alone would let a cached copy survive a new release. The download link serves those same bytes under the familiar name `barnacle.crt`.
