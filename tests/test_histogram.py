import unittest

import numpy as np

from selective_search import selective_search
from selective_search.measure import calculate_color_hist


class HistogramTests(unittest.TestCase):
    def test_same_hue_at_two_brightness_levels(self):
        # HSV hues differ by one float64 step on NumPy 2.6.
        image = np.full((32, 32, 3), 215, dtype=np.uint8)
        image[1:21, 1:21] = [92, 89, 29]
        image[1:21, 1:11] = [137, 134, 74]
        self.assertIn((0, 0, 32, 32), selective_search(image))

    def test_near_constant_channel_keeps_all_samples(self):
        for dtype in (np.float32, np.float64):
            low = dtype(0.25)
            layer = np.array([[low, np.nextafter(low, dtype(1))]])
            histogram = calculate_color_hist(np.ones_like(layer, bool), layer)
            self.assertEqual(histogram.shape, (25,))
            self.assertAlmostEqual(histogram.sum(), 1.)
            self.assertTrue(np.isfinite(histogram).all())

    def test_normal_ranges_and_invalid_pixels_are_unchanged(self):
        mask = np.ones((1, 3), dtype=bool)
        for values in ([0., .1, 1.], [.5, .5, .5], [.5, .5, .5 + 1e-8]):
            expected = np.histogram(values, 25)[0] / 3
            np.testing.assert_array_equal(calculate_color_hist(mask, np.array([values])), expected)
        for value in (np.inf, np.nan):
            with self.assertRaises(ValueError):
                calculate_color_hist(mask, np.array([[0., .5, value]]))
