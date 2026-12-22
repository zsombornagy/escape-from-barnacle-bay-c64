## What happens when you press Fire?

With **Walk to** selected and the cursor over a character, a single tap of Fire sets Fennimore walking straight away. A quick second tap tells him to talk when he gets there. How can the game respond to the first tap before it knows whether a second one is coming?

The first tap sets a destination and records the target and the time. A second tap on the same target can change what Fennimore will do when he arrives. The game gives you 20 frames on a PAL machine or 24 on NTSC. At roughly 50 and 60 frames per second respectively, both give you about four tenths of a second.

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

The chip that handles both is called CIA 1. Its direction register at `$DC02` lets the game drive one row at a time while the other pins stay inputs. The game reads the columns at `$DC01` and ignores any that were already low before the scan. After checking the three rows containing the shortcuts, it returns all the pins to inputs for the joystick.

### How the fishing rod fits in the font

![Fourteen pocket icons decoded from the cartridge's character data](images/icons.png)

Each item in the inventory has a little picture beside its name. How does the game draw those pictures in character mode?

The character generator will draw any eight rows of bits you give it. The build reduces each item to an 8 × 8 silhouette. At startup the game copies those shapes into its font at `$CA00`. Fourteen pictures cost 14 × 8 = 112 bytes. Printing the rod beside its name takes one character position.

### Following a cast of the line

**Puzzle spoilers follow.** The next example gives away what you can catch at the docks.

![Title screen and Fennimore's first line in VICE](images/opening.png)

Every line, from Fennimore’s first words on the beach to his reaction to a catch, stays on screen until you press Fire. Behind each line is a short program. You can follow one of them by using the fishing rod on the harbor water.

The C64 project stores the story in editable JSON files. In `actions.json`, the entry for `use rod` under `dock/water` points to a script called `s112`. If we follow that reference into `scripts.json`, we find a single question. Has the boot already been caught?

| Question | If no | If yes |
| --- | --- | --- |
| Has the boot been caught? | Check for seaweed | Catch more seaweed |
| Has seaweed been caught? | Catch seaweed | Check for the fork |
| Has the fork been caught? | Catch the bent fork | Bring up the boot |

The order matters. Once we give the boot away, it disappears from the inventory. The game still remembers the catch, so the next time we go fishing Fennimore gets more seaweed. The game needs both facts.

### Six bytes for a question

During the build, `story.py` translates the first question into six bytes. Here they are in the order the C64 reads them from this cartridge.

| Bytes | Meaning |
| --- | --- |
| `02` | Test a flag |
| `26` | The flag for having caught the boot |
| `78 2E` | If clear, continue at `$2E78` |
| `B4 2E` | If set, continue at `$2EB4` |

Those last two pairs look backwards because the C64 stores the low byte of an address first. At `$2E78` the engine finds another test. On the first cast that test sends it to `$2DC5`, where it records the catch and asks Fennimore to speak. His line begins at `$2D72`. We’ll find the actual letters in the cartridge in the next chapter.

### Why Barnaby has more to say the second time

![Old Barnaby's conversation choices before and after the paperwork and Hardtack topics unlock](images/questions.png)

The same kind of test decides whether you can ask Barnaby to sign a form. Having the form adds one question. Hearing about Hardtack adds another. After each answer the game checks the conditions again and hides topics you’ve already covered in this conversation.

When we return later, the old questions are available again. Barnaby sometimes points this out. The compiler stores identical lines of text only once, so the game can compare the address of his first answer with the one it remembered. If the answer has changed, he gets straight to the new information.

### Hardtack’s Boast Battle

![The dock inventory and Hardtack's reply menu](images/adventure.png)

The answer that beat Hardtack last time might be in a different place this time. The game adds the comebacks you’ve learned to three of five possible bad answers and mixes the list. Each entry keeps two addresses together, one for the words you see and one for the script that runs if you choose them. This is how Hardtack can tell a misplaced comeback from a hopeless guess even when they occupy the same position in different rounds.
