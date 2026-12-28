## Building the cartridge and reading the C code

The docks picture on the player cover captures the moment just before a cast. The sentence already says **Use fishing rod with water**. At this point the game knows which item Fennimore is holding and where the crosshair is pointing. It still has to get him to the edge of the quay, animate the line and decide what he catches.

Those jobs run at different times. The build tools work out where the water is and which script to run. The C program decides when to run it. A small assembly routine changes the cartridge bank whenever the program needs another part of the story.

### From the source files to a CRT

A Commodore 64 running the game never opens a PNG or reads a JSON file. The build runs on a modern computer. The intermediate files in `data/` are included with the source, so a change to the walking code can be tested without converting the artwork again.

![Three build paths from C and assembly, room art and story JSON through the build tools to the sixteen numbered banks of barnacle.crt](images/build-banks.png)

The numbered strip is the cartridge laid out in order. **Bank 0** starts the machine and holds masks and scenery changes. **Banks 1–3** contain the program copied into RAM at startup. The music and the small inventory icons travel with that program because the assembler includes their bytes in `hardware.s`.

The green banks hold the five rooms (4–8), Fennimore’s poses and props (9), the supper picture (14) and the island map (15). The two pictures at sea fit into spare space at the ends of the room and map banks. That leaves **banks 10–13** together for the story. One continuous block lets the compiler give each line of dialogue a single offset, even when the line crosses a bank boundary.

### Files shared between build steps

Some of the Python output goes to the C compiler too. For example, `story.py` writes the dialogue bytes to `story.bin` and the location of the text dictionary to `story.h`. Moving the dictionary changes the number the C program uses to find it.

| Source | Build step | Result |
| --- | --- | --- |
| Room paintings, portraits and sprite drawings | Python chooses legal colors for each cell and packs the pixels into bytes. | Room bitmaps, sprite patterns and small lists of changes for animations |
| Room bounds and paths in `content/` | `pipeline/world.py` assigns numbers to targets and expands the island paths into individual steps. | `data/world.h`, a C header with tables of coordinates |
| Conversations, item rules and puzzles | `pipeline/story.py` compiles the branches and compresses the text. | `data/story.bin` for the cartridge and `data/story.h` for the C compiler |
| C and assembly in `engine/` | The cc65 tools compile the C, assemble the hardware routines and link them together. | `engine.prg`, the resident program, and a separate startup routine in `boot.bin` |
| Program, startup routine and generated data | `pipeline/pack.py` fills sixteen 8 KiB banks. VICE’s `cartconv` adds the Ocean cartridge headers. | `barnacle.crt`, the file used by the browser player and Kung Fu Flash |

From the repository root, `make` rebuilds the files affected by an edit. For example, a change to a conversation regenerates the script table and the C header that describes it. The command `make -B` forces every generator to run. A separate command, `make verify`, repeats the build in a temporary directory with an empty `data/` folder. It compares every generated file and the finished cartridge against the checkout, then runs the story search.

### The frame loop

At power-on the startup code copies the resident program into RAM. In `engine/game.c`, the function `main()` sets up the hardware, loads the text dictionary and inventory icons, and draws the title screen over the beach. The rest of the game runs inside this loop.

```c
for (;;) {
    lastFrame = frame;
    while (lastFrame == frame) {
    }
    animate();
    inputTick();
}
```

The empty loop waits for the video interrupt to change `frame`. The interrupt runs independently of the C code, so the variable is declared `volatile`. That tells the compiler to read its value again on each pass. Otherwise it could keep using the value it had already read.

Once the counter changes, `animate()` updates details such as eyes and mouths. Then `inputTick()` reads the joystick and decides which part of the game can advance. During a walk it can move Fennimore one step. During a cast it updates the fishing line. During speech it waits for a fresh button press.

The functions live in separate files such as `input.inc.c` and `movement.inc.c`. The C preprocessor inserts each file into `game.c` before compilation. This gives cc65 one program to compile. A variable declared `static` outside a function, such as `target`, can be shared by the included code that follows its declaration.

Room geometry is shared too. When a click lands inside the crab’s footprint, the game moves the destination to the nearest clear row. On each step, the walking code checks the same boundaries in `geometry.h` to decide when Fennimore can turn the corner.

### One cast across several frames

When the player selects the water, `press()` passes control to `sceneClick()`. The water covers a long strip below the quay. Its record contains both a rectangle for the crosshair and a single point where Fennimore can stand. Clicking anywhere in that rectangle gives him the same destination.

The next few calls to `walk()` move his feet toward that point. On arrival, `arrive()` checks three values.

```c
if (target == WATER && verb == USE && item == ROD) {
    castRod();
    return;
}
```

The double ampersands mean all three tests must pass. Using the rod on a different object or examining the water takes a different path. With this combination, `castRod()` borrows the cursor sprites, records the current frame and changes the mode to `FISHING`. The return hands control back to the frame loop.

In `engine/fishing.inc.c`, `fishTick()` divides the time since the cast by five frames on PAL or six on NTSC. Each result indexes a table of float heights. Twenty entries at about a tenth of a second each give a two-second cast. The video interrupt continues playing the music throughout.

### From three C arguments to a line of dialogue

When the float comes back up, the game restores the cursor and calls `run(WATER, USE, ROD)`. These three numbers identify a single entry in the story table.

Each target has 45 entries. The first nine are ordinary verbs, the next eighteen are ways to give an item, and the final eighteen are ways to use one. The water is target 13 and the rod is item 5 when counting from zero. The table entry for this cast is therefore `13 × 45 + 9 + 18 + 5 = 617`.

Each entry takes two bytes. At byte offset 1,234 in this build, the cartridge contains `B7 2E`. The low byte comes first, so the script begins at `$2EB7`. That is where the inventory test in the fishing example begins.

The variable `scriptPC` keeps the position of the next story instruction. When `resume()` reaches a spoken line, it reads the text, sets the mode to `SPEECH` and leaves `scriptPC` pointing just past that instruction. Fennimore can finish moving his mouth while the words remain on screen. The next press continues the script from that saved position.

This is why changing a line of dialogue and changing the speed of the float are separate edits. The words belong to the script in `content/scripts.json`. The motion belongs to the table in `engine/fishing.inc.c`.
