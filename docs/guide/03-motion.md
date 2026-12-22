## Sprite animation and depth

Fennimore occupies four of the VIC-II's eight hardware sprites. Two vertically stacked multicolor sprites give him a 24 × 42 display area. The other two overlay the white details at full horizontal resolution.

![Fennimore's multicolor body, high-resolution white mask and combined pose](images/sprite.png)

A multicolor sprite encodes each double-width pixel with two bits. One value is transparent. The two halves share black and pink, leaving one independent color per half. The upper half uses blue for the shirt and the lower half uses brown. The high-resolution overlay uses one bit per pixel, which keeps the edges of the hat and apron sharp.

### Walk cycle

![The six walking frames in right-facing order](images/stride.png)

`sprites.py` combines the web game's separate body and leg strips and mirrors each pose before encoding it. The idle pose and six walking frames take 3,584 bytes for both directions. Each pose occupies 256 bytes, including one padding byte per sprite.

The game normally advances the animation every four movement updates by changing four sprite pointers at `$C3FA`. Sprites 0 and 1 draw the crosshair and its shadow. The game disables both while the player reads a line of dialogue.

### Faces at full horizontal resolution

![The five character portraits with the detail sprites in place](images/faces.png)

In the room bitmap, a dot for an eye is two pixels wide. Reducing the web artwork to that grid sometimes merged an eye with an eyebrow or dropped it entirely. Each head now has a hand-drawn color base. A single-color sprite adds the features that need finer spacing, including the rims of Quibble’s glasses.

The tavern uses all eight sprite slots. Hardtack and Molly each use one for facial detail. Their sprites have lower priority than Fennimore and the cursor, so their eyes stay behind him as he walks past. Polly’s wing and beak still animate in the bitmap.

![Fennimore walks across the beach and Hardtack greets him in the tavern](../walk.gif)

A blink takes two operations with the same XOR mask. The first changes the eye pixels and the second restores them. Mouth movements follow the length and punctuation of a line, so the speaker can return to the idle pose while the text stays on screen.

![The crab snaps its claws in turn and blinks beside the bottle](images/crab.gif)

The crab has three XOR masks, one for each pincer and one for both eyes. An eight-bit frame counter sets the timing. At 50 Hz the sequence repeats about every five seconds. When Fennimore hands over the coconut, the engine clears any active masks before replacing the crab’s cells with sand.

### Persistent changes to a room

![The few cells replaced to move the coconut from the palm to the ground](images/patch.png)

The pink boxes mark the cells affected by the falling coconut. Each patch entry contains a two-byte cell number, eight bitmap bytes and two color bytes. On returning to the beach, the engine reloads the original room and applies the patches selected by the current puzzle flags.

### Foreground masking

![Fennimore passing behind the palm trunk and the sign on his way to the docks](images/crossing.gif)

The web renderer uses the vertical position of Fennimore's feet to determine whether he passes in front of the palm or behind it. The C64 version has the tree and sign in the background bitmap, so the engine has to clip the character when he passes behind either object.

`depth.py` calculates a 24-bit visibility mask for each overlapping sprite row. Clearing adjacent bits in pairs removes one multicolor pixel and the two corresponding high-resolution pixels. Both layers can therefore use the same mask.

A 6502 routine writes the clipped pose into four reserved sprite slots at `$C680–$C77F`. Once Fennimore clears the foreground, the engine switches the pointers back to the original frames.
