## Can you get stuck?

Suppose you catch the boot and immediately give it to Barnaby. Later you discover you needed the coin inside. Have you just made the game impossible to finish?

You could play through once, remember to search the boot and never notice a problem. To test the other order, you’d have to play through again. Now consider every other pair of things you can do out of order.

### Starting at the ending

The program `explore.py` reads the same instructions the adventure runs from the cartridge. It keeps a record of the current room, the inventory, the story flags and any pending choice. Together those values describe a **state**. Walking to another room or answering a question can lead to another state.

Start with Fennimore on the beach. Try each available action and draw an arrow to the state it produces. Whenever an arrow leads somewhere new, add that state to the list of places to explore. If two routes lead to exactly the same state, the program only has to explore it once. Otherwise the simple act of walking to the docks and back could keep the search busy forever.

Finding the ending proves there’s at least one way to win. To find dead ends, the program starts a second search at victory and follows the arrows **backwards**. Every state it reaches this way has a route to the ending. Any state reached on the first pass and missed on the second is a place the player can get stuck.

| Story check | Result for this build |
| --- | ---: |
| Actions and replies considered | 91,230,714 |
| Reachable decision states | 982,000 |
| States with no path to victory | 0 |

And the coin? If you hand over the boot without searching it, Barnaby hears the doubloon rattling around and gives it back. If you’ve already emptied the boot, he has nothing to give you. The two routes can meet again with the same inventory.

The count depends on what the search remembers. It ignores variations in greetings and lets you revisit a topic without first leaving the conversation. It also assumes you can select the object you want. A fishing rod with a perfectly good script and a misplaced click area would pass this test.

### Playing through the joystick port

A second program, `test.py`, runs the cartridge in VICE, a C64 emulator. It stops the processor just after the game reads the joystick, supplies the value that a real joystick would produce and lets the processor continue. To pick up the rod, the test has to move the crosshair to the right part of the screen and press Fire.

It reads the text back from screen memory to check the result. The playthrough also asks Barnaby the same question on two visits, loses a Boast Battle, wins a later one and restarts the game after the ending.

### Did the flicker really go away?

Screen memory can contain every correct letter while the video chip draws the wrong pixels for a fraction of a line. To check the fault at the bottom of the beach, the test has to look at the picture.

It moves the cursor to six heights on the left, above and below the boundary between the beach and the panel. At each height it captures 65 frames. Then it compares a strip four lines high on the right, where the picture should stay still. If moving the cursor changes even one pixel there, the check fails.

That’s 390 frames on each video standard. The PAL and NTSC runs passed in VICE. I haven’t tested this build on a physical C64 yet.

### Which cartridge is running on this page?

Every version of the adventure fills a 128 KiB cartridge. That caused a problem in the browser. EmulatorJS could see the same filename and the same byte count and reuse an older copy even after the story had changed.

GitHub Actions now builds the page from these Markdown chapters and includes part of the cartridge’s SHA-256 hash in the filename. A change to a single byte gives the browser a new address to request. Before publication the build checks that the player and the download link point to the same file and compares it byte for byte with `barnacle.crt`.

When you choose **Play cartridge**, the browser downloads the VICE core from npm and checks its SHA-256 digest. The arrow keys, Space and touch controls operate joystick port 2. Letter keys reach the C64 keyboard. The browser runs the same cartridge you can load on a C64 with a Kung Fu Flash.
