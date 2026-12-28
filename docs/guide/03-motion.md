## How many sprites does it take to draw a cook?

As Fennimore walks away from the water, the sea and sand reappear behind him. The program can leave the entire beach untouched.

The VIC-II draws Fennimore with **sprites**, small pictures it places over the background. The beach shows through wherever a sprite is transparent. When the sprite moves, the chip combines it with a different part of the beach on the next pass.

The catch is the size. One sprite covers 24 × 21 screen dots. Fennimore is 42 dots tall. Two sprites stacked vertically would be exactly the right height. So why does he need four?

![Fennimore's multicolor body, high-resolution white mask and combined pose](images/sprite.png)

### The price of a white apron

The figure on the left uses two multicolor sprites. Just as in the beach bitmap, each pair of bits describes a wide pixel. This time one of the four choices means transparent. Two more are colors shared by the multicolor sprites, black and pink. That leaves one color to choose independently for each half of the cook. Both halves use blue so the sleeves can cross the seam at row 21. The trousers and shoes use black.

We’ve used every choice and he still needs a white hat and apron. The middle picture shows the other two sprites. Each pixel only needs one bit, clear or white, so the white layer can draw details one dot wide. The figure on the right shows how the two pairs fit together. These are the **Body** and **White detail** layers in the beach viewer.

### What changes when he takes a step?

![The six walking frames in right-facing order](images/stride.png)

A sprite row is 24 bits wide, which takes three bytes. At 21 rows per sprite, that comes to 63 bytes. The chip expects each pattern to begin on a 64-byte boundary, so one byte goes unused. A complete pose takes 4 × 64 = 256 bytes.

There are six walking poses and one standing pose. The build tool `sprites.py` makes a second set facing the other way. That costs 14 × 256 = 3,584 bytes, but the C64 never has to reverse a picture while Fennimore walks.

Every four movement updates the game changes four numbers starting at `$C3FA`. These are **sprite pointers**. Each tells the chip which 64-byte pattern to read. Four one-byte writes change the whole pose.

### Counting to eight in the tavern

![Fennimore walks across the beach and Hardtack greets him in the tavern](../walk.gif)

In the tavern, Hardtack’s lips move as he speaks, Molly blinks and Polly flaps a wing. How many sprites are left for the three of them?

The VIC-II has eight slots. Fennimore takes four. The crosshair and its shadow take two more whenever the player can point at something. That leaves two slots for three characters.

![The five character portraits with the detail sprites in place](images/faces.png)

The color in each face belongs to the room bitmap. The pupils, lips and rims of Quibble’s glasses sit on a separate single-color sprite. The difference between a one-dot line and a two-dot line is enough to keep an eyebrow from joining an eye. Hardtack and Molly each use one of the last two slots. Fennimore has higher priority, so he covers those details when he walks past.

That leaves Polly with no sprite at all.

Fennimore’s hat and face occupy the top 19 rows of his 42-row figure. When he bends down, the game moves those rows together. The sleeve begins just below his chin.

Fennimore’s mouth moves too. His face travels with him, so the game changes one wide pixel just below his lip in the upper body sprite. Changing its bit pair from `11` to `01` turns it from pink to black, with a row of pink left underneath for his chin. The game makes the same change in the left-facing and right-facing poses.

The [face test page](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/faces.html) lets you freeze a blink or watch the lips move. Each speaking pose lasts six ticks, about 120 milliseconds. The game estimates one opening and closing of the mouth for every four letters and adds pauses at punctuation.

### Moving a wing with a few changed bits

Polly’s wing is part of the bitmap. To move it, the processor edits a handful of bytes in the picture itself. We can see exactly what that means by going back to the crab.

![The crab snaps its claws in turn and blinks beside the bottle](images/crab.gif)

We can follow the change in the same four pixels of the claw we decoded earlier.

| Operation | Bits | Byte |
| --- | --- | --- |
| Read the resting claw | `00 11 01 01` | `$35` |
| Flip the two bits marked with ones | `11 00 00 00` | `$C0` |
| Write the result | `11 11 01 01` | `$F5` |

The instruction is called exclusive OR, usually written **XOR**. A one in the mask flips the corresponding bit. A zero leaves it alone. Flipping the same bits a second time restores the original picture. The C64 instruction is called `EOR`.

That’s why the same instruction can open the claw and close it again. The whole movement changes four bytes, including the one shown here. The other claw and the eyes have their own masks. A counter advances once per frame and wraps around after 256 frames, so on a PAL machine the sequence repeats about every five seconds. Before removing the crab, the engine undoes any active gesture. Otherwise a final blink could put two eyes back on the empty beach.

### How the crab leaves the picture

![The coconut bounces off Fennimore’s shoe. The crab lifts it over its head and runs past the palm.](images/coconut.gif)

The crab starts out as part of the beach. Moving it a few pixels to the right would mean redrawing the sand underneath it, the crab itself and eventually the edge of the bottle. There’s also a color problem. The cells along its route have inks for sand and shadows. Very few have the red we need for the claws.

While Fennimore is handing over the coconut, we can borrow the two slots used by the crosshair. The first draws a red crab over the one in the bitmap. Now we can paint the sand back in underneath it. The second carries the coconut. Its position follows the crab’s, six lines above the claws. Two alternating sets of legs give the crab its sideways scuttle.

Fennimore’s arms use a different trick. His reach, raised arm, bend, kneel and the pose halfway through a reach each take 256 bytes. With both directions that’s 2,560 bytes in bank 9. The game copies one pose at a time into the four pattern locations at `$C680–$C77F`. That’s the same space the game uses when he walks behind the palm.

### Keeping the face and body together

![Barnaby hops in his boots, Polly pecks at a biscuit and Pruitt stamps the form.](images/reactions.gif)

Barnaby’s eyebrows are in a sprite and his beard is in the bitmap. If the beard goes up four lines, the eyebrows have to follow. The build tool `motion.py` prepares two sets of changes for his body, one for a two-line hop and another for four lines. Both use the outline of Barnaby wearing both boots. Where a boot leaves the ground, the new pixels come from the empty clearing. The gaps between his legs stay fixed so the roots behind him don’t bounce along. At each height the program also moves sprite 6 by the same distance using its vertical position register, `$D00D`.

Polly’s beak dips into the biscuit three times. Each dip removes a row from the biscuit sprite. At the docks, the game waits for the player to dismiss Pruitt’s inspection line before bringing down the stamp. The next line is “Approved!”

![The dinghy rocks as Fennimore plugs the hole. The padlock and chain drop away when he uses the key.](images/dinghy.gif)

The dinghy is wider than four sprites side by side. For the rocking motion, the build tool compares the hull with a copy shifted by one line. Each difference costs three bytes, two for the address in the bitmap and one for the bits to flip. Applying the same list twice puts the hull back exactly where it started.

### What if the change has to last?

![The few cells replaced to move the coconut from the palm to the ground](images/patch.png)

The pink boxes mark the parts of the picture that change when the coconut falls. The game has to remember where the coconut is even if you leave the beach and come back.

It saves that fact in a flag, a value that can be true or false. When you return, the engine loads the original beach and uses the flags to decide which patches to apply. Each patch entry gives the cell number in two bytes, followed by the ten bytes needed to draw that cell. A change to one cell costs twelve bytes. A second copy of the beach would cost 6,000.

### Walking behind the palm

![Fennimore passing behind the palm trunk and the sign on his way to the docks](images/crossing.gif)

As Fennimore passes the palm tree, part of his white apron disappears behind the trunk. The palm is painted into the same flat picture as the sea. How can one part of that picture cover Fennimore while the rest stays behind him?

The game looks at his feet to decide which side of the tree he’s on. When he’s behind it, the engine makes a temporary copy of his pose with a trunk-shaped gap. The real tree shows through the gap.

At build time `depth.py` works out which dots to keep in each 24-dot row. A zero in this mask clears a bit of the sprite. A one keeps it. Clearing two adjacent bits makes one wide pixel transparent in the color layer and removes two fine dots from the white layer. The same mask works for both.

The processor puts the clipped pose in four spare pattern locations at `$C680–$C77F`. Those are extra pictures in RAM. The VIC-II still displays them through the same four sprite slots. As soon as Fennimore clears the trunk, the pointers go back to the ordinary walk cycle.

The [animation gallery](https://zsombornagy.github.io/escape-from-barnacle-bay-c64/animations.html) includes both walking directions, the pickups and the cast’s reactions. The frame buttons step between distinct images. A held pose appears once.

### The dinghy at three distances

![Fennimore rows out as the crab returns to the beach](images/departure.gif)

When the dinghy leaves, we can see the sand that was under it. A patch replaces the hull with two tracks leading down to the water. From here on, the boat moves independently of the beach.

At first the hull spans two sprites. Fennimore sits behind the gunwale, using the same small figure we see on the island map. The two hull sprites have lower numbers than the figure, so the VIC-II draws the gunwale in front of his legs.

The VIC-II can double a sprite’s width or height. It has no setting for shrinking one. As the boat gets farther away, a single sprite takes over from all four. It holds a smaller drawing of the boat and its passenger together. A final change of pattern reduces them to six wide pixels just before they disappear.
