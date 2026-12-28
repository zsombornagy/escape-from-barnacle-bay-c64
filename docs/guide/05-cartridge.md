## Where the word “seaweed” lives

On the first cast, Fennimore says “Seaweed. The harbour’s idea of a salad.” The script gives us the address `$2C9F` for that line. If you open a C64 memory monitor and look at `$2C9F`, you won’t find the word there. That number counts from the beginning of the story data on the cartridge.

Why keep two ways of numbering the bytes? The C64’s processor can address 65,536 different locations. The cartridge alone holds 131,072 bytes. And we still need room for the game’s working memory and all those registers that control the picture and sound.

### One window into sixteen banks

The Ocean cartridge format takes its name from the game publisher. This game uses sixteen equal sections called **banks**. Each bank holds 8,192 bytes, or 8 KiB. Only one bank at a time appears in the window from `$8000` to `$9FFF`. Writing a bank number to `$DE00` changes which bytes appear there.

The story starts in bank 10. Here’s the calculation the routine `_storyByte` in `hardware.s` makes to find our first letter.

| Step | Result |
| --- | --- |
| Start at story offset `$2C9F` | One whole bank (`$2000` bytes) and `$0C9F` bytes left over |
| Skip one bank from bank 10 | Select bank 11 |
| Count `$0C9F` bytes from the start of the window | `$8000 + $0C9F = $8C9F` |

A read from `$8C9F` returns `$B3`. Where is the S? The story compiler counts pairs of characters in the text. It gives the 128 most frequent pairs a byte each, starting at `$80`. In this cartridge `$B3` means **SE**.

The first five bytes are `B3 41 57 C0 D7`. The middle two are ordinary ASCII, A and W. The last two pairs are **EE** and **D.** Together they spell **SEAWEED.** The decoder expands the pairs into a line of text in RAM before measuring the words for the screen.

The table takes 256 bytes. Including the table and the instructions, this version of the adventure occupies 29,999 of the 32,768 bytes reserved for the story. The bank calculation runs on each byte, so a sentence can cross a bank boundary without any special instructions in the script.

### Where everything else goes

| Banks | Contents | When the game reads them |
| --- | --- | --- |
| 0 | Startup code, foreground masks and reversible scenery changes | Power on |
| 1–3 | Game engine, music and graphics patches | Copied into RAM on startup |
| 4–8 | Five room pictures, facial detail sprites and parts of the two sea pictures | On entry to a room and during the ending |
| 9 | Walk cycle, gestures and props | Walk poses go into sprite memory at startup. Gestures and props wait in RAM at `$AE00` |
| 10–13 | Story instructions, menus and text | As each script executes |
| 14 | Supper on the beach | During the ending |
| 15 | Island map and the last part of the ship picture | On the map and during the ending |

### How two more pictures fit

A room takes 6,000 bytes for the bitmap and its colors. Two sprites add 128 bytes. If we start at byte 6,144, there are exactly 2,048 bytes left in the bank. The five rooms and the map give us six such spaces.

Each picture at sea takes three of those spaces. The first two hold 4,096 bytes of bitmap. The third holds the last 704 bytes of bitmap and the two 600-byte color tables. By the time the screen lights up, the VIC-II sees the same layout in RAM as it does for the beach.

### Starting the cartridge

There’s a problem with the very first bank switch. The C64 starts by running code in bank 0. If that code selects bank 1, where will the processor find its next instruction?

Before changing banks, the startup routine copies a small loop into RAM at `$033C`. That space normally buffers data from a cassette drive. A cartridge game can borrow it. The processor jumps there and can now change banks as often as it likes without losing the loop. It copies banks 1–3 into RAM starting at `$0801` and jumps to the game at `$080D`.

### Why the beach stays visible while you read

The beach has its own bank, yet it stays on screen when the game selects a bank full of dialogue. By then the video chip has its own copy of the picture in RAM. The processor can read another part of the cartridge while the VIC-II continues drawing the beach.

The VIC-II sees a 16 KiB region at the top of RAM. Screen data begins at `$C000`, the copied font at `$C800` and the bitmap at `$E000`. The beach uses only 4,800 bitmap bytes. Twelve poses fit above it at `$F300–$FEFF`. The other two fit at `$C400–$C5FF`, leaving the interrupt vectors at the very top of memory untouched.

Each room bank also holds two 64-byte facial detail patterns just after the picture. The loader puts them at `$C780` and `$C7C0`. On the island, Fennimore uses both locations. One sprite draws his white hat and apron over a multicolor sprite carrying his face, blue shirt and shoes. The game replaces both patterns when he turns or changes stride. His feet alternate every four movement updates.

### Keeping the music in time

If we wait for Fennimore to finish speaking, his mouth comes to rest. The words stay on screen and the music carries on. While the game waits for the next button press, the story interpreter pauses.

At raster line 252, the same interrupt routine that handles the screen split prepares the display for the next frame and gives the music player a turn. A tune in `music.json` has a time per step. For example, the title tune uses 0.3 seconds. At 50 updates per second that gives the player 15 ticks before it advances to the next step.

An NTSC machine draws about 60 frames per second. Advancing on every frame would shorten those 15 ticks to about a quarter of a second. Skipping one update in six brings the tempo back to about 50 ticks per second. The pitch table is still tuned for PAL.

The SID sound chip has three voices. Two play triangle waves and the third plays a pulse wave. All three play music throughout the dialogue. The mouth animation uses the same clock as the music player.
