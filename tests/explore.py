"""Explore gameplay decisions in the actual Ocean ROM and reverse-search for softlocks."""

import sys
from pipeline import world
from pathlib import Path
from functools import lru_cache
from collections import deque, Counter
from itertools import combinations


def read_story(path: Path) -> bytes:
    rom = path.read_bytes()
    assert rom[:16] == b"C64 CARTRIDGE   " and rom[23] == 5
    banks = [rom[i + 16 : i + 8208] for i in range(64, len(rom), 8208)]
    return b"".join(banks[10:14])


# Only the CLI selects an alternate beach cartridge.
cartridge = (
    Path(sys.argv[1])
    if __name__ == "__main__" and len(sys.argv) > 1
    else Path("barnacle.crt")
)
story = read_story(cartridge)
defines = {
    line.split()[1]: int(line.split()[2])
    for line in Path("data/story.h").read_text().splitlines()
    if line.startswith("#define") and line.split()[2].isdigit()
}
OP_STOP = defines["OP_STOP"]
OP_SAY = defines["OP_SAY"]
OP_TEST = defines["OP_TEST"]
OP_SET = defines["OP_SET"]
OP_TURN = defines["OP_TURN"]
OP_GREET = defines["OP_GREET"]
OP_RANDOM = defines["OP_RANDOM"]
OP_ENTER = defines["OP_ENTER"]
OP_MENU = defines["OP_MENU"]
OP_RETURN = defines["OP_RETURN"]
OP_BOUT = defines["OP_BOUT"]
OP_WIN = defines["OP_WIN"]
OP_MUSIC = defines["OP_MUSIC"]
OP_AGAIN = defines["OP_AGAIN"]
OP_CUE = defines["OP_CUE"]
first_item = defines["FIRST_ITEM"]
verb_count = defines["VERB_COUNT"]


def bit(name):
    return 1 << defines["F_" + name]


items = range(first_item, defines["ITEM_LIMIT"])
dictionary = story[defines["DICTIONARY"] : defines["DICTIONARY"] + 256]
spots = list(world.spots)
rooms = [[spots.index(name) for name in world.world[r]] for r in world.rooms]
exits = {i for i, spot in enumerate(world.spots.values()) if spot["primary"] == "GO"}
island = defines["ISLAND"]
end = len(spots)
game = world.read("game")
give = defines["GIVE"]
walk = defines["WALK"]
mask = sum(1 << i for i in items)
known = [bit("know_c" + str(i)) for i in (1, 2, 3)]


def word(p):
    return story[p] + 256 * story[p + 1]


def entry(code):
    return word(code * 2)


def lines(at, start):
    # Same wrapping as engine/text.inc.c. Every option must fit and be clickable.
    if story[at] < 32:
        at += 1
    text = "".join(
        chr(c) if c < 128 else dictionary[2 * c - 256 : 2 * c - 254].decode("ascii")
        for c in story[at : story.index(0, at)]
    )
    assert text and len(text) < 255
    pos, n = start, 1
    for part in text.split(" "):
        assert len(part) <= 39 - start
        if pos + len(part) > 39:
            n += 1
            pos = start
        pos += len(part) + 1
    return n


@lru_cache(None)
def decode(pc: int) -> tuple[int, tuple[int, ...]]:
    op = story[pc]
    p = pc + 1
    if op in (OP_STOP, OP_WIN):
        return op, ()
    if op == OP_SAY:
        assert story[p] < len(game["people"]) and lines(word(p + 1), 1) <= 7
        return op, (p + 3,)
    if op == OP_TEST:
        return op, (1 << story[p], word(p + 1), word(p + 3))
    if op == OP_SET:
        return op, (1 << story[p], story[p + 1], p + 2)
    if op == OP_AGAIN:
        p += 3  # question ID and previous answer pointer precede counter
    if op in (OP_TURN, OP_GREET, OP_RANDOM, OP_AGAIN):
        assert (op == OP_AGAIN or story[p] < game["people"].index("sailor")) and story[
            p + 1
        ] < defines["SEEN"]
        n = story[p + 2]
        for j in range(n):
            assert lines(word(p + 3 + j * 2), 1) <= 7
        return op, (p + 3 + 2 * n,)
    if op in (OP_ENTER, OP_MUSIC, OP_CUE):
        return op, (story[p], p + 1)
    if op == OP_RETURN:
        return op, (entry(defines["MENUS"] + story[p]),)
    assert op in (OP_MENU, OP_BOUT), (pc, op)
    n = defines["BATTLE_SIZE"] if op == OP_BOUT else story[p]
    heights = [lines(word(p + 1 + 4 * i), 2) for i in range(n)]
    if op == OP_BOUT:
        for three in combinations(heights[3:], 3):
            assert sum(heights[:3]) + sum(three) <= 9
    else:
        assert n <= defines["MAX_REPLIES"] and sum(heights) <= 9
    return op, tuple(word(p + 3 + 4 * i) for i in range(n))


