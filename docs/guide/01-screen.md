## From browser game to C64 cartridge

I built the [original web game](https://zsombornagy.github.io/escape-from-barnacle-bay/) with Claude Code, mainly using Anthropic’s Claude Opus 5.5 and 5.6. For the Commodore 64 port, I used OpenAI’s GPT-6.3 Astra in Codex to write the C and 6502 assembly code.

The C64 project stores the dialogue and puzzle rules in JSON. A Python compiler turns them into instructions for the game engine. The C64 runs the compiled scripts from a 128 KiB cartridge. The player on this page runs the same cartridge in VICE.

### Display layout

The VIC-II video chip switches display modes partway down the screen. The upper 120 lines use a multicolor bitmap for the scenery. The lower 80 use character mode, which fits 40 columns of text across the screen. The game can update a verb, inventory slot or line of dialogue by writing character codes and colors.

![The beach, Fennimore, the crosshair and the controls in a single frame](images/screen.png)

The layer viewer reconstructs the first playable frame. The scenery comes from cartridge bank 4 and Fennimore's sprites from bank 9. The text panel comes from a VICE capture. The illustration tool checks the composite against all 320 × 200 pixels of that capture.

### Raster timing

An early build had a thin flicker at the lower right of the scene. The interrupt sometimes changed the video memory address while the VIC-II was still fetching the last row of the bitmap. Moving the cursor across the boundary changed the timing because the chip also needed memory cycles to fetch the cursor sprites.

The interrupt now starts on raster line 167 and loads the text settings into CPU registers in advance. On line 170, a timed delay lets the final bitmap fetch complete. Three consecutive writes select the font address in `$D018`, enable text mode in `$D011` and disable multicolor mode in `$D016`. The first text row begins on line 171.

The browser's **CRT scanlines** option darkens every third CSS pixel row. It has no effect on VIC-II timing.
