# Hardware limits and memory budget

The game targets a 128 KiB Ocean cartridge. The 6510 sees an 8 KiB window at `$8000–$9FFF`. Writing a bank number to `$DE00` replaces everything in that window. The [bootstrap](../engine/boot.s) runs its copying loop from the cassette buffer at `$033C` so it can keep executing while it switches banks.

## Cartridge space

All sixteen banks have assignments. The remaining bytes below belong to specific regions. For example, another walking pose can use space in bank 9, but a larger interpreter must fit in banks 1–3. The [packer](../pipeline/pack.py) prints current figures during `make -B`.

| Region | Banks | Used bytes | Limit | Free |
| --- | --- | ---: | ---: | ---: |
| Bootstrap | 0 | 94 | 256 | 162 |
| Foreground masks | 0 | 3,580 | 3,584 | 4 |
| Reversible scenery changes | 0 | 1,596 | 4,096 | 2,500 |
| Resident program | 1–3 | 23,891 | 24,576 | 685 |
| Walking and action poses | 9 | 7,104 | 8,192 | 1,088 |
| Compressed story | 10–13 | 29,999 | 32,768 | 2,769 |

The program size excludes the two-byte PRG load address. Banks 4–8 hold the five rooms and bank 15 holds the map. A room uses 6,000 bytes for the bitmap and color tables, then 128 bytes for two face patterns. The final 2,048 bytes of each of these six banks hold pieces of the two pictures at sea. Bank 14 holds the 6,000-byte supper picture. The [illustrated memory layout](guide/05-cartridge.md) follows a line of dialogue from ROM to the screen.

## RAM ownership

The linker map places the last byte of uninitialized static storage (BSS) at `$6888`. That leaves **1,399 bytes** before the first fixed buffer. The packer rejects a BSS end at or above `$6E00`. Extra program code can move BSS upward too, so the two budgets overlap. This check covers static allocation only.

| Address | Purpose |
| --- | --- |
| `$0801` | Start of the resident program copied from banks 1–3 |
| `$6E00–$6E7F` | Backup of the two cursor patterns while props use their slots |
| `$7000`, `$7400` | Staging pages for panel characters and colors, indexed from cell 600 |
| `$9000–$9FFF` | Scenery changes in RAM beneath the cartridge window |
| `$A000–$ADFF` | Foreground masks for clipping Fennimore |
| `$AE00–$BFFF` | Interaction graphics |
| `$C000`, `$C800`, `$E000` | Screen matrix, font and bitmap used by the VIC-II |

## Limits that affect game design

- **40 room and map targets.** The first verb button uses hit ID 40. The [shared definitions](../pipeline/contracts.py) set this boundary. Moving it also requires checking the verb and pocket ranges for overlap.
- **18 inventory items.** The story compiler lays out a Give and a Use action for every item. The panel reserves nine rows of two slots, with the form occupying a whole row. Adding an item requires checking the maximum simultaneous inventory and the action table.
- **Eight hardware sprites.** In a room, Fennimore uses four, the crosshair uses two and facial details can use the remaining two. During an action the cursor can lend its patterns to a prop. The [animation chapter](guide/03-motion.md) shows the layers and their priorities.
- **Raster timing.** The last bitmap line is 170 and the first text line is 171. The split in [hardware.s](../engine/hardware.s) depends on instruction timing and VIC-II memory fetches. After changing it, run the [VICE tests](../README.md#play-through-in-vice) with `CHECK_SPLIT=1` on PAL and NTSC.

## Shared state in the C engine

The files included by `engine/game.c` form one cc65 translation unit. File-scope static variables live for the whole game. The sections below identify which code changes the values that other sections read.

| State | Where it changes |
| --- | --- |
| Frame, song and mouth timing | The raster interrupt advances the frame counter and speech timing. The main loop reads those volatile values. Room transitions and the interpreter request songs. |
| Room and position | `visit()` sets the room and arrival point. Movement updates the coordinates and island trail position. The finale can switch to a still picture. |
| Input and selection | The input code sets the cursor, selected verb, item and pending tap. Hit testing reads the inventory slots and reply rows built by the panel and dialogue code. |
| Puzzle state | The interpreter writes inventory and flag bytes in `storyState`. The panel, visibility checks and movement read them. Starting a new game clears the state. |
| Conversation | The interpreter advances `scriptPC`. The dialogue code builds the reply list. Input records the chosen label and resumes at its branch. Starting a new action clears the list of asked questions. |
| Screen and sprites | Panel drawing stages text and colour in RAM. The assembly routine copies them to the VIC-II display. Sprite rendering and interaction poses share scratch patterns, so a pose that overwrites the clipped walking sprite invalidates its cache. |
