## Room graphics and color conversion

The web game renders each room at 320 × 150. The C64 version uses 160 × 120 double-width pixels. The more restrictive limit was color. Each 4 × 8 block of multicolor pixels shares one global background color and three local colors. This game uses black as the background throughout.

The comparisons pair the original web artwork on the left with the room decoded from the cartridge on the right. Both use the same display width. The C64 pictures combine the room bitmap with the facial details drawn by hardware sprites.

### Beach · bank 4

![Sunset, reflected light and the palm canopy in both versions](images/beach.png)

The first palette conversion turned much of the canopy gray and scattered bright pixels across the water. In the Twilight version, `beach.py` draws the sky in horizontal bands and places the stars at fixed coordinates. Short strokes of decreasing width form the reflection below the sun. The shoreline follows the original artwork.

### Docks · bank 5

![The tavern, shop and dockmaster under the crescent moon](images/dock.png)

At half the horizontal resolution, the door frames merged with the walls. The converter redraws both entrances at their final size and reserves yellow for the lit windows and signs. The fishing rod occupies a small group of cells that the game replaces when the player takes it.

### Rusty Anchor · bank 6

![Hardtack, Polly and Molly in the tavern](images/tavern.png)

Hardtack's face and the wall behind him compete for the same three local colors. The converter multiplies the color error for character pixels by 64 when it selects the palette for each cell. It also clips Molly's artwork at the counter so the bar covers the lower half of her body.

### Quibble's Curios · bank 7

![The web shop and the hand-drawn C64 shop](images/shop.png)

In the first conversion, the bottles, wall boards and reflections produced bright vertical stripes. The final shop uses a separate drawing routine with C64 palette indices. It groups the bottles on darker shelves and leaves the wall behind Quibble mostly black. The swordfish, shrunken head, biscuit jar and glass case retain their original interaction areas.

### Jungle · bank 8

![Barnaby and his hut framed by trees and vines](images/jungle.png)

`jungle.py` draws the room directly on a 160 × 120 grid. The gap between the trunks leaves a strip of blue sky behind Barnaby’s white hair. In an earlier conversion, the sky just above his head turned pink. His face and the sky shared a cell, and the converter had used the last available color for skin. The new drawing places the hairline and the sky boundary with those cell limits in mind.

The build compares two versions of Barnaby cell by cell to isolate the changes needed when he gets his boot back.

### Island map · bank 15

![The island and its three routes in the web game and the cartridge](images/island.png)

The first conversion lost much of the trail in the forest texture. The final image uses fewer green highlights and a yellow line through the trees. The converter draws that line from the coordinates in `paths.json`. The engine moves a single small sprite along the same points. If you change destinations halfway to the docks, Fennimore can turn back at his current position and take the other path at the fork.

### Bitmap storage

The 40 × 15 grid contains 600 cells. Each cell needs eight bytes of pixel data and two bytes of color information.

| Data | Encoding | Bytes per room |
| --- | --- | ---: |
| Bitmap | Four two-bit pixels per byte, eight rows per cell | 4,800 |
| Screen RAM | Two four-bit color indices per cell | 600 |
| Color RAM | One four-bit index stored in a byte per cell | 600 |
| **Total** | | **6,000** |

For example, the bitmap byte `00011011` encodes four adjacent pixels. Reading from left to right, the VIC-II selects the background color, the upper and lower halves of the screen byte, then the color RAM entry.
