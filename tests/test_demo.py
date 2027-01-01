import runpy
import unittest
from pathlib import Path

from selective_search import selective_search


class DemoTests(unittest.TestCase):
    def test_walkthrough_follows_the_single_strategy(self):
        script = Path(__file__).resolve().parents[1] / 'examples' / 'merges.py'
        demo = runpy.run_path(str(script))
        image = demo['scene']()
        steps, proposals = demo['trace'](image)
        self.assertEqual(proposals, selective_search(image))
        self.assertEqual(steps[-1]['box'], (0, 0, image.shape[1], image.shape[0]))
        self.assertEqual([s['regions'] for s in steps], list(range(len(steps), 0, -1)))
        self.assertTrue(all(0 <= s['score'] <= 4.000001 for s in steps[1:]))
        self.assertIn('<svg', demo['render'](steps))
