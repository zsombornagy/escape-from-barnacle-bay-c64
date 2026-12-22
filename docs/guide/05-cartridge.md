## Cartridge banking and memory layout

The 128 KiB cartridge uses the Ocean format, named after the publisher. It divides the ROM into sixteen 8 KiB banks. Writing a bank number to `$DE00` maps that bank into the processor’s address space at `$8000–$9FFF`.

| Banks | Contents | When the game reads them |
| --- | --- | --- |
| 0 | CBM80 startup code | Power on |
| 1–3 | Game engine, music and graphics patches | Copied into RAM on startup |
| 4–8 | Five room pictures and facial detail sprites | On entry to a room |
| 9 | Both directions of the walk cycle | Copied into sprite memory once |
| 10–14 | Story instructions, menus and text | As each script executes |
| 15 | Island map | When leaving the beach, docks or jungle |

### Startup and video memory

The startup code runs from bank 0. Switching banks would replace the code currently executing, so the loader first copies its loop to the cassette buffer in RAM at `$033C`. From there it copies banks 1–3 to `$0801` and jumps to the engine entry point at `$080D`.

The VIC-II reads its picture from the upper 16 KiB of RAM. Screen data begins at `$C000`, the copied font at `$C800` and the bitmap at `$E000`. The bitmap uses only 4,800 bytes, leaving space for sprite data above it. Twelve poses fit at `$F300–$FEFF`. The last two fit at `$C400–$C5FF`, keeping the interrupt vectors intact.

Each room bank reserves 128 bytes after the 6,000-byte picture for two sprite patterns. The loader copies them to `$C780` and `$C7C0`. The island map reuses the second slot for the small figure on the trail.

### Script addressing

A script address counts bytes from the start of bank 10. For address `$2012`, the routine selects bank 11 and reads `$8012`. The interpreter can read a string one byte at a time across banks without loading the complete script into RAM.

### SID playback

The converter reads the tracks in `music.json` and writes note numbers, a beat count and a tempo for each tune. The interrupt advances the arrangement at 50 ticks per second. On NTSC it skips one music tick in six. The frequency table is tuned for PAL.

Two SID voices use triangle waves and the third uses a pulse wave. An earlier build reassigned a voice to synthetic speech during dialogue. The current version keeps the melody playing and uses the same 50 Hz clock for silent mouth animation.
