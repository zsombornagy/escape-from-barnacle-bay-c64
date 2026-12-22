## Why the picture changes halfway down

I built the [original web game](https://zsombornagy.github.io/escape-from-barnacle-bay/) with Claude Code, mainly using Anthropic’s Claude Opus 5.5 and 5.6. For the Commodore 64 port, I used OpenAI’s GPT-6.3 Astra in Codex to write the C and 6502 assembly code.

Look at the steps along the edge of the palm leaves. Now look at the diagonal strokes in the letter W in **Walk to**. The steps in the leaves are twice as wide. Both parts of the picture come from the same video chip, and the chip changes how it reads memory while it’s drawing the screen.

![The beach, Fennimore, the crosshair and the controls in a single frame](images/screen.png)

In the [online layer viewer](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/#guide-01-screen), try switching off **Scenery**. Fennimore and the cursor stay where they are. Switch off **White detail** and watch what happens to his hat. We’ll come back to those layers when we count how many moving objects the chip can draw.

### Why use two modes?

The C64’s video chip, the VIC-II, draws 320 × 200 dots inside the border. In multicolor bitmap mode it takes the dots in horizontal pairs. That gives the artist 160 wide pixels per line and a choice of four colors in each small block. It works well for a sunset. It’s a tight fit for lettering. Divide 160 by 40 columns and you get just four pixels across for each letter, including the space before the next one.

The verb panel uses character mode. Each position holds one byte, a number from 0 to 255. That number selects a shape from a font. Each shape is eight dots wide, so the W can have two distinct valleys. To write a second W the game only has to put the same number in another position on the screen.

The beach gets the first 120 lines. The panel gets the remaining 80, enough for ten rows of eight-dot letters. That leaves a timing problem. When exactly should the chip change modes?

### The flicker at the end of the beach

A television picture is drawn from left to right, one horizontal line at a time. Each pass is called a raster line. The VIC-II counts the lines, including the border. In this game the first line of the picture is line 51, so the first line of text is 51 + 120 = 171.

In an early build, a thin strip at the bottom right of the beach flickered when I moved the cursor. The cursor has its own graphics, and the VIC-II needs time to fetch them. During some of those fetches the processor has to wait. That was enough to upset the timing of the changeover. Switch the memory address too early and the chip reads the last few bytes of the beach from the wrong place.

The fix in `hardware.s` starts three lines early. On line 167 the VIC-II interrupts the game, giving a short routine control of the processor. The routine prepares the settings, waits for line 170, then spends 46 processor cycles on 23 `NOP` instructions. Each one deliberately does nothing for two cycles. Meanwhile the video chip keeps drawing.

Three consecutive writes to the chip finish the job. Writing to `$D018` selects the font, `$D011` switches to character mode and `$D016` turns off multicolor. The dollar sign marks a hexadecimal number, written with the digits 0–9 and the letters A–F. These addresses are registers, memory locations wired to controls on the chip. By the time the chip needs the first row of letters, the settings are in place.

You can turn off **CRT scanlines** in the browser and the split still works. That switch only darkens every third row of the displayed image. The cartridge itself handles the timing.
