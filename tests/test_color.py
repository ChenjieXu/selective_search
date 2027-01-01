import unittest

import numpy as np
from skimage.color import rgb2gray

from selective_search.structure import HierarchicalGrouping
from selective_search.util import switch_color_space


class ColorTests(unittest.TestCase):
    def test_normalization_is_per_pixel_and_black_is_finite(self):
        image = np.array([[[0, 0, 0], [10, 20, 70]],
                          [[0, 0, 0], [60, 30, 10]]], dtype=np.uint8)
        original = image.copy()
        with np.errstate(divide='raise', invalid='raise'):
            rgb = switch_color_space(image, 'rgb')
            rgi = switch_color_space(image, 'rgI')
        np.testing.assert_allclose(rgb[:, 0], 0)
        np.testing.assert_allclose(rgb[:, 1], [[.1, .2, .7], [.6, .3, .1]])
        np.testing.assert_allclose(rgi[..., :2], rgb[..., :2])
        np.testing.assert_allclose(rgi[..., 2], rgb2gray(original))
        np.testing.assert_array_equal(image, original)

    def test_merge_scores_use_pixel_area_for_every_color_space(self):
        segments = np.array([[0, 0, 1], [0, 2, 2]])
        for shape in [(2, 3), (2, 3, 3)]:
            with self.subTest(shape=shape):
                grouping = HierarchicalGrouping(np.zeros(shape, dtype=np.uint8),
                                                segments, 'SF')
                grouping.build_regions()
                grouping.build_region_pairs()
                # Four pixels inside a six-pixel bounding box.
                self.assertAlmostEqual(grouping.s[(0, 1)], (1 - 4/6) + (1 - 2/6))
                grouping.merge_region(0, 1)
                grouping.remove_similarities(0, 1)
                grouping.calculate_similarity_for_new_region()
                self.assertAlmostEqual(grouping.s[(2, 3)], 1)

    def test_unknown_color_reports_the_bad_value(self):
        with self.assertRaisesRegex(ValueError, 'XYZ'):
            switch_color_space(np.zeros((2, 2, 3)), 'XYZ')

    def test_single_strategy_does_not_start_workers(self):
        from unittest.mock import patch

        from selective_search import selective_search

        image = np.zeros((24, 24, 3), dtype=np.uint8)
        with patch('selective_search.core.Parallel') as parallel:
            boxes = selective_search(image)
            parallel.assert_not_called()
        self.assertEqual(boxes, [(0, 0, 24, 24)])
