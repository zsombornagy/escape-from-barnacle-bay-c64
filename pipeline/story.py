"""Assemble the adventure in content/ into data/story.bin and C constants."""

import json
from collections import Counter
from pathlib import Path
from pipeline.world import rooms, targets as hotspots, read
from pipeline.contracts import (
    FIRST_ITEM,
    OPS as ops,
    check_order,
    identifiers,
    MAX_REPLIES,
    STORY_SIZE,
    require,
)


# Only the menu has a nine-row limit. Keep the spoken lines intact.
battle_labels = {
    "Well, I once peeled forty onions without crying!": "I peeled 40 onions without crying!",
    "That's nothing. You should see my soufflé.": "You should see my soufflé.",
}

ARITY = dict(
    say=2,
    test=3,
    set=2,
    turn=3,
    greet=3,
    random=3,
    enter=1,
    menu=1,
    **{"return": 1},
    bout=2,
    win=0,
    music=1,
    again=2,
    cue=1,
)


def rows(line: str, start: int) -> int:
    line = line.replace("é", "e")
    require(
        line.isascii() and line.isprintable() and 0 < len(line) < 255,
        f"scripts.json: expected 1..254 printable characters, got {len(line)} in {line!r}",
    )
    column = start
    height = 1
    for part in line.split(" "):
        require(
            len(part) <= 39 - start,
            f"scripts.json: word {part!r} exceeds {39-start} columns",
        )
        if column + len(part) > 39:
            height += 1
            column = start
        column += len(part) + 1
    require(
        start != 1 or height <= 7,
        f"scripts.json: speech takes {height} rows, maximum 7: {line!r}",
    )
    return height


def check_sequence(shared: dict, kind: str, key, lines: list) -> None:
    require(
        isinstance(lines, list),
        f"scripts.json {kind} {key}: expected a list of lines, got {lines!r}",
    )
    minimum = 2 if kind == "greet" else 1
    require(
        minimum <= len(lines) <= 255,
        f"scripts.json {kind} {key}: {len(lines)} lines, expected {minimum}..255",
    )
    # Random selection never reads or advances seen[].
    if kind != "random":
        require(
            isinstance(key, (str, tuple)) and bool(key),
            f"scripts.json {kind}: missing counter key {key!r}",
        )
        shape = (kind, len(lines))
        previous = shared.setdefault(key, shape)
        require(
            previous == shape,
            f"scripts.json counter {key}: got {shape}, expected {previous}",
        )


def check_menu(source: str, choices: list, battle: bool) -> None:
    low, high = (6, 64) if battle else (2, MAX_REPLIES)
    require(
        low <= len(choices) <= high,
        f"{source}: {len(choices)} choices, expected {low}..{high}",
    )
    require(
        all(
            isinstance(pair, list)
            and len(pair) == 2
            and all(isinstance(v, str) for v in pair)
            for pair in choices
        ),
        f"{source}: expected label and script pairs, got {choices!r}",
    )
    labels = [label for label, _ in choices]
    if not battle:
        normalized = {label.replace("é", "e").upper() for label in labels}
        require(
            len(normalized) == len(labels), f"{source}: duplicate reply labels {labels}"
        )
    if battle:
        labels = [battle_labels.get(label, label) for label in labels]
    heights = [rows(label, 2) for label in labels]
    if battle:
        heights = heights[:3] + sorted(heights[3:], reverse=True)[:3]
    require(sum(heights) <= 9, f"{source}: {sum(heights)} menu rows, maximum 9")


