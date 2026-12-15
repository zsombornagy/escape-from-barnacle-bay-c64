## Testing and browser deployment

### Detecting dead ends

`explore.py` reads the scripts from the packaged CRT and builds a graph of reachable game states. Each edge represents a player action or dialogue choice. A second traversal starts at victory and follows the edges backwards. Any state the first traversal reached but the second missed leaves the player unable to finish.

| Story check | Result for this build |
| --- | ---: |
| Actions and replies considered | 4,863,564 |
| Reachable decision states | 53,640 |
| States with no path to victory | 0 |

The counts group equivalent outcomes and exclude cosmetic variations such as rotating greetings. The search covers story logic. Input timing and rendering require separate tests.

### PAL and NTSC tests

`test.py` sets a breakpoint in VICE immediately after the game reads port 2. It supplies joystick values and checks the resulting screen memory. The playthrough includes a lost battle, a successful retry and a restart after the ending.

The display test compares a strip of pixels across 390 frames on each video standard. It moves the cursor across the split because sprite fetches can change the timing. Both PAL and NTSC runs passed in VICE. Physical C64 testing is still outstanding.

### GitHub Pages

GitHub Actions generates this page from Markdown on each push to the main branch. The browser loads the EmulatorJS interface and downloads the VICE core from npm when you choose Play. It checks the archive's SHA-256 digest before loading the emulator. Keyboard and touch input act as a joystick on port 2.

EmulatorJS can reuse a cached ROM if the filename and byte count match. Every build of this cartridge has the same size, so the site includes a hash of the CRT in its URL. The download link saves the file as `barnacle.crt`. The footer identifies the Git commit used to build the page.
