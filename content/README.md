# Editing Barnacle Bay

This directory contains the game data for the C64 port. The starting point was web release `2026.12.22-5`, commit `a3ba200`. The conversion traced the interactions with different flag and inventory values and recorded the resulting branches. The C64 game now has its own source. Changes to the web game no longer change this build.

| File | What to edit |
| --- | --- |
| [game.json](game.json) | Starting script, conversation roots, speakers, repeat responses and end cards |
| [world.json](world.json) | Room targets, cursor bounds, standing positions, short names and default verbs |
| [paths.json](paths.json) | The three arms of the island trail, each starting at the fork |
| [actions.json](actions.json) | Script to run for each target, verb and item combination |
| [scripts.json](scripts.json) | Lines, decisions, state changes, choices and battle outcomes |
| [items.json](items.json) | Inventory names, short panel labels and icon rectangles |
| [music.json](music.json) | Track notes, instruments and seconds per beat |
| [art](art) and [sprites](sprites) | Room pictures, changes to objects, character poses and walk strips |

## Following a puzzle

Find `dock/water` in `actions.json`. Its `use rod` entry points to `s112`. A specific item takes precedence over `use *` or `give *`. The plain `use` entry handles the verb with no item selected.

A script runs from top to bottom. Follow the references in a test to reach the next script. In `["test","flag:boot","s110","s111"]` the first destination applies before the boot has been caught and the second applies afterwards. A flag records an event. A key such as `has:boot` records current ownership, which can change when Fennimore hands it over.

| Instruction | Effect |
| --- | --- |
| `say` | Display one speaker's line until Fire |
| `turn`, `greet`, `random` | Cycle through lines, reserve the first for the first visit, or choose at random |
| `set`, `test` | Write a Boolean value or branch on it |
| `menu`, `return` | Offer label and script pairs, or rebuild the current speaker's menu |
| `again` | Compare the following answer with the last one for this question and speaker |
| `bout`, `music` | Select battle replies or switch the battle theme |
| `enter`, `win` | Load a location or show the end cards |

The last menu entry is the exit. The player can leave by clicking outside the choices. Once the exit is the only remaining option the engine selects it automatically.

## Building

From the repository root, run `make assets && make -B && make check`. The conversion uses Python 3, Pillow and NumPy. Assembly and packaging use cc65 and VICE's cartconv. Commit the edited sources, regenerated files under `data/` and `barnacle.crt` together.

The engine uses fixed item, speaker and verb indices. Keep those arrays in order. Hotspots use 160 × 120 coordinates. The map uses the same points for drawing the trail and moving the sprite. Room-specific drawing code and animation masks live in the Python files at the repository root. The C64 reuses the earlier object change crops where the port still uses the original puzzle poses. Browser effects, voice clips and the browser save system are outside the cartridge build.
