# Editing Barnacle Bay

This directory contains the game data for the C64 port. The current story snapshot is web release `2026.12.27-1`, commit `14f67a5`. The full revision is in `game.json`. The conversion traced the interactions with different flag and inventory values and recorded the resulting branches. The C64 game has its own source. Changes to the web game no longer change this build.

| File | What to edit |
| --- | --- |
| [game.json](game.json) | Starting script, conversation roots, speakers, repeat responses and end cards |
| [world.json](world.json) | Room targets, cursor bounds, standing positions, short names and default verbs |
| [paths.json](paths.json) | The three arms of the island trail, each starting at the fork |
| [actions.json](actions.json) | Script to run for each target, verb and item combination |
| [scripts.json](scripts.json) | Lines, decisions, state changes, choices and battle outcomes |
| [items.json](items.json) | Inventory names, panel labels (8 characters, or 18 for the two forms) and icon rectangles |
| [music.json](music.json) | Track notes, instruments and seconds per beat |
| [art](art) and [sprites](sprites) | Room pictures, changes to objects, character poses and walk strips |

The [worked dialogue example](../docs/guide/04-story.md#adding-a-question-to-mollys-menu) adds a question to both of Molly’s menus. It includes a [patch](../docs/examples/molly.patch), a VICE capture and instructions for building a separate cartridge.

## Following a puzzle

Find `dock/water` in `actions.json`. Its `use rod` entry points to `s134`. A specific item takes precedence over `use *` or `give *`. The plain `use` entry handles the verb with no item selected.

A script runs from top to bottom. Follow the references in a test to reach the next script. In `["test","flag:boot","s126","s131"]` the first destination applies before the boot has been caught and the second applies afterwards. A flag records an event. A key such as `has:boot` records current ownership, which can change when Fennimore hands it over.

| Instruction | Effect |
| --- | --- |
| `say` | Display one speaker's line until the next button press |
| `turn`, `greet`, `random` | Cycle through lines, reserve the first for the first visit, or choose at random |
| `set`, `test` | Write a Boolean value or branch on it |
| `menu`, `return` | Offer label and script pairs, or rebuild the current speaker's menu |
| `again` | Compare the following answer with the last one for this question and speaker |
| `bout`, `music` | Select battle replies or switch the battle theme |
| `cue` | Trigger a gesture, change rooms or show an ending picture |
| `enter`, `win` | Load a location or show the end cards |

The last menu entry is the exit. The player can leave by clicking outside the choices. Once the exit is the only remaining option the engine selects it automatically.

## Building

From the repository root, run `make -B && make check`. The conversion uses Python 3, Pillow and NumPy. Assembly and packaging use cc65 and VICE's cartconv. GNU Make 4.3 or newer tracks generated files. The engine comparison tests need a native C99 compiler. Commit the edited sources, regenerated files under `data/` and `barnacle.crt` together.

The engine uses fixed item, speaker and verb indices. Keep those arrays in order. Hotspots use 160 × 120 coordinates. The map uses the same points for drawing the trail and moving the sprite. Room-specific drawing code and animation masks live in the Python files at the repository root. The C64 reuses the earlier object change crops where the port still uses the original puzzle poses. Browser effects, voice clips and the browser save system are outside the cartridge build.


## Reviewing a web release

The optional importer needs Python 3, Git, Node.js and a local Git repository containing the original web game. It executes JavaScript from both commits, so use a trusted repository and reviewed revisions. A regular C64 build uses none of the web files.

For example, with a sibling checkout named `escape-from-barnacle-bay`, these commands fetch the latest web branch, display the changes, and save a candidate in a new directory. The working tree of the web repository stays on its current commit.

```sh
web=../escape-from-barnacle-bay
python3 tools/import-web.py "$web" main --fetch --diff
revision=$(git -C "$web" rev-parse FETCH_HEAD)
python3 tools/import-web.py "$web" "$revision" --out /tmp/barnacle-review
```

Without `--fetch` the importer uses only local Git objects. Both the revision recorded in `content/game.json` and the incoming revision must be available. The comparison follows script references, so renumbering a script does not count as a dialogue change. The report lists changed existing interactions and counts new combinations. The detailed diff includes those combinations.

The merge compares each interaction with its previous web version. A C64-only edit survives. If both sides changed the same interaction, the import stops. Repeat `--keep` for any existing changed entries to retain, using the exact report keys, for example `--keep intro` or `--keep 'dock/water: use rod'`. A retained entry becomes a local override relative to the new snapshot. Changes to cast metadata, cards or inventory definitions can require manual reconciliation.

Once the candidate looks right, apply the same revision and any chosen overrides, then rebuild and test.

```sh
python3 tools/import-web.py "$web" "$revision" --apply
make -B && make check
```

The importer compiles the candidate story in a temporary directory before writing `game.json`, `items.json`, `actions.json` and `scripts.json`. It keeps existing short labels. C64 room art, portraits, paths, hit areas and music stay local. Review web engine and room changes separately. New verbs, new rooms, new hotspots, unsupported script operations or more than 18 item definitions need engine work. The tracer uses the C64 target list and does not discover extra web hotspots automatically.

The ending runs in the same scripts as the four ways to launch the dinghy. A `cue` between lines changes the view or plays a gesture. The importer traces `sailAway()` along with the other handlers. The three 320 × 150 stills in `art/` were captured from the original game with the speech layer hidden. The ship appears between the first and second lines at sea. The two sea pictures are redrawn in `pipeline/ending.py` on the 160 × 120 multicolor grid. The supper picture uses the original background with a local palette and new figures drawn at cartridge resolution. The encoder gives small details such as faces and lantern light extra weight when choosing three inks per cell.


## Identifiers and content limits

The order of verbs, inventory items and speakers in `game.json` must match [the runtime contract](../pipeline/contracts.py). Reordering these lists can silently change a keyboard shortcut, the meaning of an inventory bit or the sprite that speaks. The compiler checks the lists and writes IDs and table offsets to `data/story.h`. The room order also determines which picture occupies each cartridge bank.

A hotspot's position in `data/world.h` selects its action row. The same source order drives the compiler. Two different clickable areas can share one action target, as the shop shelves do. Inventory rows follow the hotspots. Each row has nine verbs, eighteen Give combinations and eighteen Use combinations. The final two groups use the inventory order. The introduction and conversation pointers follow the rows.

A rotating sequence needs 1–255 lines. A greeting needs at least two because it plays line zero once and restarts at line one. Counters shared between scripts must agree on the operation and length. Random quips bypass the counter. A dialogue menu has two to eight distinct choices including the exit, with nine printed rows available. The compiler checks the tallest possible selection of battle replies. Spoken text must fit seven rows and 254 characters. The word buffer and the starting column also limit the longest unbroken word.

The C64 uses the generated header and binary together. Commit both after a content change. The byte-for-byte comparison in `make verify` catches a stale header even when its changes would leave the cartridge unchanged.
