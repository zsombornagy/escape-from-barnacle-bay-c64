## Two display modes on one screen

The beach needs enough colors for a sunset. The verb panel needs enough space for forty legible letters on a line. The C64’s video chip, the VIC-II, draws the first 120 lines in **multicolor bitmap mode** and the remaining 80 in **character mode**. Both parts fill the same width of 320 dots.

![The beach, Fennimore, the crosshair and the controls in a single frame](images/screen.png)

### Four wide pixels or eight narrow ones

These two details from the opening scene each cover eight dots across and eight down. The grid marks the smallest areas the artist can color independently.

![Equal magnifications of a palm leaf with four wide pixels per row and the W in Walk to with eight square pixels per row](images/pixels.png)

In the palm leaf, each green rectangle spans two dots. The chip reads two bits together to select one of four colors. That gives the beach 160 pixels across. At forty letters per line, a bitmap letter would have just four pixels across, including the gap before the next letter.

In the W, the tip of the middle stroke is a single green square in the fourth row. Each bit in the font selects either the letter color or the background. The same eight bits now describe eight separate dots.

Each position in the panel holds a number from 0 to 255 that selects a shape from the font. A second W takes just one more byte in screen memory. Ten rows of these eight-dot letters fit beneath the beach.

### Fennimore’s two sprite layers

The beach bitmap includes the stretch of sand beneath Fennimore’s boots. The chip draws him over it using **sprites**, small pictures with their own screen coordinates. The purple in the two middle panels represents transparency.

![The empty beach, Fennimore’s colored body, his white hat and apron, and the same pieces combined](images/layers.png)

The body uses three colors and transparency, all four choices available in a multicolor sprite. A second layer supplies white for the hat and apron. It also gives the brim a finer edge because its dots are half as wide. Both layers move together, so the sand shows through again as soon as Fennimore takes a step. The crosshair and its shadow have their own sprites and can move independently of him.

### Switching modes between two lines

A television picture is drawn from left to right, one horizontal line at a time. Each pass is called a raster line. The VIC-II counts the lines, including the border. In this game the first line of the picture is line 51, so the first line of text is 51 + 120 = 171.

That gives us a narrow window for the switch. The VIC-II still needs the beach bitmap while it reads the last few pixels of line 170. By the time it starts reading the letters on line 171, it needs the font. The cursor matters here too. The VIC-II fetches its graphics from memory, and some of those reads make the processor wait.

On line 167 the VIC-II interrupts the game to run a short routine in `engine/hardware.s`. The routine prepares the settings, waits for line 170, then spends 46 processor cycles on 23 `NOP` instructions. Each one deliberately does nothing for two cycles. Meanwhile the video chip keeps drawing.

Three consecutive writes to the chip finish the job. Writing to `$D018` selects the font, `$D011` switches to character mode and `$D016` turns off multicolor. The dollar sign marks a hexadecimal number, written with the digits 0–9 and the letters A–F. These addresses are registers, memory locations wired to controls on the chip. By the time the chip needs the first row of letters, the settings are in place.

The browser’s **CRT scanlines** filter darkens every third row of the finished image and adjusts contrast and saturation. The mode switch happens inside the C64 on every frame, with or without the filter.
