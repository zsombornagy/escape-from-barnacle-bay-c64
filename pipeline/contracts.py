"""Fixed bytecode and panel layout shared by the compiler and generated C header."""

VERBS = "give pick use open look push close talk walk".split()
ITEMS = "stick coconut bottle cork note rod boot coin form sform biscuit key oars compass seaweed fork tin bones".split()
PEOPLE = "fennimore barnaby hardtack pruitt quibble molly parrot seagull sailor".split()
ROOMS = "beach dock tavern shop jungle island".split()
OPS = "stop say test set turn greet random enter menu return bout win music again cue".split()
FIRST_ITEM = 10
MAX_TARGETS = 40
MAX_REPLIES = 8
MAX_ITEMS = 18
STORY_SIZE = 4 * 8192


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def check_order(game: dict) -> None:
    for key, expected in (("verbs", VERBS), ("items", ITEMS), ("people", PEOPLE)):
        actual = game.get(key)
        require(
            actual == expected,
            f"content/game.json {key}: got {actual}, expected {expected}",
        )
    require(
        len(ITEMS) <= MAX_ITEMS, f"inventory: {len(ITEMS)} items, maximum {MAX_ITEMS}"
    )


def identifiers() -> dict[str, int]:
    result = dict(
        VERB_COUNT=len(VERBS),
        BUTTON=MAX_TARGETS,
        POCKET=50,
        MAX_REPLIES=MAX_REPLIES,
        FIRST_ITEM=FIRST_ITEM,
        ITEM_LIMIT=FIRST_ITEM + len(ITEMS),
        STILL=len(ROOMS),
    )
    aliases = dict(
        open="UNCORK",
        look="EXAMINE",
        push="SHOVE",
        talk="SPEAK",
        sform="SIGNED",
        tavern="PUB",
        jungle="WOODS",
    )
    for names, start in ((ROOMS, 0), (VERBS, 0), (ITEMS, FIRST_ITEM)):
        for value, name in enumerate(names, start):
            result[aliases.get(name, name.upper())] = value
    result.update({f"OP_{op.upper()}": i for i, op in enumerate(OPS)})
    return result
