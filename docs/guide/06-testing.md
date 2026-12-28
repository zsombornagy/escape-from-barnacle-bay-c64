## Testing the story and the running cartridge

Fennimore needs the coin inside an old boot. He can also give the boot to Barnaby before searching it. A test that always takes the coin first would miss a possible dead end.

### Searching for dead ends

The program `tests/explore.py` reads the story instructions from the cartridge. A separate Python interpreter models their effects. It uses the room definitions to restrict walking to exits and disables inventory actions on the island map. It keeps a record of the current room, the inventory, the story flags and any pending choice. Together those values describe a **state**. Walking to another room or answering a question can lead to another state.

### A missing coin in four states

Suppose Barnaby kept the boot **and** the coin inside it. The diagram shows that hypothetical rule, with the rest of the puzzles condensed into one arrow.

![Forward search reaches Boot found, Coin found, Victory and Coin lost. Tracing backwards from Victory reaches Coin found and Boot found, leaving Coin lost unmarked.](images/boot-search.png)

The first pass starts at **Boot found**. Searching the boot leads to **Coin found**. Giving it away unopened leads to **Coin lost**. The first route eventually reaches **Victory**, so a playthrough that follows only that route would pass.

As it discovers each state, the search records which states led there. For example, the list for **Coin found** includes **Boot found**. This list points in the opposite direction to the moves a player can make.

The second pass starts at **Victory** and follows those lists backwards. It marks **Coin found**, then **Boot found**. The player can still win from both. **Coin lost** stays unmarked. Even if Fennimore could walk back and forth between the beach and the docks forever, none of those moves would put the coin back in his pocket.

In the actual game, Barnaby hears the doubloon rattling inside the boot and hands it back. In `content/scripts.json`, script `s261` sets both `flag:bootEmpty` and `has:coin`. That second assignment keeps the purchase at Quibble’s shop possible.

### The full search

The search only needs to explore a state once. Two walks that end in the same room with the same inventory, flags and pending choice have the same possible next moves in the model. The program still records both routes into that state for the backwards pass.

| Story check | Result for this build |
| --- | ---: |
| Actions and replies considered | 334,203,584 |
| Reachable decision states | 2,484,160 |
| States with no path to victory | 0 |

The result applies to the model. Differences between the Python rules and the C engine could hide a dead end. It ignores variations in greetings and lets you revisit a topic without first leaving the conversation. It also assumes you can select the object you want. A fishing rod with a perfectly good script and a misplaced click area would pass this test.

### Comparing the two interpreters

The game keeps a story flag for finding the stick and a separate inventory slot for carrying it. These values usually agree. A test can set just the inventory slot, run the same action through both interpreters and compare the list of visible objects. The C engine hides the stick on the beach. A copy of the Python rule deliberately changed to read the story flag leaves it visible. The test checks that the comparison catches the difference.

For these comparisons, a desktop C compiler builds the game’s script interpreter, reply selection and object visibility code into a small test program. It reads the same story bytes as the search. Drawing, sound and bank switching are left out. A conversation test supplies the labels of questions already asked and checks that the final goodbye runs automatically. The exhaustive search leaves those labels out of the state, so it can offer a topic earlier than the game would. That extra choice could hide a blocked conversation. The battle test compares the union of replies over several shuffles with the choices in the search.

### Playing through the joystick port

A second program, `tests/vice.py`, runs the cartridge in VICE, a C64 emulator. It stops the processor just after the game reads the joystick, supplies the value that a real joystick would produce and lets the processor continue. To pick up the rod, the test has to move the crosshair to the right part of the screen and press the joystick button.

It reads the text back from screen memory to check the result. The playthrough also asks Barnaby the same question on two visits, loses a Boast Battle, wins a later one and restarts the game after the ending.

### Testing the tests

During an independent review of the code written with Codex, Claude deliberately introduced three faults in a local copy to see which tests would catch them. Removing the button release check let a held press skip the line after a pickup. Shortening the detour around the crab put Fennimore too close to its claws. The VICE tests caught both changes.

The third change introduced a dead end. The story search reported **512,400 states with no route to victory** in that modified build. A single missing way out can affect every earlier decision that leaves the player dependent on it.

The emulator checks run with `make playtest` using locally supplied C64 ROMs. The story search runs with `make check` and needs no emulator.

### Checking the screen split on PAL and NTSC

Reading screen memory tells us which letters the game put in the panel. To check whether the VIC-II switches modes at the right moment, we need to see the pixels it actually draws.

The test moves the cursor to six heights on the left, above and below the boundary between the beach and the panel. At each height it captures 65 frames. Then it compares a strip four lines high on the right, where the picture should stay still. If moving the cursor changes even one pixel there, the check fails.

That’s 390 frames on each video standard. The PAL and NTSC runs passed in VICE. This build hasn’t been tested on a physical C64 yet.

### Checking individual animation frames

For each of Barnaby’s two jigs, `docs/tools/guide_art.py` compares 48 frames from VICE with the final frame where his boots are on the ground. It allows changes inside the standing outline and the outline at the current jump height, including the face sprite. A changed pixel anywhere else in the scene fails the check.

The pickup test works the other way round. In each of the 60 frames for the stick, coconut and bottle, `docs/tools/animation_preview.py` checks the visible dots of Fennimore’s hat and face against the standing sprite at the expected height.

### Matching the browser build to the cartridge

Every build fills a 128 KiB cartridge, so the file size alone can’t distinguish two versions. GitHub Actions builds the page from these Markdown chapters and includes part of the cartridge’s SHA-256 hash in the filename. A change to a single byte gives the browser a new address to request. Before publication the build checks that the player and the download link point to the same file and compares it byte for byte with `barnacle.crt`.

When you choose **Play cartridge**, the browser downloads the VICE core from npm and checks its SHA-256 digest. The arrow keys, Space and touch controls operate joystick port 2. The verb shortcuts and numbered replies use the emulated C64 keyboard. The browser runs the same cartridge you can load on a C64 with a Kung Fu Flash.
