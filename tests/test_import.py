"""Regression tests for the optional importer, with no web checkout or Node required."""
import contextlib
import copy
import io
from pathlib import Path
import runpy
import unittest

tool = runpy.run_path(str(Path(__file__).resolve().parents[1]/'tools/import-web.py'))


class ImportTest(unittest.TestCase):
    def setUp(self):
        self.base = tool['read'](tool['CONTENT'])
        self.local = copy.deepcopy(self.base)
        self.new = copy.deepcopy(self.base)

    def merge(self, *keep):
        with contextlib.redirect_stdout(io.StringIO()):
            return tool['merge'](self.base, self.local, self.new, set(keep))

    def test_round_trip(self):
        self.assertEqual(self.merge(), self.base)

    def test_renumbering_and_local_edits(self):
        ref = self.new['game']['intro']
        self.new['scripts']['other'] = self.new['scripts'].pop(ref)
        self.new['game']['intro'] = 'other'
        self.local['scripts'][ref][0][2] = 'Local opening'
        self.local['items']['fork']['label'] = 'bent'
        self.new['game']['cards']['END_TAIL'] = 'New ending'
        result = self.merge()
        self.assertEqual(tool['expand'](result)['intro'][0][2], 'Local opening')
        self.assertEqual(result['items']['fork']['label'], 'bent')
        self.assertEqual(result['game']['cards']['END_TAIL'], 'New ending')

    def test_conflict_inside_a_branch(self):
        key = 'dock/water: use rod'
        for data, line in ((self.local,'Local catch'), (self.new,'Incoming catch')):
            root = data['actions']['dock/water']['use rod']
            first = data['scripts'][root][0][2]
            data['scripts'][first][0][2] = line
        with self.assertRaisesRegex(SystemExit, key):
            self.merge()
        result = self.merge(key)
        self.assertEqual(tool['expand'](result)[key],tool['expand'](self.local)[key])

    def test_unknown_override(self):
        with self.assertRaisesRegex(SystemExit, '--keep'):
            self.merge('typo')


if __name__ == '__main__':
    unittest.main()
