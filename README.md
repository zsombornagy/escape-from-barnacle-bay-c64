# Escape from Barnacle Bay • Commodore 64

Fennimore Pike fell asleep in a dinghy. Now his ship has sailed off with his secret chowder recipe. Get the boat seaworthy, deal with the dockmaster and beat Captain Hardtack at his own game.

![Joystick gameplay captured in VICE](docs/walk.gif)

## Play the cartridge edition

Copy **[barnacle.crt](barnacle.crt)** to your Kung Fu Flash SD card. With the computer off, connect the cartridge and a joystick in **port 2**. Power up, launch the CRT in the cartridge browser and press fire at the title screen. For VICE, run `x64sc -cartcrt barnacle.crt` and map a joystick to port 2.

Move the crosshair in eight directions. Hold a direction to accelerate or tap for precision. The crosshair turns yellow over a target. Press fire to click.

- **Walk to** is the default. Click the ground to move, or a path or doorway to travel. Click again to redirect Fennimore.
- **Double-tap fire** on the same target within 0.4 seconds while **Walk to** is selected. Fennimore starts walking on the first tap. The second tells him to talk to a person, pick up a loose item, examine scenery or push the rowboat. In your pockets, double-tap the bottle to open it or the boot to search it.
- Choose **Look at**, **Pick up**, **Talk to**, **Open**, **Close** or **Push**, then click a target. You can also open or inspect an item in your pockets.
- For **Use** and **Give**, click the verb, an inventory item and finally the target. The cyan sentence above the panel shows your selection. Choose another verb to cancel.
- Click a line of dialogue to answer. In a Boast Battle, the replies you have learned appear alongside the bad ones.

The [earlier single-load PRG](barnacle.prg) is also included. It has static scenes and different controls. Left and right select targets, up and down select actions, and fire confirms. Its source is at commit `63d673d`.

## Art and sound

[Compare the room artwork](docs/room-notes.md) · [See the enlarged cast](docs/cast.png) · [Hear Hardtack in VICE](docs/hardtack.wav)

Dialogue uses short SID chirps with a different pitch range for each speaker. Fire interrupts the chatter. Two voices keep playing the score while the third follows the speech rhythm, then resumes the melody. The sample is a recording from the emulator. The cartridge synthesizes the sound live.

## How the cartridge works

This adaptation of [the original web game](https://zsombornagy.github.io/escape-from-barnacle-bay/) keeps its five locations, puzzle chain and three-round Boast Battle. Dialogue is condensed. Navigation uses a floor area per room and predefined interaction points. There is no voice-over or saved progress.

The 128 KiB Ocean cartridge boots from bank 0. A small loader running in the cassette buffer copies banks 1–3 into RAM at `$0801`. Each room has a dedicated 8 KiB bank, selected at `$DE00` on entry. Only the active picture occupies VIC memory. Small patches update objects as puzzles progress.

The VIC-II displays 160 × 120 multicolor pixels above ten text rows. Four hardware sprites layer high-resolution detail over Fennimore's multicolor body. The six walking frames and idle pose are mirrored for left and right. Two more sprites form the crosshair and shadow. A raster interrupt changes display modes and advances eight SID arrangements of the original scores. Pitch is tuned for PAL.

## Build and test

Run `make -B` with cc65, Make, Python 3 and VICE's `cartconv` installed. The generated graphics and music in `data/` are included. To refresh them from the web source at `_inbox/escape-from-barnacle-bay/`, install Pillow and NumPy, then run `make assets` followed by `make`.

For the automated playthrough, launch a fresh VICE x64sc instance with C64 ROMs configured.

```sh
x64sc -pal -cartcrt barnacle.crt -remotemonitor -remotemonitoraddress ip4://127.0.0.1:6522
```

Once the title appears, run `python3 test.py` in another terminal. Use `-ntsc` instead of `-pal` for NTSC. The test sets a breakpoint immediately after the port read, supplies joystick values, checks sprite animation and screen RAM, and closes the emulator after replay. It contains spoilers.
