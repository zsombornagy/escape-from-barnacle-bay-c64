"""Pack a 128 KiB Ocean cartridge. Banks 1-3 hold the resident program."""
from pathlib import Path
import re

# The linker reserves stack space at the top of RAM but knows nothing
# about the cursor backup and panel buffers below it.
cursor_backup = 0x6E00
segments = Path('game.map').read_text()
bss = re.search(r'^BSS +[0-9A-F]+ +([0-9A-F]+) ', segments, re.M)
if not bss or int(bss[1], 16) >= cursor_backup:
    raise SystemExit('Cannot fit engine BSS below the cursor backup at $6E00')

boot = Path('boot.bin').read_bytes()
prg = Path('engine.prg').read_bytes()
rooms = Path('data/rooms.bin').read_bytes()
assert len(boot)<=8192 and prg[:2]==b'\x01\x08' and len(prg)-2<=24576
assert len(rooms)==5*6000
depth=Path('data/depth.bin').read_bytes()
assert len(boot)<=256 and len(depth)<=14*256
boot_size = len(boot)
boot=boot.ljust(256,b'\xff')+depth
shifts=Path('data/shifts.bin').read_bytes()
assert len(shifts)<=4096
boot=boot.ljust(4096,b'\xff')+shifts
rom = boot.ljust(8192,b'\xff')+prg[2:].ljust(24576,b'\0')
faces = Path('data/faces.bin').read_bytes()
assert len(faces)==5*128
for i in range(5):
    picture=rooms[i*6000:(i+1)*6000]+faces[i*128:(i+1)*128]
    rom += picture.ljust(8192,b'\xff')
hero = Path("data/hero.bin").read_bytes()
assert len(hero)==3584
hero+=Path('data/motion.bin').read_bytes()
assert len(hero)<=8192
rom += hero.ljust(8192,b"\xff")
story = Path("data/story.bin").read_bytes()
assert len(story) <= 4*8192
island = Path("data/island.bin").read_bytes()
assert len(island)==6000
ending = Path('data/ending.bin').read_bytes()
assert len(ending)==18000
rom += story.ljust(4*8192,b"\xff")+ending[12000:].ljust(8192,b'\xff')+island
# Each room leaves 2 KiB beyond its face sprites. Use three of these
# tails per sea picture, so the 128 KiB cartridge still has 16 banks.
rom=bytearray(rom.ljust(131072,b'\xff'))
for start,banks in [(0,(4,5,6)),(6000,(7,8,15))]:
    for i,bank in enumerate(banks):
        offset=bank*8192+6144
        assert rom[offset:offset+2048]==b'\xff'*2048
        chunk=ending[start+i*2048:start+min(6000,(i+1)*2048)]
        rom[offset:offset+len(chunk)]=chunk
Path('ocean.bin').write_bytes(rom.ljust(131072,b'\xff'))

# Each region has its own ceiling. Unused room in one bank cannot
# compensate for code or a table that grows past a different boundary.
regions = [
    ('Boot code', boot_size, 256),
    ('Foreground masks', len(depth), 14 * 256),
    ('Scenery changes', len(shifts), 4096),
    ('Resident program', len(prg) - 2, 3 * 8192),
    ('Walk and action poses', len(hero), 8192),
    ('Story', len(story), 4 * 8192),
]
print(f'{"ROM region":24} {"Used":>6} {"Limit":>6} {"Free":>6}')
for name, used, limit in regions:
    print(f'{name:24} {used:6} {limit:6} {limit - used:6}')
ram_gap = cursor_backup - (int(bss[1], 16) + 1)
print(f'RAM after BSS before cursor backup: {ram_gap} bytes')