def action_table(
    game: dict, actions: dict, scripts: dict
) -> tuple[list[str | None], int]:
    people, items = game["people"], game["items"]
    targets = hotspots + ["item/" + item for item in items]
    commands = game["verbs"] + [
        v + " " + item for v in ("give", "use") for item in items
    ]
    entries = []
    require(
        set(targets) == actions.keys(),
        f"actions.json: mismatched targets {set(targets)^actions.keys()}",
    )
    require(
        set(game["conversations"]) <= set(people),
        "game.json: unknown conversation owner",
    )
    for name in targets:
        row = actions[name]
        extra = row.keys() - set(commands) - {"give *", "use *"}
        require(not extra, f"actions.json {name}: unknown commands {extra}")
        for cmd in commands:
            # Only item combinations can fall back to a wildcard.
            key = cmd if cmd in row or " " not in cmd else cmd.split()[0] + " *"
            require(
                key in row and row[key] in scripts,
                f"actions.json {name} {key}: expected script, got {row.get(key)!r}",
            )
            entries.append(row[key])
    for person, name in game["conversations"].items():
        require(name in scripts, f"game.json {person}: missing conversation {name!r}")
    require(
        game["intro"] in scripts, f"game.json intro: unknown script {game['intro']}"
    )
    entries.append(game["intro"])
    entries.extend(game["conversations"].get(p) for p in people)
    return entries, len(commands)


def build_dictionary(scripts: dict) -> tuple[dict[str, int], bytes]:
    # A token in $80..$ff expands to two literal ASCII characters. Keep the
    # dictionary in the story itself so the ROM checker reads the same bytes.
    def strings(value):
        if isinstance(value, str):
            yield value.replace("é", "e").upper()
        if isinstance(value, list):
            for part in value:
                yield from strings(part)

    pairs = Counter()
    for line in sorted(set(strings(list(scripts.values())))):
        for i in range(len(line) - 1):
            pairs[line[i : i + 2]] += 1
    tokens = {pair: 128 + i for i, (pair, _) in enumerate(pairs.most_common(128))}
    pair_list = list(tokens)
    for pair in pair_list:
        require(pair.isascii(), f"scripts.json: non-ASCII pair {pair!r}")
    dictionary = "".join(pair_list).encode("ascii")
    require(
        len(dictionary) == 256,
        f"scripts.json: dictionary needs 128 pairs, got {len(tokens)}",
    )
    return tokens, dictionary


