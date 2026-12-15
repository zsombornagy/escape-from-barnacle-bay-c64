## Joystick input and dialogue scripts

The port retains the web game's nine verbs. The joystick moves a crosshair over the same objects the player would select with a mouse. The main loop reads port 2 at `$DC00` and inverts the five active-low bits. A tap moves one unit. Holding a direction increases the step to two units after six updates and three after sixteen.

Each hotspot defines a rectangle, a standing position and a default action. In Walk mode, pressing Fire twice over the same target selects that action. The timing window is about 400 ms on both video standards, or 20 PAL frames and 24 NTSC frames.

### Inventory

![Fourteen pocket icons decoded from the cartridge's character data](images/icons.png)

The build reduces each inventory silhouette to an 8 × 8 monochrome glyph. All fourteen icons fit into 112 bytes of the copied character set at `$CA00`. This lets the text renderer place an icon beside an item name with a single character code.

### Compiling the web dialogue

![Title narration and Fennimore's first line in VICE](images/opening.png)

The title and ending text come from the web game's HTML. Fennimore's opening dialogue comes from the same JavaScript function that runs in the browser. The cartridge displays the text in uppercase and splits the title across two pages to fit the ten-row panel.

`story.js` runs the original interaction handlers in Node.js during the build. When a handler tests an unknown flag, the compiler runs the handler again for both values. It records the branch and stores identical instruction sequences only once.

![Old Barnaby's conversation choices before and after the paperwork and Hardtack topics unlock](images/questions.png)

The interpreter evaluates those branches each time it opens a conversation menu. For example, Barnaby's signature becomes a topic once Fennimore has the form. A separate condition controls the question about Captain Hardtack. Returning to the menu after a reply can reveal new options within the same conversation.

### Boast Battle

![The dock inventory and Hardtack's reply menu](images/adventure.png)

Each round combines the comebacks Fennimore has learned with three randomly selected decoys. The interpreter shuffles the list and keeps each line paired with its response script. Hardtack reacts differently to an unrelated comeback and a generic wrong answer.
