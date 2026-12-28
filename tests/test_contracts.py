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


class LayoutTests(unittest.TestCase):
    def test_hotspots(self):
        from pipeline.world import index_spots

        world = read("world")
        self.assertEqual(len(index_spots(world)), 40)
        world["dock"]["EXTRA"] = world["dock"]["POLE"]
        with self.assertRaisesRegex(ValueError, "41 targets"):
            index_spots(world)
        del world["dock"]["EXTRA"]
        world["island"] = dict(reversed(world["island"].items()))
        with self.assertRaisesRegex(ValueError, "island order"):
            index_spots(world)

    def test_bss(self):
        from pipeline.pack import check_bss

        self.assertEqual(check_bss("BSS 006000 006DFF 000E00"), (3584, 0x6DFF))
        for segments in ("", "BSS 006000 006E00 000E01"):
            with self.assertRaisesRegex(ValueError, "BSS"):
                check_bss(segments)

    def test_bank_limits(self):
        import tempfile
        from pathlib import Path
        from pipeline.pack import pack

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            (root / "boot.bin").write_bytes(bytes(256))
            (root / "engine.prg").write_bytes(b"\x01\x08" + bytes(24576))
            for name, size in dict(
                rooms=30000,
                faces=640,
                depth=3584,
                shifts=4096,
                hero=3584,
                motion=4608,
                story=32768,
                ending=18000,
                island=6000,
            ).items():
                (root / "data" / (name + ".bin")).write_bytes(bytes(size))
            self.assertEqual(len(pack(root)[0]), 131072)
            for path in [
                root / "boot.bin",
                root / "engine.prg",
                *(root / "data").iterdir(),
            ]:
                original = path.read_bytes()
                path.write_bytes(original + b"x")
                with self.subTest(path=path.name), self.assertRaisesRegex(
                    ValueError, path.name
                ):
                    pack(root)
                path.write_bytes(original)