def compile_story(
    game: dict, actions: dict, scripts: dict, inventory: dict
) -> tuple[bytes, dict]:
    check_order(game)
    people, items = game["people"], game["items"]
    cues = [
        "boat budges",
        "tavern",
        "shop",
        "jungle",
        "barnaby jigs",
        "dock",
        "stamp",
        "fog",
        "ship looms",
        "supper",
    ]
    entries, stride = action_table(game, actions, scripts)
    intro = len(entries) - 1 - len(people)
    require(
        set(game["cards"]) == {"END_TAIL"}, "game.json: expected only END_TAIL in cards"
    )
    tail = game["cards"]["END_TAIL"]
    require(
        tail.isascii() and tail.isprintable() and 0 < len(tail) <= 24,
        f"game.json END_TAIL: expected 1..24 printable characters, got {tail!r}",
    )
    for person in people:
        require(
            person in game["cast"] and game["cast"][person].get("name", "").strip(),
            f"game.json: missing cast name for {person}",
        )
        for field in ("name", "stranger"):
            label = game["cast"][person].get(field, "")
            require(
                len(label) <= 39
                and label.isascii()
                and (not label or label.isprintable()),
                f"game.json {person} {field}: expected at most 39 printable characters, got {label!r}",
            )
    rom = bytearray(len(entries) * 2)

    tokens, dictionary = build_dictionary(scripts)
    pair_list = list(tokens)
    dictionary_at = len(rom)
    rom.extend(dictionary)
    strangers = {
        name: game["cast"][name]["name"].split()[-1]
        for name in people
        if "stranger" in game["cast"][name]
    }
    require(
        set(strangers) <= set(people[1:6]),
        f"game.json: stranger mask outside bits 0..4: {strangers}",
    )
    flags, counters, questions, pool, offsets = {}, {}, {}, {}, {}

    def word(n: int) -> bytes:
        return n.to_bytes(2, "little")

    def store(data: bytes | bytearray) -> bytes:
        data = bytes(data)
        if data not in pool:
            require(
                len(rom) + len(data) <= STORY_SIZE,
                f"story.bin: {len(rom)+len(data)} bytes, maximum {STORY_SIZE}",
            )
            pool[data] = len(rom)
            rom.extend(data)
        return word(pool[data])

    def text(line: str) -> bytes:
        line = line.replace("é", "e")
        rows(line, 1)
        # Match the web speech hook before uppercasing loses case distinctions.
        mask = sum(
            1 << (people.index(name) - 1)
            for name, last in strangers.items()
            if last in line
        )
        encoded = bytearray([mask]) if mask else bytearray()
        line = line.upper()
        i = 0
        while i < len(line):
            token = tokens.get(line[i : i + 2])
            encoded.append(token if token else ord(line[i]))
            i += 2 if token else 1
        decoded = "".join(
            pair_list[c - 128] if c >= 128 else chr(c) for c in encoded[bool(mask) :]
        )
        require(decoded == line, f"scripts.json: token round trip failed for {line!r}")
        return store(bytes(encoded) + b"\0")

    def slot(name: str) -> int:
        kind, _, key = name.partition(":")
        if kind == "has":
            require(key in items, f"scripts.json: unknown item {name}")
            return FIRST_ITEM + items.index(key)
        require(
            kind == "flag"
            and key
            and key.replace("-", "_").isascii()
            and key.replace("-", "_").isidentifier(),
            f"scripts.json: invalid flag {name}",
        )
        require(
            key in flags or FIRST_ITEM + len(items) + len(flags) < 256,
            f"scripts.json {name}: state index exceeds 255",
        )
        return flags.setdefault(key, FIRST_ITEM + len(items) + len(flags))

    shared = {}

    def sequence(key, lines, kind="again"):
        check_sequence(shared, kind, key, lines)
        idx = counters.setdefault(key, len(counters))
        require(idx < 256, f"scripts.json {key}: counter index {idx} exceeds 255")
        return bytes([idx, len(lines)]) + b"".join(map(text, lines))

    battle_sizes = set()
    visiting = set()

    def assemble(name: str) -> bytes:
        require(name in scripts, f"scripts.json: missing script {name!r}")
        require(name not in visiting, f"scripts.json: cyclic branch to {name}")
        if name in offsets:
            return offsets[name]
        visiting.add(name)
        code = bytearray()
        script = scripts[name]
        for i, instruction in enumerate(script):
            require(
                isinstance(instruction, list)
                and instruction
                and isinstance(instruction[0], str),
                f"scripts.json {name}[{i}]: expected instruction, got {instruction!r}",
            )
            op, *args = instruction
            source = f"scripts.json {name}[{i}] {op}"
            require(
                op in ARITY
                and (len(args) == ARITY[op] or (op == "again" and len(args) == 3)),
                f"{source}: unknown operation or wrong operands {args}",
            )
            if op in ("test", "return", "win", "menu", "bout"):
                require(
                    i == len(script) - 1,
                    f"{source}: unreachable instructions after branch",
                )
            if op in ("say", "again", "greet", "random", "turn", "return"):
                require(args[0] in people, f"{source}: unknown speaker {args[0]}")
            code.append(ops.index(op))
            if op == "say":
                who, line = args
                code.append(people.index(who))
                code.extend(text(line))
            elif op == "test":
                key, no, yes = args
                code.append(slot(key))
                code.extend(assemble(no) + assemble(yes))
            elif op == "set":
                key, value = args
                require(
                    type(value) is bool,
                    f"{source} {key}: expected boolean, got {value!r}",
                )
                code.extend([slot(key), int(value)])
            elif op in ("turn", "random", "greet"):
                who, key, lines = args
                require(who != "sailor", f"{source}: sailor has no animated sequence")
                require(
                    key is None or isinstance(key, str),
                    f"{source}: invalid sequence key {key!r}",
                )
                code.append(people.index(who))
                code.extend(sequence(key, lines, op))
            elif op == "again":
                who, label, *override = args
                # Remember the first answer, since it can change later in the story.
                require(
                    i + 1 < len(script) and script[i + 1][:2] == ["say", who],
                    f"{source}: expected say by {who}",
                )
                line = script[i + 1][2]
                require(
                    (who, label) in questions or len(questions) < 256,
                    f"{source}: question index exceeds 255",
                )
                key = (who, label)
                code.extend(
                    [people.index(who), questions.setdefault(key, len(questions))]
                )
                code.extend(text(line))
                lines = override[0] if override else game["cast"][who]["again"]
                code.extend(sequence(key if override else "again/" + who, lines))
            elif op in ("menu", "bout"):
                choices = args[-1]
                check_menu(source, choices, op == "bout")
                if op == "bout":
                    require(
                        type(args[0]) is int and 0 <= args[0] < 3,
                        f"{source}: round {args[0]} outside 0..2",
                    )
                    battle_sizes.add(len(choices))
                code.append(len(choices) if op == "menu" else args[0])
                for label, branch in choices:
                    if op == "bout":
                        label = battle_labels.get(label, label)
                    code.extend(text(label) + assemble(branch))
            elif op == "enter":
                require(args[0] in rooms, f"{source}: unknown room {args[0]}")
                code.append(rooms.index(args[0]))
            elif op == "return":
                require(
                    game["conversations"].get(args[0]) in scripts,
                    f"{source}: missing conversation {args[0]}",
                )
                code.append(people.index(args[0]))
            elif op == "cue":
                require(args[0] in cues, f"{source}: unknown cue {args[0]}")
                code.append(cues.index(args[0]))
            elif op == "music":
                require(
                    type(args[0]) is int and args[0] in (0, 1),
                    f"{source}: expected 0 or 1, got {args[0]}",
                )
                code.append(args[0])
        code.append(ops.index("stop"))
        visiting.remove(name)
        offsets[name] = store(code)
        return offsets[name]

    for i, name in enumerate(entries):
        if name:
            rom[2 * i : 2 * i + 2] = assemble(name)
    require(
        scripts.keys() == offsets.keys(),
        f"scripts.json: unreachable {scripts.keys()-offsets.keys()}",
    )

    require(
        len(rom) <= STORY_SIZE, f"story.bin: {len(rom)} bytes, maximum {STORY_SIZE}"
    )
    require(
        len(battle_sizes) == 1,
        f"scripts.json: expected one common battle size, got {battle_sizes}",
    )
    (battle_size,) = battle_sizes
    require(
        len({k.replace("-", "_") for k in flags}) == len(flags),
        "scripts.json: flag identifiers collide after normalization",
    )
    constants = dict(
        BATTLE_SIZE=battle_size,
        DICTIONARY=dictionary_at,
        ITEM_COUNT=len(items),
        STRIDE=stride,
        INTRO=intro,
        MENUS=intro + 1,
        SEEN=len(counters),
        STATES=FIRST_ITEM + len(items) + len(flags),
        QUESTIONS=len(questions),
    )
    constants.update({"F_" + k.replace("-", "_"): v for k, v in flags.items()})
    constants.update(identifiers())
    constants.update(
        {"CUE_" + cue.upper().replace(" ", "_"): i for i, cue in enumerate(cues)}
    )
    constants.update({k: json.dumps(v) for k, v in game["cards"].items()})
    require(
        set(items) == inventory.keys(),
        f"items.json: mismatched IDs {set(items)^inventory.keys()}",
    )
    for key, obj in inventory.items():
        limit = 18 if key in ("form", "sform") else 8
        label = obj["label"]
        require(
            label.isascii() and label.isprintable() and 0 < len(label) <= limit,
            f"items.json {key}: expected 1..{limit} printable characters, got {label!r}",
        )
    constants["ITEM_LABELS"] = ",".join(
        json.dumps(inventory[k]["label"]) for k in items
    )
    constants["STRANGERS"] = ",".join(
        json.dumps(game["cast"][p].get("stranger", "")) for p in people
    )
    constants["CAST_NAMES"] = ",".join(
        json.dumps(game["cast"][p]["name"]) for p in people
    )
    return bytes(rom), constants


def main() -> None:
    rom, constants = compile_story(*map(read, ("game", "actions", "scripts", "items")))
    print(len(rom), "script bytes,", constants["SEEN"], "sequences")
    Path("data/story.h").write_text(
        "/* Generated by story.py */\n"
        + "".join(f"#define {k} {v}\n" for k, v in constants.items())
    )
    Path("data/story.bin").write_bytes(rom)


if __name__ == "__main__":
    main()
