"""Malformed editable inputs must fail before producing a playable cartridge."""

import unittest
from pipeline.story import compile_story, check_menu, check_sequence, rows
from pipeline.world import read


class StoryTests(unittest.TestCase):
    def setUp(self):
        self.game, self.actions, self.scripts, self.items = map(
            read, ("game", "actions", "scripts", "items")
        )

    def reject(self, pattern):
        with self.assertRaisesRegex(ValueError, pattern):
            compile_story(self.game, self.actions, self.scripts, self.items)

    def test_incompatible_order(self):
        for key in ("verbs", "items", "people"):
            self.game[key].reverse()
            self.reject(key)
            self.game[key].reverse()

    def test_single_greeting(self):
        greeting = next(
            op for script in self.scripts.values() for op in script if op[0] == "greet"
        )
        greeting[3] = greeting[3][:1]
        self.reject("greet.*2..255")

    def test_counter_alias(self):
        turns = [
            op for script in self.scripts.values() for op in script if op[0] == "turn"
        ]
        other = next(op for op in turns if len(op[3]) != len(turns[0][3]))
        other[2] = turns[0][2]
        self.reject("counter")

    def test_sequence_limits(self):
        check_sequence({}, "greet", "hi", ["a"] * 2)
        check_sequence({}, "turn", "x", ["a"] * 255)
        with self.assertRaisesRegex(ValueError, "256"):
            check_sequence({}, "turn", "x", ["a"] * 256)

    def test_menu_limits(self):
        choices = [[str(i), "branch"] for i in range(65)]
        for battle, limit in [(True, 64), (False, 8)]:
            check_menu("fixture", choices[:limit], battle)
            with self.assertRaisesRegex(ValueError, "choices"):
                check_menu("fixture", choices[: limit + 1], battle)
        choices[0][0] = "a " * 25
        check_menu("fixture", choices[:8], False)
        choices[1][0] = "b " * 25
        with self.assertRaisesRegex(ValueError, "10 menu rows"):
            check_menu("fixture", choices[:8], False)

    def test_text_limits(self):
        self.assertEqual(rows("a" * 38, 1), 1)
        self.assertEqual(rows("a " * 127, 1), 7)
        for text in ("a" * 39, "a " * 127 + "b", " ".join(["a" * 20] * 8)):
            with self.assertRaises(ValueError):
                rows(text, 1)

    def test_operands_and_references(self):
        name = self.game["intro"]
        for instruction, pattern in [
            (["music", 256], "expected 0"),
            (["set", "flag:won", 2], "boolean"),
            (["enter", "ocean"], "unknown room"),
            (["return", "sailor"], "missing conversation"),
            (["test", "has:key", name, name], "cyclic"),
            (["test", "has:key", "missing", name], "missing script"),
        ]:
            self.scripts[name] = [instruction]
            self.reject(pattern)

    def test_inventory_columns(self):
        self.items["stick"]["label"] = "123456789"
        self.reject("stick.*1..8")
