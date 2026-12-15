## Five rooms, five color problems

The left side of each comparison shows the web artwork. The right side decodes the corresponding room directly from the cartridge, before adding the player and cursor. The black space above and below the shorter C64 picture keeps the two views at the same width.

### Beach · bank 4

![Sunset, reflected light and the palm canopy in both versions](images/beach.png)

The web scene has 320 × 150 pixels. The C64 scene has 160 × 120 pixels, each twice as wide as it is tall. An automatic reduction turned the canopy gray and scattered bright dots across the water. For Twilight, the converter draws the sky in bands, places the stars individually and builds the reflection from short horizontal strokes. The original shoreline still determines where the sand meets the water.

### Docks · bank 5

![The tavern, shop and dockmaster under the crescent moon](images/dock.png)

Yellow windows lead the eye to the entrances. The doors are redrawn at their final size so their outlines survive the reduction. Pruitt and the gull share the background. Taking the fishing rod replaces only the cells around the rod.

### Rusty Anchor · bank 6

![Hardtack, Polly and Molly in the tavern](images/tavern.png)

The tavern has three animated residents. Their hats, faces and clothing get first choice of the local colors. Gray plaster behind Hardtack helps separate his black hat from the wooden beams. The bar is drawn in front of Molly's lower body by cropping her artwork at the countertop.

### Quibble's Curios · bank 7

![The web shop and the hand-drawn C64 shop](images/shop.png)

Closely spaced bottles and reflections merged into bright stripes in the first conversion. The final shop is drawn directly in C64 colors. Empty wall space frames Quibble. The mounted swordfish, shrunken head, biscuit jar and glass case still sit inside their original interaction areas.

### Jungle · bank 8

![Barnaby and his hut framed by trees and vines](images/jungle.png)

A few green clusters describe the canopy. Darkness does most of the work between the leaves. Barnaby's white beard and the hut window stand out against it. A second version of Barnaby's feet can replace the first without reloading the room.

### How 6,000 bytes hold a room

A single 8 × 8 display cell contains four wide pixels across and eight rows down. Two bits select one of four colors. Black is shared throughout the scene. The other three colors can change from cell to cell.

| What the chip reads | Calculation | Bytes |
| --- | --- | ---: |
| Bitmap patterns | 40 columns × 15 rows × 8 bytes | 4,800 |
| Two colors packed into each screen byte | 40 × 15 | 600 |
| One local color per cell in color RAM | 40 × 15 | 600 |
| **Total** | **600 cells** | **6,000** |

For example, the byte `00011011` splits into `00 01 10 11`. It draws black, the high and low screen-byte colors, then the color RAM ink. The same byte can draw a green leaf in one cell and a brown plank in the next.
