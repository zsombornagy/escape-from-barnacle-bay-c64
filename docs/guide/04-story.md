## From a click to a conversation

![The title narrator introduces Fennimore, then the cook speaks for himself](images/opening.png)

The narrator reads the title and ending cards in the web edition. The cartridge imports the same paragraphs from the web page, then calls the original intro script during the build. Fennimore's first line is his own. The C64 shows uppercase text, wraps it to the panel and uses a hyphen for the long dash.

### Turning a joystick into a mouse

The program reads port 2 at `$DC00`. It inverts the five active-low bits so a pressed direction or button becomes a one. Holding a direction increases the speed from one to two and then three units per update. A quick tap still moves the pointer precisely.

Each hotspot has a rectangle, a place for Fennimore to stand and a preferred action. A double press on the same target in Walk mode uses that action. The window is 20 frames on PAL and 24 on NTSC, about four tenths of a second either way.

![Fourteen pocket icons decoded from the cartridge's character data](images/icons.png)

The inventory reuses the C64 font. The build scales each item silhouette to eight by eight pixels. Fourteen replacements take 112 bytes. The game copies them into the character set at `$CA00`. Text, verbs and icons can now share the same screen rows.

### Why Barnaby doesn't ask about a form straight away

![Old Barnaby's conversation choices before and after the paperwork and Hardtack topics unlock](images/questions.png)

A fixed list of questions would reveal information too soon. The web game constructs the list each time it opens a conversation. During the build, `story.js` runs those JavaScript handlers. When a handler tests a flag whose value is unknown, the compiler runs the handler again with each possible answer. It records a branch and stores identical sequences only once.

The C64 interpreter follows the resulting instructions. It can change a flag, transfer an item, display a line or offer a menu. Choosing a question runs its script and can return to a different menu. Asking for a signature only becomes possible when Fennimore has the form.

### A battle of words

![Walking the docks and choosing a reply in the Boast Battle](images/adventure.png)

Each round combines learned comebacks with three shuffled decoys. The right response depends on Hardtack's current boast. A loss returns the player to the adventure. The automated test deliberately loses before returning for a win.
