## How the cartridge fits in memory

The C64 has 64 KiB of RAM. This game ships on a 128 KiB **Ocean cartridge**, a format named after the publisher. A write to `$DE00` selects which 8 KiB bank the processor sees at `$8000–$9FFF`. The sixteen banks share that same address range.

| Banks | Contents | When the game reads them |
| --- | --- | --- |
| 0 | CBM80 startup code | Power on |
| 1–3 | Game engine, music and graphics patches | Copied into RAM on startup |
| 4–8 | Five room pictures | On entry to a room |
| 9 | Both directions of the walk cycle | Copied into sprite memory once |
| 10–13 | Story instructions, menus and text | As each script executes |
| 14–15 | Spare space | Unused in this build |

### How the loader avoids disappearing

If the processor switched out the cartridge bank containing the very next instruction, it would start executing whatever occupied that address in the new bank. The boot code first moves a tiny copy loop into the cassette buffer at `$033C`. Running from there, it copies banks 1–3 to RAM starting at `$0801`, then jumps to `$080D`.

The VIC-II reads its picture from the upper 16 KiB of RAM. Screen data begins at `$C000`, the copied font at `$C800` and the bitmap at `$E000`. The bitmap uses only 4,800 bytes, leaving space for sprite data above it. Twelve poses fit at `$F300–$FEFF`. The last two fit at `$C400–$C5FF`, keeping the interrupt vectors intact.

### One line of dialogue across a bank boundary

A script address counts bytes from the start of bank 10. For address `$2012`, the routine selects bank 11 and reads `$8012`. The interpreter can read a string one byte at a time across banks without loading the complete script into RAM.

### Three voices for music

The converter reads the web game's score and writes note numbers, a beat count and a tempo for each tune. The interrupt advances the arrangement at 50 ticks per second. On NTSC it skips one music tick in six. The frequency table is tuned for PAL.

The SID plays two triangle waves and a pulse wave. All three voices remain available during dialogue. The mouth animation runs on the same clock, independently of the audio registers.
