## What happens when you press Fire?

With the pointer over Pruitt, the sentence says **Look at** and **Talk to** lights up. The sentence describes a single press of Fire. The yellow verb tells us what a double press will do.

A joystick has just one button, so the first press records the target and the frame number. A second press on Pruitt within 18 PAL frames or 21 NTSC frames starts the conversation. Both intervals are about 350 milliseconds. If the time runs out, Fennimore describes Pruitt instead. Scenery with only a Look action responds immediately.

Choosing **Walk to** explicitly bypasses that timer. The web game moves Fennimore 60 pixels horizontally each second. Each step on the C64 covers two pixels, so we need 30 steps per second. On PAL that works out to three steps every five frames. On NTSC it’s one every two frames.

### Reading a joystick

The processor reads a byte at `$DC00`. Five bits report up, down, left, right and Fire. Pressing a switch connects its line to ground, so a pressed button reads as zero. The game flips those bits to make a one mean pressed.

A short tap moves the cursor by one unit. If we hold the same direction, the cursor speeds up to two units after six updates and three after sixteen. The slower start helps you point at something as narrow as the fishing rod.

### Why the keyboard needs a turn

| Left | Middle | Right |
| --- | --- | --- |
| Q · Give | W · Pick up | E · Use |
| A · Open | S · Look at | D · Push |
| Z · Close | X · Talk to | C · Walk to |

The keys follow the layout of the verb panel. For example, E selects **Use**. We can then pick an item and press Fire over its target.

Inside the C64, each key connects a row wire to a column wire. To find out which key is down, the game pulls one row low and checks which column follows it. The complication is that the joystick in port 2 shares the row wires.

The chip that handles both is called CIA 1. Its direction register at `$DC02` lets the game drive one row at a time while the other pins stay inputs. The game reads the columns at `$DC01` and ignores any that were already low before the scan. After checking the four rows containing the shortcuts, it returns all the pins to inputs for the joystick.

The number keys share those four rows. Each row gives us a pair of numbers, starting with 1 and 2. A reply can wrap across two lines, and still gets a single number. Once the game shuffles the Boast Battle answers, it assigns numbers in the order they appear. Both the joystick and the keyboard select from that same list.

### How the fishing rod fits in the font

![Eighteen pocket icons decoded from the cartridge's character data](images/icons.png)

Each item in the inventory has a little picture beside its name. How does the game draw those pictures in character mode?

The character generator will draw any eight rows of bits you give it. The build reduces each item to an 8 × 8 silhouette. At startup the game copies those shapes into its font at `$CA00`. Eighteen pictures cost 18 × 8 = 144 bytes. Printing the rod beside its name takes one character position. Most rows hold two items. The blank form takes a full row so its name fits, and the label changes to “signed form” when Barnaby signs it. The inventory grows upward when the first five rows fill up.

### Three sprites for a fishing rod

![Fennimore fishing from the quay in VICE. The float dips twice before the line comes up.](images/fishing.gif)

The VIC-II has eight sprites. Fennimore uses four and Pruitt’s face uses one. Where do the three for the fishing rod come from?

Once Fennimore reaches the water, the crosshair disappears. Its two sprites become the pole and the line. The last free sprite draws the pink float. The pole stays still while the line slides down behind it. The two sprites overlap along a single column of pixels, so the line looks as though it’s getting longer.

The float follows a table of 20 heights. Each lasts five frames on PAL or six on NTSC, about a tenth of a second. Two quick dips signal a bite. After two seconds the game restores the pointer sprites and runs the script for the catch.

### Following a cast of the line

**Puzzle spoilers follow.** The next example gives away what you can catch at the docks.

![Title screen and Fennimore's first line in VICE](images/opening.png)

Every line, from Fennimore’s first words on the beach to his reaction to a catch, stays on screen until you press Fire. Behind each line is a short program. You can follow one of them by choosing **Use fishing rod with water**.

The C64 project stores the story in editable JSON files. In `actions.json`, the entry for `use rod` under `dock/water` points to a script called `s134`. If we follow that reference into `scripts.json`, we find a single question. Is there seaweed in Fennimore’s pocket?

| Question | If no | If yes |
| --- | --- | --- |
| Does he have seaweed? | Keep the seaweed | Check for the bent fork |
| Does he have the fork? | Keep the fork | Check the boot flag |
| Has he caught the boot? | Reel in the boot | Check for the empty tin |
| Does he have the tin? | Keep the tin | Check for fish bones |
| Does he have the bones? | Keep the bones | Rotate through seven repeat catches |

The boot is the only one of these items Fennimore can give away. If the third question checked his pockets, he could catch the boot again after giving it to Barnaby. A separate flag remembers the catch.

### Six bytes for a question

During the build, `story.py` translates the first question into six bytes. Here they are in the order the C64 reads them from this cartridge.

| Bytes | Meaning |
| --- | --- |
| `02` | Test a flag |
| `18` | Inventory slot for seaweed, hexadecimal for 24 |
| `CC 2C` | If empty, continue at `$2CCC` |
| `B0 2E` | If occupied, continue at `$2EB0` |

The C64 stores the low byte of an address first. At `$2CCC` the next four bytes are `01 00 9F 2C`. The first tells the engine to speak, the second selects Fennimore, and the last two point to his line at `$2C9F`. After the line, the script puts the seaweed in his pocket.

### How the bartender becomes Molly

The cursor calls her “bartender” until someone says her name. During conversion, the compiler marks lines that contain a character’s name. When an islander speaks one of those lines, the game remembers the introduction. Fennimore’s own questions don’t count.

### Why Barnaby has more to say the second time

![Old Barnaby's conversation choices before and after the paperwork and Hardtack topics unlock](images/questions.png)

The same kind of test decides whether you can ask Barnaby to sign a form. Having the form adds one question. Hearing about Boast Battles adds another. After each answer the game checks the conditions again and hides topics you’ve already covered in this conversation.

When we return later, the old questions are available again. Barnaby sometimes points this out. The compiler stores identical lines of text only once, so the game can compare the address of his first answer with the one it remembered. If the answer has changed, he gets straight to the new information.

### Hardtack’s Boast Battle

![The dock inventory and Hardtack's reply menu](images/adventure.png)

The answer that beat Hardtack last time might be in a different place this time. The game adds the comebacks you’ve learned to three of six possible bad answers and mixes the list. Each entry keeps two addresses together, one for the words you see and one for the script that runs if you choose them. This is how Hardtack can tell a misplaced comeback from a hopeless guess even when they occupy the same position in different rounds.
