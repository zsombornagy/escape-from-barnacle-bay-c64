## How many sprites does it take to draw a cook?

Watch Fennimore walk away from the water. As he moves, the sea and sand reappear behind him. The program never has to put those parts of the beach back. They were there all along.

A **sprite** is a small picture the VIC-II can place over the background at a position of your choosing. Leave a pixel transparent and the beach shows through. Move the sprite and the chip combines it with a different part of the beach on the next pass.

The catch is the size. One sprite covers 24 × 21 screen dots. Fennimore is 42 dots tall. Two sprites stacked vertically would be exactly the right height. So why does he need four?

![Fennimore's multicolor body, high-resolution white mask and combined pose](images/sprite.png)

### The price of a white apron

The figure on the left uses two multicolor sprites. Just as in the beach bitmap, each pair of bits describes a wide pixel. This time one of the four choices means transparent. Two more are colors shared by the multicolor sprites, black and pink. That leaves one color to choose independently for each half of the cook. The shirt gets blue and the trousers get brown.

We’ve used every choice and he still needs a white hat and apron. The middle picture shows the other two sprites. Each pixel only needs one bit, clear or white, so the white layer can draw details one dot wide. Lay it over the first pair and you get the figure on the right. You can separate the two pairs in the beach viewer above.

### What changes when he takes a step?

![The six walking frames in right-facing order](images/stride.png)

A sprite row is 24 bits wide, which takes three bytes. Multiply by 21 rows and you get 63 bytes. The chip expects each pattern to begin on a 64-byte boundary, so one byte goes unused. A complete pose takes 4 × 64 = 256 bytes.

There are six walking poses and one standing pose. The build tool `sprites.py` makes a second set facing the other way. That costs 14 × 256 = 3,584 bytes, but the C64 never has to reverse a picture while Fennimore walks.

Every four movement updates the game changes four numbers starting at `$C3FA`. These are **sprite pointers**. Each tells the chip which 64-byte pattern to read. Four one-byte writes change the whole pose.

### Counting to eight in the tavern

![Fennimore walks across the beach and Hardtack greets him in the tavern](../walk.gif)

Watch the moment when Hardtack speaks. His mouth moves, Molly blinks and Polly flaps a wing. How many sprites are left for the three of them?

The VIC-II has eight slots. Fennimore takes four. The crosshair and its shadow take two more whenever the player can point at something. That leaves two slots. Look closely at where they went.

![The five character portraits with the detail sprites in place](images/faces.png)

The color in each face belongs to the room bitmap. The pupils, lips and rims of Quibble’s glasses sit on a separate single-color sprite. The difference between a one-dot line and a two-dot line is enough to keep an eyebrow from joining an eye. Hardtack and Molly each use one of the last two slots. Fennimore has higher priority, so he covers those details when he walks past.

The [face test page](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/faces.html) lets you freeze a blink or watch the lips move. Each speaking pose lasts six ticks, about 120 milliseconds. The game estimates one opening and closing of the mouth for every four letters and adds pauses at punctuation.

That leaves Polly with no sprite at all.

### Moving a wing with a few changed bits

Polly’s wing is part of the bitmap. To move it, the processor edits a handful of bytes in the picture itself. We can see exactly what that means by going back to the crab.

![The crab snaps its claws in turn and blinks beside the bottle](images/crab.gif)

Remember the row of four pixels that started with `00 11 01 01`? Here is what the processor does to that row.

| Operation | Bits | Byte |
| --- | --- | --- |
| Read the resting claw | `00 11 01 01` | `$35` |
| Flip the two bits marked with ones | `11 00 00 00` | `$C0` |
| Write the result | `11 11 01 01` | `$F5` |

The instruction is called exclusive OR, usually written **XOR**. A one in the mask flips the corresponding bit. A zero leaves it alone. Flip the same bits a second time and you get the original picture back. The C64 instruction is called `EOR`.

That’s why the same instruction can open the claw and close it again. The whole movement changes four bytes, including the one shown here. The other claw and the eyes have their own masks. A counter advances once per frame and wraps around after 256 frames, so on a PAL machine the sequence repeats about every five seconds. Before removing the crab, the engine undoes any active gesture. Otherwise a final blink could put two eyes back on the empty beach.

### What if the change has to last?

![The few cells replaced to move the coconut from the palm to the ground](images/patch.png)

The pink boxes mark the parts of the picture that change when the coconut falls. The game has to remember where the coconut is even if you leave the beach and come back.

It saves that fact in a flag, a value that can be true or false. When you return, the engine loads the original beach and uses the flags to decide which patches to apply. Each patch entry gives the cell number in two bytes, followed by the ten bytes needed to draw that cell. A change to one cell costs twelve bytes. A second copy of the beach would cost 6,000.

### Walking behind the palm

![Fennimore passing behind the palm trunk and the sign on his way to the docks](images/crossing.gif)

Now watch the white apron where it meets the trunk. The palm is painted into the same flat picture as the sea. How can one part of that picture cover Fennimore while the rest stays behind him?

The game looks at his feet to decide which side of the tree he’s on. When he’s behind it, the engine makes a temporary copy of his pose with a trunk-shaped gap. The real tree shows through the gap.

At build time `depth.py` works out which dots to keep in each 24-dot row. A zero in this mask clears a bit of the sprite. A one keeps it. Clearing two adjacent bits makes one wide pixel transparent in the color layer and removes two fine dots from the white layer. The same mask works for both.

The processor puts the clipped pose in four spare pattern locations at `$C680–$C77F`. Those are extra pictures in RAM. The VIC-II still displays them through the same four sprite slots. As soon as Fennimore clears the trunk, the pointers go back to the ordinary walk cycle.
