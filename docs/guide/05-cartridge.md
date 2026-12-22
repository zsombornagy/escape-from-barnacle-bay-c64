## Where the word “seaweed” lives

On the first cast, Fennimore says “Seaweed. The harbour’s idea of a salad.” The script gives us the address `$2D72` for that line. If you open a C64 memory monitor and look at `$2D72`, you won’t find the word there. That number counts from the beginning of the story data on the cartridge.

Why keep two ways of numbering the bytes? The C64’s processor can address 65,536 different locations. The cartridge alone holds 131,072 bytes. And we still need room for the game’s working memory and all those registers that control the picture and sound.

### One window into sixteen banks

The Ocean cartridge format takes its name from the game publisher. It divides the cartridge into sixteen equal sections called **banks**. Each bank holds 8,192 bytes, or 8 KiB. Only one bank at a time appears in the window from `$8000` to `$9FFF`. Writing a bank number to `$DE00` changes which bytes appear there.

The story starts in bank 10. Here’s the calculation the routine `_storyByte` in `hardware.s` makes to find our first letter.

| Step | Result |
| --- | --- |
| Start at story offset `$2D72` | One whole bank (`$2000` bytes) and `$0D72` bytes left over |
| Skip one bank from bank 10 | Select bank 11 |
| Count `$0D72` bytes from the start of the window | `$8000 + $0D72 = $8D72` |

Read `$8D72` now and you get `$53`, the character code for S. The next two bytes are `$45` and `$41`, E and A. The engine keeps reading until it encounters a zero, the end of the line.

What if a sentence runs off the end of the window? There’s an example on the beach. Fennimore says “Nobody’s ever run off with my food before.” The word **BEFORE** straddles a bank boundary. Bank 10 ends with BE. Bank 11 starts with FORE. Since the routine does the calculation for each byte, the text renderer never needs to know where the break fell.

### Where everything else goes

| Banks | Contents | When the game reads them |
| --- | --- | --- |
| 0 | Startup code | Power on |
| 1–3 | Game engine, music and graphics patches | Copied into RAM on startup |
| 4–8 | Five room pictures and facial detail sprites | On entry to a room |
| 9 | Both directions of the walk cycle | Copied into sprite memory once |
| 10–14 | Story instructions, menus and text | As each script executes |
| 15 | Island map | When entering the map |

There’s a problem with the very first bank switch. The C64 starts by running code in bank 0. If that code selects bank 1, where will the processor find its next instruction?

Before changing banks, the startup routine copies a small loop into RAM at `$033C`. That space normally buffers data from a cassette drive. A cartridge game can borrow it. The processor jumps there and can now change banks as often as it likes without losing the loop. It copies banks 1–3 into RAM starting at `$0801` and jumps to the game at `$080D`.

### Why the beach stays visible while you read

The beach has its own bank, yet it stays on screen when the game selects a bank full of dialogue. By then the video chip has its own copy of the picture in RAM. The processor can read another part of the cartridge while the VIC-II continues drawing the beach.

The VIC-II sees a 16 KiB region at the top of RAM. Screen data begins at `$C000`, the copied font at `$C800` and the bitmap at `$E000`. The beach uses only 4,800 bitmap bytes. Twelve poses fit above it at `$F300–$FEFF`. The other two fit at `$C400–$C5FF`, leaving the interrupt vectors at the very top of memory untouched.

Each room bank also holds two 64-byte facial detail patterns just after the picture. The loader puts them at `$C780` and `$C7C0`. On the island, Fennimore uses both locations. One sprite draws his white hat and apron over a multicolor sprite carrying his face, blue shirt and shoes. Each step replaces both patterns.

### Keeping the music in time

Try leaving Fennimore halfway through a sentence. His mouth comes to rest and the words stay on screen. The music carries on. Waiting for Fire only pauses the story interpreter.

At raster line 252, the same interrupt routine that handles the screen split prepares the display for the next frame and gives the music player a turn. A tune in `music.json` has a time per step. For example, the title tune uses 0.3 seconds. At 50 updates per second that gives the player 15 ticks before it advances to the next step.

An NTSC machine draws about 60 frames per second. Advancing on every frame would shorten those 15 ticks to about a quarter of a second. Skipping one update in six brings the tempo back to about 50 ticks per second. The pitch table is still tuned for PAL.

The SID sound chip has three voices. Two play triangle waves and the third plays a pulse wave. An early version borrowed a voice to make speech sounds. Now all three stay with the music, and the mouth animation shares the player’s clock.
