## Joystick input and dialogue scripts

The port retains the web game's nine verbs. The joystick moves a crosshair over the same objects the player would select with a mouse. The main loop reads port 2 at `$DC00` and inverts the five active-low bits. A tap moves one unit. Holding a direction increases the step to two units after six updates and three after sixteen.

Each hotspot defines a rectangle, a standing position and a default action. In Walk mode, pressing Fire twice over the same target selects that action. The timing window is about 400 ms on both video standards, or 20 PAL frames and 24 NTSC frames.

### Keyboard shortcuts

The keys follow the three rows of the verb panel. Press a key once, then select the target with Fire. For Give and Use, select an inventory item first.

| Left | Middle | Right |
| --- | --- | --- |
| Q · Give | W · Pick up | E · Use |
| A · Open | S · Look at | D · Push |
| Z · Close | X · Talk to | C · Walk to |

The C64 keyboard and joystick port 2 share CIA 1. The game scans three keyboard rows by setting one bit at a time in the port A direction register at `$DC02`. It reads the columns at `$DC01`, then restores the joystick pins to inputs. A held key selects its verb once. The shortcuts are inactive during dialogue and battles.

### Inventory

![Fourteen pocket icons decoded from the cartridge's character data](images/icons.png)

The build reduces each inventory silhouette to an 8 × 8 monochrome glyph. All fourteen icons fit into 112 bytes of the copied character set at `$CA00`. This lets the text renderer place an icon beside an item name with a single character code.

### Compiling the dialogue

![Title screen and Fennimore's first line in VICE](images/opening.png)

The port follows the December 22 web release. Pressing Fire at the title goes straight to Fennimore waking up on the beach. A line stays on screen until the next press.

At the docks, using the rod on the water brings up seaweed, a bent fork and finally a boot. The entry for `dock/water` in `actions.json` points to a script in `scripts.json` that tests the previous catches. Each test compiles to an opcode, a flag number and two 16-bit addresses. The engine follows one address when the flag is clear and the other when it’s set.

![Old Barnaby's conversation choices before and after the paperwork and Hardtack topics unlock](images/questions.png)

The interpreter evaluates those branches each time it opens a conversation menu. For example, Barnaby's signature becomes a topic once Fennimore has the form. A separate condition controls the question about Captain Hardtack. Questions disappear as you ask them. When a later conversation produces the same answer, the character can comment on the repetition. The engine compares addresses because the compiler stores identical lines only once.

### Boast Battle

![The dock inventory and Hardtack's reply menu](images/adventure.png)

Each round combines the comebacks Fennimore has learned with three randomly selected decoys. The interpreter shuffles the list and keeps each line paired with its response script. Hardtack reacts differently to an unrelated comeback and a generic wrong answer.
