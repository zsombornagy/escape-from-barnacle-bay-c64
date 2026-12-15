# Escape from Barnacle Bay • Commodore 64

Fennimore Pike fell asleep in a dinghy. Now his ship has sailed off with his secret chowder recipe. Get the boat seaworthy, deal with the dockmaster and beat Captain Hardtack at his own game.

![Beach in VICE](docs/beach.png) ![Boast Battle in VICE](docs/battle.png)

## Play on a C64

Copy [barnacle.prg](barnacle.prg) to your Kung Fu Flash SD card. With the computer off, connect the cartridge and a joystick in **port 2**. Power up, select the PRG in the cartridge browser and launch it. Press fire at the title screen. The game loads in one go and needs no disk.

| Joystick | Action |
| --- | --- |
| Left / right | Cycle through targets. A flashing arrow marks the selection. |
| Up / down | Cycle through actions, including inventory uses. |
| Fire | Confirm, start or replay. |
| Any direction during a battle | Browse replies, then press fire to answer. |

Return the stick to centre between moves. To use an item, select its target first. To open the bottle, search the boot or read the note, browse actions at any target while carrying the item. Use **Walk** on a path or doorway to change rooms.

## About the port

This adaptation of [the web game](https://zsombornagy.github.io/escape-from-barnacle-bay/) keeps its five locations, puzzle chain and three-round Boast Battle. The C64 shows fixed scenes with object changes, condensed dialogue and contextual actions. There is no walking animation, voice-over or saved progress.

The VIC-II displays 160 × 112 multicolor pixels above eleven text rows. A raster interrupt switches modes and advances eight arrangements of the original scores. The SID plays three parts with simplified chords and no recorded ambience. Pitch is tuned for PAL.

## Build and test

Run `make -B` with cc65 and Make installed. The generated graphics and music in `data/` are included. To refresh them from the web source at `_inbox/escape-from-barnacle-bay/`, install Pillow and NumPy, then run `make assets` followed by `make`.

For the automated playthrough, launch a fresh VICE x64sc instance with C64 ROMs configured.

```sh
x64sc -pal -autostartprgmode 1 -autostart barnacle.prg -remotemonitor -remotemonitoraddress ip4://127.0.0.1:6522
```

Once the title appears, run `python3 test.py` in another terminal. Use `-ntsc` instead of `-pal` for NTSC. The test sets a breakpoint immediately after the port read, supplies joystick values and checks screen RAM through defeat, victory and replay. It contains spoilers.
