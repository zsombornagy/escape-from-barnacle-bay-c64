## Four sprites for one cook

A normal C64 hardware sprite is 24 × 21 pixels. Fennimore stands 42 pixels tall. Two sprites stacked vertically give him the height he needs. A second pair in front adds the white details.

![Fennimore's multicolor body, high-resolution white mask and combined pose](images/sprite.png)

The multicolor pair gives each wide pixel two bits. One code is transparent, leaving three colors. The upper sprite uses blue for the shirt and the lower one uses brown. Both share black and the pink skin tone. The front pair uses one bit per narrow pixel, keeping the hat brim and apron crisp.

### Six steps and an idle pose

![The six walking frames in right-facing order](images/stride.png)

The build combines the original body and leg strips, then mirrors the source poses before encoding them. One sprite uses 63 bytes plus a padding byte. Four sprites × 64 bytes × seven poses × two directions comes to **3,584 bytes**.

Each walking pose lasts four movement updates. To change it, the game writes four new sprite pointers starting at `$C3FA`. The shape data stays in memory. The cursor and its one-pixel shadow take two more sprites, leaving two of the VIC-II's eight unused.

### How the other characters move

The C64 can animate the tavern even with six sprites already in use. The build looks up the actual palette of each affected cell and calculates which bits must change for a blink, an open mouth or a raised wing. Applying the same exclusive OR mask twice restores the original pixels.

![Fennimore walks across the beach and Hardtack greets him in the tavern](../walk.gif)

The characters blink at different points in the frame counter. Polly flicks a wing twice. A short sequence of mouth movements follows the letters and pauses at punctuation. The mouth closes even if the player leaves the line on screen.

### Changing the world

![The few cells replaced to move the coconut from the palm to the ground](images/patch.png)

The pink boxes mark the cells replaced when the coconut falls. Each replacement holds a two-byte cell number, eight bitmap bytes and two color bytes. The game remembers story flags. When Fennimore returns, it loads the original beach and reapplies the changes those flags require.

### Walking behind the palm

![Fennimore passing behind the palm trunk and the sign on his way to the docks](images/crossing.gif)

The original web game draws objects in order of depth. On the beach, what matters is where Fennimore's feet touch the sand. Near the water he can pass behind the palm. Closer to the viewer, his whole body should cover the trunk.

The C64 room already contains the tree and sign. To reveal those pixels, the game makes parts of Fennimore transparent. The build tool `depth.py` traces the trunk's curve and the shape of the arrow and post. For each row of the cook's 24-pixel-wide sprite it produces three bytes. A one keeps a bit of the sprite. A zero clears it.

The same mask works on both layers because it clears pairs of bits together. That hides one wide multicolor pixel and the two corresponding white detail pixels. The assembly routine writes the clipped pose into four spare shape slots in RAM at `$C680–$C77F`. The same four hardware sprites display it. As soon as Fennimore steps clear, the pointers can use the original walk cycle again.
