## Four colors at a time

Between the sky, the palm leaves and the sand, the beach already uses more than four colors. So where does the four-color limit apply?

![Sunset, reflected light and the palm canopy in both versions](images/beach.png)

The VIC-II divides the picture on the right into a grid of 40 columns and 15 rows. Each square covers eight screen dots across and eight down. In multicolor mode that’s four wide pixels across and eight down. Each of these squares, called a **cell**, has its own set of colors.

In Barnacle Bay, black is the one color shared by every cell in the bitmap. Each cell can have three more colors from the C64’s palette of sixteen. A cell in the sky can spend them on a blue gradient. A cell just below it can use the same three slots for the sun and its reflection.

### Reading one byte of the crab

![The beach crab opening and closing its claws beside the bottle](images/crab.gif)

A byte consists of eight bits. Each bit can be zero or one, so two bits together give four possible combinations. That’s where the limit of four colors comes from. A single hexadecimal digit represents four bits, which gives us a convenient way to write a whole byte in two digits.

A row of four pixels in the claw on the left is stored as the number `$35`, or `00 11 01 01` in binary. Each pair of bits selects one color. To find out which colors, the chip needs two more pieces of information about the cell.

| Bits | Where the chip looks | Color in this cell |
| --- | --- | --- |
| `00` | Shared background register | Black |
| `01` | First half of the screen byte `$81` | Orange (8) |
| `10` | Second half of the same byte | White (1) |
| `11` | Color RAM | Red (2) |

From left to right, the pairs give us **black, red, orange, orange**. If we change the first pair to `11`, the red part of the claw grows by one wide pixel. The same change in a cell near the moon could produce a completely different color.

The chip reads this byte from the working copy of the beach in RAM. The original picture stays on the cartridge.

<!-- claw-demo -->

### How much space does a room take?

One byte describes a row of four pixels. Eight rows make a cell. All eight rows share the same two bytes of color information, so a cell takes ten bytes. There are 40 × 15 = 600 cells.

| Part of the picture | Calculation | Bytes |
| --- | --- | ---: |
| Bitmap | 600 cells × 8 rows | 4,800 |
| Screen RAM | 600 pairs of color numbers packed into bytes | 600 |
| Color RAM | 600 four-bit numbers stored one per byte | 600 |
| **Total** | **600 × 10** | **6,000** |

### Barnaby’s hairline

![Barnaby and his hut framed by trees and vines](images/jungle.png)

The original web game draws a 320 × 150 scene. When we reduce it to 160 × 120, we also have to decide which colors to keep in each cell. Around Barnaby’s head, his skin, his white hair and the blue sky can take up all three available colors besides black.

We redrew the jungle on the smaller grid in `jungle.py`. The strip of sky between the trees gives the white hair a clear edge. The converter reserves the colors used in each face before it fits the surrounding scenery. The next chapter shows how the eyes get finer detail than the grid allows.

### Doors at the docks

![The tavern, shop and dockmaster under the crescent moon](images/dock.png)

In each comparison the web artwork is on the left. The picture on the right comes from the cartridge, including the extra detail drawn over the faces.

At the docks, a door frame could shrink to the same color as the wall. That matters when clicking the door is the only way into a building. The converter draws the entrances again at their final size. The yellow windows and signs help locate them from across the room.

### Behind the bar

![Hardtack, Polly and Molly in the tavern](images/tavern.png)

Molly’s picture ends exactly where the counter begins. She never walks away from the bar, so the cartridge has no need to store the part of her costume hidden by the wood. Fennimore can walk in front of the same counter, which rules out that shortcut for him.

### Quibble’s shelves

![The web shop and the hand-drawn C64 shop](images/shop.png)

In the shop, we grouped the merchandise on the shelves and left the area behind Quibble dark. Against that background, his white hair and the rim of the glass case stand out.

### A picture Fennimore can follow

![The island and its three routes in the web game and the cartridge](images/island.png)

On the island, we kept the green highlights in the forest muted so the yellow trail stands out. The fork in the trail is also the starting point for all three paths in `paths.json`.

A click in the trees sends Fennimore to the nearest point on the trail. The same coordinates that draw the trail give us his possible stopping points. We measure the distance to each one using two small tables of squared distances, one for each axis. A horizontal step covers two screen dots, so we account for that and the change in picture height when we build the tables.

Each point has a branch and a step number, counted from the fork. If Fennimore and his destination are on the same branch, he counts up or down until he reaches that step. To change branches he first walks back to zero. A second click replaces the destination, even halfway through a walk.

What happens if we select the jungle when Fennimore is halfway to the docks? The game knows which path he’s on and how many steps he’s taken from the fork. It counts down to zero, changes paths and counts up again. The converter draws the trail from those very same points, so the little figure follows every bend.
