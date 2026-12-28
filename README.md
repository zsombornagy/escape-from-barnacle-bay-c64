# Escape from Barnacle Bay • Commodore 64

[**Play Escape from Barnacle Bay in your browser**](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/)

Fennimore Pike wakes up on the beach. His ship has sailed without him. Get the boat seaworthy, deal with the dockmaster and beat Captain Hardtack at his own game.

This is a 128 KiB Commodore 64 cartridge port of [the web adventure](https://zsombornagy.github.io/escape-from-barnacle-bay/). The original was built with Claude Code. The port was developed with Codex, including the C and 6502 assembly engine, the artwork conversion tools and the automated playthrough in VICE.

The tests drive the joystick, read dialogue back from C64 screen memory and compare rendered frames pixel by pixel. A separate [story search](docs/guide/06-testing.md) checks that every reachable decision state in its model still has a route to the ending. The cartridge has passed PAL and NTSC playthroughs in VICE. Physical hardware remains unverified.

![Twilight beach walk and animated tavern greeting captured in VICE](docs/walk.gif)

## Direction and playtesting

Zsombor Nagy directed both versions. The first C64 prototype used static scenes and a list of targets. Zsombor asked for a walking character, nine verbs and a joystick-controlled crosshair. During playtesting, a button press just after an automatic dialogue advance could skip the next line. He chose manual advancement and dropped the synthesized voices.

The [portrait studies](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/faces.html) document another round of decisions. Zsombor rejected heavy outlines, compared faces against their actual backgrounds and chose Fennimore’s nose and mouth from different drawings. He also spotted the jungle moving during Barnaby’s jig. The resulting regression test checks every pixel outside Barnaby’s silhouette across both performances.

Codex made most of the commits while implementing and testing these decisions. The commit history retains those original author credits.

## Play in a browser

[Launch the C64 player](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/) and choose **Play cartridge**. Use the arrow keys to move the crosshair and Space to select or continue dialogue. On a phone, use the touch pad and **Select**. Both Space and Select stand in for the joystick button marked **FIRE** on the title screen. A recent browser with WebGL and WebAssembly is required. The player fetches the VICE core from npm on demand.

On pushes to `main`, GitHub Actions regenerates the artwork and story, rebuilds the cartridge, compares it byte for byte with the checked-in CRT and runs `make check` before publishing. For a local preview on Linux, run `sh build-site.sh` and `python3 -m http.server 8000 -d _site`, then open `http://localhost:8000`.

## A route through the source

[Building the cartridge and reading the C code](docs/guide/07-engine.md) follows one cast of the fishing rod from the source files through the frame loop to the story interpreter.

| Area | Starting point |
| --- | --- |
| Frame loop | [engine/game.c](engine/game.c) initializes the cartridge and waits for each raster tick. |
| Input and movement | [Input](engine/input.inc.c) handles keyboard shortcuts and button presses. [Movement](engine/movement.inc.c) routes Fennimore to a target and starts the action on arrival. |
| Dialogue and puzzles | [The compiler](pipeline/story.py) translates [editable scripts](content/README.md) into bytecode. [The interpreter](engine/interpreter.inc.c) executes it until a line or choice needs input. |
| Animation | [Motion generation](pipeline/motion.py) prepares poses and scenery changes. [Interactions](engine/interactions.h) plays them during actions. |
| Video and sound | [hardware.s](engine/hardware.s) switches display modes and advances the SID player on raster interrupts. |
| Cartridge | [The packer](pipeline/pack.py) lays out sixteen banks. [The boot code](engine/boot.s) copies the resident program into RAM. |
| Verification | [The story search](tests/explore.py) checks for dead ends. [The emulator driver](tests/vice.py) plays through VICE. [The illustration tools](docs/tools/) check captured pixels and generate the guide. |

The C implementation files ending in `.inc.c` are included once by `engine/game.c`. This lets cc65 compile the game as one translation unit with private functions and shared static state. The [hardware notes](docs/hardware.md) document RAM ownership, cartridge space and limits on inventory, targets and sprites.

## Illustrated guide

The [screen layers](docs/guide/01-screen.md), [room and island comparisons](docs/guide/02-rooms.md), [sprite animation](docs/guide/03-motion.md), [dialogue](docs/guide/04-story.md), [memory layout](docs/guide/05-cartridge.md) and [tests](docs/guide/06-testing.md) are the source for the public guide. The [opening copy and controls](docs/guide/00-play.md) also come from Markdown. Edit the numbered files and run `sh build-site.sh` with Node.js 20, curl and GNU coreutils. The numbered chapters become sections of [Inside the cartridge](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/#guide). Images use relative paths under `docs/guide/images/`.

The [face comparison](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/faces.html) shows the original artwork, the cartridge portraits and the palette studies. The [animation gallery](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/animations.html) has 45 loops with slow playback and frame controls.

To refresh the diagrams, use the unfiltered PAL VICE setup below with default borders. The picture labels use DejaVu Sans. In a second terminal, run the capture and preview tools.

```sh
shots=$(mktemp -d)
ACTIONS=1 PREVIEW=1 NUMBER_KEYS=1 SKIP_OFFER=1 SHOTS="$shots" python3 -m tests.vice
python3 -m docs.tools.guide_art "$shots"
python3 -m docs.tools.animation_preview "$shots"
python3 -m docs.tools.face_preview
python3 -m studies.scene_preview
python3 -m studies.pruitt_preview
make beaches
python3 -m docs.tools.beach_preview
```

The checks cover the assembled screen layers, the foreground mask during the palm crossing, the jungle behind Barnaby during both jigs and Fennimore’s head during pickups. The animation exporter checks the pixels and timing of every GIF against its source frames. The site build uses the checked-in pictures and needs neither VICE nor the original source.

## Play the cartridge edition

Copy **[barnacle.crt](barnacle.crt)** to your Kung Fu Flash SD card. With the computer off, connect the cartridge and a joystick in **port 2**. Power up, launch the CRT in the cartridge browser and press the joystick button at the title screen. For VICE, run `x64sc -cartcrt barnacle.crt` and map a joystick to port 2.

The main cartridge opens on the **Twilight** beach. [Compare the beach designs](docs/beaches.png). The optional Afterglow build has a warmer sunset and the same story.

Move the crosshair in eight directions. Hold a direction to accelerate or tap for precision. The crosshair turns yellow over a target. Press the joystick button to select. The keyboard shortcuts follow the verb grid.

| Q · Give | W · Pick up | E · Use |
| --- | --- | --- |
| A · Open | S · Look at | D · Push |
| Z · Close | X · Talk to | C · Walk to |

- With no verb selected, press once to look at an object or character. Click the ground to walk or an exit to leave. Selecting **Walk to** explicitly lets you approach an object without examining it.
- On the island map, press the button over a named place to enter it. Anywhere else on the map, Fennimore walks to the nearest point on the trail and stops. A new click redirects him mid-walk.
- **Press twice** on the same target within about 0.35 seconds to use the highlighted verb. In your pockets this opens the bottle, searches an unsearched boot or selects an item for **Use**.
- Choose **Look at**, **Pick up**, **Talk to**, **Open**, **Close** or **Push**, then click a target. You can also open or inspect an item in your pockets.
- For **Use** and **Give**, click the verb, an inventory item and finally the target. The cyan sentence above the panel shows your selection. Choose another verb to cancel.
- Every spoken line stays on screen until you press the button. Release and press again for the next line. Holding the button never skips ahead. Select a reply with the crosshair or press its number key (1–8). Choose Goodbye or click outside the conversation to leave. In a Boast Battle, the replies you have learned appear alongside the bad ones.

The [earlier single-load PRG](barnacle.prg) is also included. It has static scenes and different controls. Left and right select targets, up and down select actions, and the joystick button confirms. Its source is at commit `63d673d`.

## Art and sound

[Compare the room artwork](docs/room-notes.md) · [Early NPC size and outline study](docs/cast-options.png)

The preview combines two clips recorded in PAL VICE. The cast blinks, the birds move their wings and the speakers silently mouth their lines. Room music continues during conversations. The ending stills are silent.

## Cartridge architecture

This adaptation of [the original web game](https://zsombornagy.github.io/escape-from-barnacle-bay/) uses the island map, fishing sequence, conversations and ending from web release `2026.12.27-1`. The [editable game data](content/README.md) lives in this repository. `pipeline/story.py` compiles the JSON into cartridge scripts. The C64 follows those scripts for greetings, conversation choices, item exchanges and battle replies. For example, Barnaby only offers the signing question once you have the form.

![Barnaby’s first conversation on the left and later questions on the right, captured in VICE](docs/guide/images/questions.png)

A double press corresponds to a right click in the original web game. Each room has a walkable floor and fixed interaction points. Fennimore walks around the crab while it guards the bottle and passes in front of Barnaby and his log in the jungle. There is no voice-over or saved progress.

The 128 KiB Ocean cartridge boots from bank 0, which also holds the foreground masks and reversible scenery changes. A small loader running in the cassette buffer copies banks 1–3 into RAM at `$0801`. Banks 4–8 hold the rooms, bank 9 holds Fennimore’s poses and animated props and banks 10–13 hold the story. Bank 14 holds the supper picture and bank 15 contains the island map. The two sea pictures share spare space in banks 4–8 and 15. Each room has a dedicated 8 KiB bank, selected at `$DE00` on entry. Only the active picture occupies VIC memory. Small patches update objects as puzzles progress. During the build, `pipeline/animate.py` reads each room’s palette and compiles reversible bitmap changes for the NPCs. Two single-color sprites draw the finer features of the faces. The birds and crab animate directly in the bitmap.

The VIC-II displays 160 × 120 multicolor pixels above ten text rows. Two stacked multicolor sprites draw Fennimore’s body. Two more add the white hat and apron in high resolution. The six walking frames and idle pose are mirrored for left and right. Two more sprites form the crosshair and shadow. A raster interrupt changes display modes and advances eight SID arrangements of the original scores. Pitch is tuned for PAL.

## Build and test

The reference build uses Debian 13, cc65 2.19, Make, Python 3.13 and VICE 3.9’s `cartconv`. For the artwork tools, install the tested versions with `python3 -m pip install -r requirements.txt` in a virtual environment. Run `make -B` to build the cartridge. The generated graphics, music and scripts in `data/` are included. To regenerate everything from `content/`, run `make assets && make -B`. No web checkout or JavaScript runtime is needed to build the cartridge. The [optional web importer](content/README.md#reviewing-a-web-release) can compare releases and merge selected changes into the local JSON. Run `make beaches` to regenerate the Twilight and Afterglow cartridges from the same source.

### Reproduce the CI checks

Run `make verify` from the repository root. It tests the importer, builds from editable sources in a temporary directory, compares the full `data/` tree and cartridge with the checkout, then runs the story search on the rebuilt CRT. The checkout stays untouched. For an intentional game change, regenerate the assets and cartridge before running verification.

### Check for dead ends

Run `make check` for the main cartridge or `python3 -m tests.explore twilight.crt` and `python3 -m tests.explore afterglow.crt` after building the optional editions. The bot reads the packaged story scripts, tries verb and item combinations and dialogue replies, then works backwards from victory. It fails if any reachable decision leaves the player without a path to the ending.

The current story check covers 334,203,584 actions and replies across 2,484,160 decision states. The search models the interpreter and input rules separately in Python. It groups equivalent outcomes and cosmetic greeting variants and covers the possible shuffled battle replies. It allows repeated topics within a conversation and assumes visible targets are selectable. The result applies to this model. Joystick timing, movement and rendering need separate testing.

### Play through in VICE

The main cartridge passed on PAL and NTSC in VICE. Twilight is the default. Afterglow has also passed on PAL. Physical hardware remains untested.

Run `make playtest` from the repository root to test the checked-in cartridge. It runs the beach movement checks and a full playthrough on both PAL and NTSC, including the screen split and held-button checks. PAL uses numbered replies and NTSC uses the joystick. Each run starts a fresh emulator and removes its temporary screenshots afterwards.

This requires Python 3 with Pillow, VICE 3.9 (`x64sc` on PATH) and C64 system ROMs configured in VICE. Alternatively, `make playtest C64_ROMS=/path/to/C64` accepts a directory with one file each starting with `kernal`, `basic` and `chargen`. On headless Linux, install `xvfb` and `xauth`. The ROMs are supplied locally and the emulator tests run separately from CI.

For an individual test or a screenshot capture, launch VICE manually.

```sh
x64sc -pal -cartcrt barnacle.crt -remotemonitor -remotemonitoraddress ip4://127.0.0.1:6522
```

Once the title appears, run `python3 -m tests.vice` in another terminal. Use `-ntsc` instead of `-pal` for NTSC. The test sets a breakpoint immediately after the port read, supplies joystick values, checks walking frames, NPC bitmap changes and screen RAM, and closes the emulator after replay. Set `NUMBER_KEYS=1` to choose replies through the keyboard matrix during the playthrough. It contains spoilers.

With `ACTIONS=1 CHECK_HELD=1`, the test records action frames and holds the joystick button across the driftwood pickup to check that the next line stays visible.

For the raster split regression test, install Pillow and run `CHECK_SPLIT=1 python3 -m tests.vice` against a fresh VICE instance with default borders. It compares the lower right edge of the scene across 390 frames as the cursor crosses the boundary between the bitmap and text.

For a short beach test, run `CHECK_BEACH=1 python3 -m tests.vice` against a fresh VICE instance. It reads sprite positions and verb colours to check single-press Look, explicit Walk to, the crab detour and the distance covered in one second.

## License

The [MIT License](LICENSE) covers the original code, tools, documentation and game content in this repository. This includes the artwork, characters, animations, music, story, dialogue, puzzles and cartridge images. You can reuse individual assets, make adaptations and sell copies. Include the copyright and permission notices from the license with copies or substantial portions of the work you reuse.

Third-party software, including EmulatorJS and VICE, remains under its own licenses.
