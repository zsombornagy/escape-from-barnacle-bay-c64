## Room artwork and the four-color limit

The sky, palm leaves and sand each have a different palette. The four-color limit applies to a small square of the picture at a time.

![Sunset, reflected light and the palm canopy in both versions](images/beach.png)

The VIC-II divides the picture on the right into a grid of 40 columns and 15 rows. Each square covers eight screen dots across and eight down. In multicolor mode that’s four wide pixels across and eight down. Each of these squares, called a **cell**, has its own set of colors.

In Barnacle Bay, black is the one color shared by every cell in the bitmap. Each cell can have three more colors from the C64’s palette of sixteen. A cell in the sky can spend them on a blue gradient. A cell just below it can use the same three slots for the sun and its reflection.

### Four pixels in the crab’s claw

When the crab closes its claw, a small black gap fills with red. The pictures below show two frames of that movement. Both come from the beach bitmap and the same drawing instructions the cartridge uses.

<!-- claw-demo -->

The first strip reads **black, red, orange, orange**. In the second strip the first pixel has turned red. The other three stay exactly as they were.

The C64 stores this strip in one **byte**, a row of eight bits. Each bit can be either zero or one. The video chip reads them in pairs, from left to right, so the eight bits describe four wide pixels. The first pair controls the leftmost pixel, the second pair controls its neighbor, and so on.

### The four colors available in this cell

A pair of bits can have four different values. Each one selects a slot in the cell’s palette. Here the four slots contain black, orange, white and red. White is available even though this particular row never uses it.

| Bit pair | Color in the claw | Where the chip gets the color |
| --- | --- | --- |
| `00` | Black | Background shared by the whole beach |
| `01` | Orange | First half of the cell’s screen byte |
| `10` | White | Second half of the cell’s screen byte |
| `11` | Red | The cell’s entry in color RAM |

That explains why the last two pairs are both `01`. They draw two orange pixels side by side. In another cell, the same pair might draw blue sky.

### Changing one pixel in memory

The four pairs in the first strip are `00 11 01 01`. Programmers often write those eight bits as two hexadecimal digits. The first four bits, `0011`, give **3**. The last four, `0101`, give **5**. Together they make `$35`.

To fill the gap, the game changes the first pair from `00` to `11`. The first four bits are now `1111`, written **F** in hexadecimal. The last four still give **5**. The new byte is `$F5`.

Both values belong to the same address, `$ED0D`, in the working copy of the beach in RAM. The address tells the processor **where to write**. The value tells the video chip **what to draw**. The complete claw movement changes four bytes in all. This strip accounts for one of them.

### 6,000 bytes per room

One byte describes a row of four pixels. Eight rows make a cell. All eight rows share the same two bytes of color information, so a cell takes ten bytes. There are 40 × 15 = 600 cells.

| Part of the picture | Calculation | Bytes |
| --- | --- | ---: |
| Bitmap | 600 cells × 8 rows | 4,800 |
| Screen RAM | 600 pairs of color numbers packed into bytes | 600 |
| Color RAM | 600 four-bit numbers stored one per byte | 600 |
| **Total** | **600 × 10** | **6,000** |

### Preserving the outline of Barnaby’s hair

![Barnaby and his hut framed by trees and vines](images/jungle.png)

The original web game draws a 320 × 150 scene. When we reduce it to 160 × 120, we also have to decide which colors to keep in each cell. Around Barnaby’s head, his skin, his white hair and the blue sky can take up all three available colors besides black.

We redrew the jungle on the smaller grid in `pipeline/jungle.py`. The strip of sky between the trees gives the white hair a clear edge. The converter reserves the colors used in each face before it fits the surrounding scenery. The next chapter shows how the eyes get finer detail than the grid allows.

### Redrawing the dock entrances

![The tavern, shop and dockmaster under the crescent moon](images/dock.png)

In each comparison the web artwork is on the left. The picture on the right comes from the cartridge, including the extra detail drawn over the faces.

At the docks, a door frame could shrink to the same color as the wall. That matters when clicking the door is the only way into a building. The converter draws the entrances again at their final size. The yellow windows and signs help locate them from across the room.

### Molly and the bar counter

![Hardtack, Polly and Molly in the tavern](images/tavern.png)

Molly’s picture ends exactly where the counter begins. She never walks away from the bar, so the cartridge has no need to store the part of her costume hidden by the wood. Fennimore can walk in front of the same counter, which rules out that shortcut for him.

### Contrast behind Quibble’s shelves

![The web shop and the hand-drawn C64 shop](images/shop.png)

In the shop, we grouped the merchandise on the shelves and left the area behind Quibble dark. Against that background, his white hair and the rim of the glass case stand out.

### Walking the island’s three paths

![The island and its three routes in the web game and the cartridge](images/island.png)

On the island, we kept the green highlights in the forest muted so the yellow trail stands out. The fork in the trail is also the starting point for all three paths in `paths.json`.

A click in the trees sends Fennimore to the nearest point on the trail. The same coordinates that draw the trail give us his possible stopping points. We measure the distance to each one using two small tables of squared distances, one for each axis. A horizontal step covers two screen dots, so we account for that and the change in picture height when we build the tables.

Each point has a branch and a step number, counted from the fork. If Fennimore and his destination are on the same branch, he counts up or down until he reaches that step. To change branches he first walks back to zero. A second click replaces the destination, even halfway through a walk.

The verb panel and pockets disappear on the map. Only the name of the destination under the crosshair appears below the picture.