# Ignore text-only differences (rotating greetings, random quips, music).
# Their full line lists are still validated for fit above.
def execute(room: int, state: int, pc: int) -> tuple[int, int, int]:
    for _ in range(128):
        op, args = decode(pc)
        if op == OP_STOP:
            return room, state, 0
        if op == OP_WIN:
            return WIN
        if op in (OP_MENU, OP_BOUT):
            return room, state, pc
        if op == OP_TEST:
            pc = args[2 if args[0] & state else 1]
        elif op == OP_SET:
            b, v, pc = args
            state = state | b if v else state & ~b
        elif op == OP_ENTER:
            room, pc = args
        else:
            pc = args[-1]
    raise RuntimeError(f"non-yielding script at {pc}")


@lru_cache(None)
def actions(room, bag, visible):
    active = [i for i in items if bag & (1 << i)]
    # Both halves of the form row point to a single item.
    forms = sum(i in active for i in (defines["FORM"], defines["SIGNED"]))
    assert forms <= 1 and len(active) + forms <= len(items)
    # Compile identical outcomes only once for this inventory and room.
    calls = Counter()
    if room == island:
        return tuple((entry(obj * defines["STRIDE"] + walk), 1) for obj in rooms[room])
    for obj in [*rooms[room], *(end + i - first_item for i in active)]:
        if obj < end and not (visible >> obj) & 1:
            continue
        base = obj * defines["STRIDE"]
        for v in range(verb_count):
            if obj >= end and v == give:
                continue  # Give selects an item
            if obj < end and v == walk and obj not in exits:
                continue
            calls[entry(base + v)] += 1
        for i in active:
            if obj == end + i - first_item:
                continue  # Use alone counted above, Give deselects
            for v in (verb_count, verb_count + len(items)):
                calls[entry(base + v + i - first_item)] += 1
    return tuple(calls.items())


def filtered_menu(menu: int, asked: set[int]) -> list[int]:
    """Exact label filtering for probes. Search omits the per-visit history."""
    op, branches = decode(menu)
    if op != OP_MENU:
        raise ValueError(f"{menu}: expected a conversation")
    return [
        branch
        for i, branch in enumerate(branches)
        if word(menu + 2 + 4 * i) not in asked
    ]


def available(room, s, menu):
    if menu:
        op, choices = decode(menu)
        # Each of the six decoys can occur in the shuffled set of three.
        # All have the same loss path, and learned replies always appear.
        return [
            (p, 1)
            for i, p in enumerate(choices)
            if op == OP_MENU or i >= 3 or s & known[i]
        ]
    return actions(room, s & mask, visibility(s))


def visibility(s: int) -> int:
    visible = (1 << end) - 1
    for obj, b in hidden:
        if s & b:
            visible &= ~(1 << obj)
    if not s & bit("cocoDown"):
        visible &= ~(1 << spots.index("NUT"))
    return visible


hidden = [
    (spots.index(name), bit(flag))
    for name, flag in (("LOCK", "unchained"), ("CRAB", "crabGone"), ("NUT", "crabGone"))
]
hidden.extend(
    (spots.index(name), 1 << defines[item])
    for name, item in [
        ("GLASS", "BOTTLE"),
        ("TWIG", "STICK"),
        ("NUT", "COCONUT"),
        ("POLE", "ROD"),
    ]
)
hidden.append((spots.index("GLASS"), 1 << defines["NOTE"]))
WIN = (-1, 0, 0)


def search() -> None:
    start = execute(defines["BEACH"], 0, entry(defines["INTRO"]))
    states = [WIN, start]
    ids = {WIN: 0, start: 1}
    reverse = [[], []]
    parents = [None, None]
    tests = 0
    for i, node in enumerate(states):
        if not i:
            continue
        room, s, menu = node
        destinations = set()
        for pc, n in available(*node):
            tests += n
            dest = execute(room, s, pc)
            if dest == node or dest in destinations:
                continue
            destinations.add(dest)
            if dest not in ids:
                ids[dest] = len(states)
                states.append(dest)
                reverse.append([])
                parents.append((i, pc))
            reverse[ids[dest]].append(i)
    can_win = {0}
    queue = deque([0])
    while queue:
        for predecessor in reverse[queue.popleft()]:
            if predecessor not in can_win:
                queue.append(predecessor)
                can_win.add(predecessor)
    print(f"{tests:,} actions and replies across {len(states)-1:,} reachable states")
    dead = set(range(len(states))) - can_win
    if dead:
        i = min(dead)
        path = []
        while parents[i]:
            i, pc = parents[i]
            path.append(pc)
        raise SystemExit(
            f"{len(dead)} dead ends. First failing script path: {path[::-1]}"
        )
    assert reverse[0] and any(s & bit("won") for _, s, _ in states)
    print("Every reachable decision state can reach the ending.")


if __name__ == "__main__":
    search()
