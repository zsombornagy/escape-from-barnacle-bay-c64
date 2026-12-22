"""Pack a 128 KiB Ocean cartridge. Banks 1-3 hold the resident program."""
from pathlib import Path
boot = Path('boot.bin').read_bytes()
prg = Path('engine.prg').read_bytes()
rooms = Path('data/rooms.bin').read_bytes()
assert len(boot)<=8192 and prg[:2]==b'\x01\x08' and len(prg)-2<=24576
assert len(rooms)==5*6000
rom = boot.ljust(8192,b'\xff')+prg[2:].ljust(24576,b'\0')
for offset in range(0,len(rooms),6000):
    rom += rooms[offset:offset+6000].ljust(8192,b'\xff')
hero = Path("data/hero.bin").read_bytes()
assert len(hero)==3584
rom += hero.ljust(8192,b"\xff")
story = Path("data/story.bin").read_bytes()
assert len(story) <= 5*8192
island = Path("data/island.bin").read_bytes()
assert len(island)==6000
rom += story.ljust(5*8192,b"\xff")+island
Path('ocean.bin').write_bytes(rom.ljust(131072,b'\xff'))
