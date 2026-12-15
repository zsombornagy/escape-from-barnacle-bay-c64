## From browser game to C64 cartridge

Claude built the original web game. Codex built the Commodore 64 version. The browser player above runs the same 128 KiB cartridge you can load on a real C64.

[Play the original web game ↗](https://zsombornagy.github.io/escape-from-barnacle-bay/)

### What makes up one frame?

Look at the white apron, the cook's face and the little yellow crosshair. Each has a different job in the graphics hardware. This is the first playable frame, after Fennimore finishes speaking.

![The beach, Fennimore, the crosshair and the controls in a single frame](images/screen.png)

The **VIC-II**, the C64's video chip, reads a bitmap for the top 120 lines and characters for the bottom 80. The cook and the pointer are sprites. The chip draws them over the scene at coordinates the game supplies. The NPCs live in the room bitmap.

The diagram combines the room from cartridge bank 4, sprite data from bank 9, the pointer pattern and a text panel captured in VICE. The illustration generator checks every one of the 64,000 displayed pixels against the emulator screenshot.

### Why there was a flickering line

Switching from scenery to text a few cycles early made the chip read the wrong data at the right edge of the final picture line. The error moved as the interrupt timing varied. The pointer could change the timing too, because fetching its sprite data takes bus cycles.

The interrupt in `hardware.s` starts at raster line 167. It prepares the text settings, waits for line 170, then delays the switch until the final bitmap fetch. The order of the writes matters. First comes the font address in `$D018`, then text mode in `$D011`, then single-color characters in `$D016`. Line 171 starts the panel.

The optional scanlines in the browser are a separate CSS effect. They darken every third display line without changing the cartridge.
