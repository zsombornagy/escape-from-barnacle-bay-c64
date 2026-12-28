"""Pack the sixteen 8 KiB Ocean banks and enforce the fixed RAM boundaries."""

import re
from pathlib import Path
from pipeline.contracts import STORY_SIZE, require

BANK = 8192
CURSOR = 0x6E00


def check_bss(segments: str) -> tuple[int, int]:
    match = re.search(r"^BSS +[0-9A-F]+ +([0-9A-F]+) +([0-9A-F]+)", segments, re.M)
    require(match is not None, "game.map: missing BSS end and size")
    end, size = (int(value, 16) for value in match.groups())
    require(
        end < CURSOR, f"game.map BSS ends at ${end:04X}, expected below ${CURSOR:04X}"
    )
    return size, end


def check_size(name: str, used: int, limit: int, exact: bool = False) -> None:
    expected = "exactly" if exact else "at most"
    require(
        used == limit if exact else 0 < used <= limit,
        f"{name}: {used} bytes, expected {expected} {limit}",
    )


def pack(root: Path) -> tuple[bytes, list[tuple[str, int, int]]]:
    regions = []

    def load(name: str, limit: int, region: str = "") -> bytes:
        data = (root / name).read_bytes()
        if name == "engine.prg":
            require(
                data[:2] == b"\x01\x08",
                f"{name}: load address {data[:2].hex()}, expected 0108",
            )
            data = data[2:]
        check_size(name, len(data), limit, exact=not region)
        if region:
            regions.append((region, len(data), limit))
        return data

    boot = load("boot.bin", 256, "Boot code")
    depth = load("data/depth.bin", 14 * 256, "Foreground masks")
    shifts = load("data/shifts.bin", 4096, "Scenery changes")
    program = load("engine.prg", 3 * BANK, "Resident program")
    rooms = load("data/rooms.bin", 5 * 6000)
    faces = load("data/faces.bin", 5 * 128)
    hero = load("data/hero.bin", 3584) + (root / "data/motion.bin").read_bytes()
    check_size("hero.bin + motion.bin", len(hero), BANK)
    regions.append(("Walk and action poses", len(hero), BANK))
    story = load("data/story.bin", STORY_SIZE, "Story")
    ending = load("data/ending.bin", 18000)
    island = load("data/island.bin", 6000)

    rom = bytearray(b"\xff" * (16 * BANK))

    def place(bank: int, data: bytes, offset: int = 0) -> None:
        start = bank * BANK + offset
        rom[start : start + len(data)] = data

    place(0, boot)
    place(0, depth, 256)
    place(0, shifts, 4096)
    place(1, program.ljust(3 * BANK, b"\0"))
    for i in range(5):
        place(4 + i, rooms[i * 6000 : (i + 1) * 6000])
        place(4 + i, faces[i * 128 : (i + 1) * 128], 6000)
    place(9, hero)
    place(10, story)
    place(14, ending[12000:])
    place(15, island)
    # A room and its two face sprites end before the last 2 KiB.
    for start, banks in [(0, (4, 5, 6)), (6000, (7, 8, 15))]:
        for i, bank in enumerate(banks):
            tail = bank * BANK + 6144
            require(
                rom[tail : tail + 2048] == b"\xff" * 2048,
                f"ending.bin: bank {bank} tail already occupied",
            )
            place(
                bank, ending[start + i * 2048 : start + min(6000, (i + 1) * 2048)], 6144
            )
    check_size("ocean.bin", len(rom), 16 * BANK, exact=True)
    return bytes(rom), regions


def main() -> None:
    size, end = check_bss(Path("game.map").read_text())
    rom, regions = pack(Path("."))
    Path("ocean.bin").write_bytes(rom)
    print(f'{"ROM region":24} {"Used":>6} {"Limit":>6} {"Free":>6}')
    for name, used, limit in regions:
        print(f"{name:24} {used:6} {limit:6} {limit-used:6}")
    print(f"BSS: {size} bytes through ${end:04X}")
    print(f"RAM after BSS before cursor backup: {CURSOR-end-1} bytes")


if __name__ == "__main__":
    main()
