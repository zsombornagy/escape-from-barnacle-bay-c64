"""Compare the packaged story in the Python search and native C interpreter."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from tests import explore as model

ids = model.defines


def bits(*names: str) -> int:
    return sum(1 << ids[name] for name in names)


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.probe = Path(tmp.name) / "probe"
        subprocess.run(
            [
                os.environ.get("CC", "cc"),
                "-std=c99",
                "-O1",
                "-I.",
                "tests/engine_probe.c",
                "-o",
                cls.probe,
            ],
            check=True,
        )

    def compare(
        self, room, state=0, spot=None, verb=None, item=0, pc=0, seed=1, asked=()
    ):
        obj = model.spots.index(spot) if spot else 0
        action = ids[verb] if verb else 0
        args = [room, seed, pc, obj, action, item, *asked]
        args.extend([0] * (8 - len(args)))
        raw = bytes((state >> i) & 1 for i in range(ids["STATES"]))
        result = subprocess.run(
            [self.probe, *map(str, args)],
            input=model.story + raw,
            capture_output=True,
            check=True,
            timeout=3,
        )
        dest, won, visible, flags, *choices = result.stdout.decode().split()
        if not pc:
            column = action
            if item:
                column = ids["VERB_COUNT"] + item - model.first_item
                if verb == "USE":
                    column += len(model.items)
            pc = model.entry(obj * ids["STRIDE"] + column)
        expected = model.execute(room, state, pc)
        self.assertEqual(int(won), int(expected == model.WIN))
        if expected == model.WIN:
            return expected, []
        room, state, menu = expected
        replies = list(map(int, choices))
        if menu and model.decode(menu)[0] == model.OP_MENU:
            remaining = model.filtered_menu(menu, set(asked))
            if len(remaining) == 1:
                room, state, menu = model.execute(room, state, remaining[0])
            else:
                self.assertEqual(replies, remaining)
        if not menu:
            self.assertEqual(replies, [])
        self.assertEqual((int(dest), int(flags[::-1], 2)), (room, state))
        self.assertEqual(int(visible), model.visibility(state), "hotspot visibility")
        return (room, state, menu), replies

    def test_inventory_and_travel(self):
        (_, state, _), _ = self.compare(ids["BEACH"], 0, "TWIG", "PICK")
        self.assertTrue(state & bits("STICK"))
        self.compare(ids["BEACH"], bits("CORK"), "BOAT", "USE", ids["CORK"])
        (room, _, _), _ = self.compare(ids["BEACH"], state, "PORT", "WALK")
        self.assertEqual(room, ids["ISLAND"])
        self.compare(room, state, "MAP_DOCK", "WALK")

    def test_visibility_uses_inventory(self):
        for state in (
            bits("STICK", "BOTTLE", "ROD"),
            bits("NOTE", "F_crabGone", "F_unchained"),
            bits("F_cocoDown"),
            bits("F_cocoDown", "COCONUT"),
        ):
            self.compare(ids["BEACH"], state, "SEA", "EXAMINE")

    def test_detects_old_visibility_rule(self):
        # Deliberately substitute the story flag for the inventory bit.
        wrong = [
            (obj, model.bit("stick") if obj == model.spots.index("TWIG") else mask)
            for obj, mask in model.hidden
        ]
        with patch.object(model, "hidden", wrong), self.assertRaisesRegex(
            AssertionError, "hotspot visibility"
        ):
            self.compare(ids["BEACH"], bits("STICK"), "SEA", "EXAMINE")

    def test_question_filter_and_automatic_goodbye(self):
        (room, state, menu), options = self.compare(ids["WOODS"], 0, "HERMIT", "SPEAK")
        labels = [model.word(menu + 2 + 4 * i) for i in range(2)]
        (_, _, again), remaining = self.compare(
            room, state, pc=options[0], asked=labels[:1]
        )
        self.assertEqual(again, menu)
        self.assertEqual(remaining, options[1:])
        (_, _, end), _ = self.compare(room, state, pc=remaining[0], asked=labels)
        self.assertEqual(end, 0)

    def test_battle_pool_and_replies(self):
        (room, state, _), options = self.compare(
            ids["PUB"], bits("F_knowBattle"), "CAPTAIN", "SPEAK"
        )
        challenge = options[-2]
        for learned in (0, sum(model.known)):
            seen = set()
            for seed in range(1, 33):
                node, choices = self.compare(
                    room, state | learned, pc=challenge, seed=seed
                )
                self.assertEqual(model.decode(node[2])[0], model.OP_BOUT)
                self.assertEqual(len(set(choices)), 6 if learned else 3)
                seen.update(choices)
            self.assertEqual(seen, {pc for pc, _ in model.available(*node)})
            for pc in seen:
                self.compare(room, node[1], pc=pc)

    def test_victory_requires_equipment(self):
        ready = bits("F_plugged", "F_unchained", "OARS", "COMPASS")
        for missing in ("F_plugged", "F_unchained", "OARS", "COMPASS", None):
            state = ready if not missing else ready ^ bits(missing)
            node, _ = self.compare(ids["BEACH"], state, "BOAT", "USE")
            self.assertEqual(node == model.WIN, missing is None)
