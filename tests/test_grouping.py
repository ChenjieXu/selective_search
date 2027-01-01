import unittest
from unittest.mock import patch

import numpy as np
from skimage.feature import local_binary_pattern

from selective_search import core, measure, selective_search
from selective_search.structure import HierarchicalGrouping
from selective_search.util import load_strategy


class GroupingTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.image = rng.integers(0, 256, (12, 16, 3), dtype=np.uint8)
        self.labels = np.arange(12).reshape(3, 4).repeat(4, 0).repeat(4, 1)

    def test_sparse_disjoint_regions_match_full_masks(self):
        labels = self.labels.copy()
        labels[labels == 10] = 0
        labels[labels == 8] = 2**32
        labels[labels == 3] = -1
        for image in (self.image, self.image[..., 0]):
            lbp = measure.generate_lbp_image(image)
            g = HierarchicalGrouping(image, labels, 'CTSF')
            g.build_regions()
            for label, region in g.regions.items():
                mask = labels == label
                y, x = np.nonzero(mask)
                self.assertEqual(region['size'], len(x))
                self.assertEqual(region['box'], (x.min(), y.min(), x.max() + 1, y.max() + 1))
                np.testing.assert_array_equal(region['color_hist'], measure.calculate_color_hist(mask, image))
                np.testing.assert_array_equal(region['texture_hist'], measure.calculate_texture_hist(mask, lbp))

    def test_texture_codes_fit_in_one_byte_without_changing_bins(self):
        reference = np.stack([local_binary_pattern(layer, 8, 1)
                              for layer in np.moveaxis(self.image, -1, 0)], axis=-1)
        codes = measure.generate_lbp_image(self.image)
        np.testing.assert_array_equal(codes, reference)
        self.assertEqual(codes.nbytes, self.image.size)
        for label in np.unique(self.labels):
            mask = self.labels == label
            np.testing.assert_array_equal(measure.calculate_texture_hist(mask, reference),
                                          measure.calculate_texture_hist(mask, codes))

    def test_local_masks_do_not_visit_the_whole_image_for_each_region(self):
        g = HierarchicalGrouping(self.image, self.labels, 'CTSF')
        with patch.object(measure, 'calculate_color_hist', wraps=measure.calculate_color_hist) as hist:
            g.build_regions()
        self.assertEqual(sum(c.args[0].size for c in hist.call_args_list), self.labels.size)

    def test_merged_labels_fit_even_when_input_is_uint8(self):
        labels = np.array([[0, 255]], dtype=np.uint8)
        g = HierarchicalGrouping(self.image[:1, :2], labels, 'S')
        g.build_regions()
        g.merge_region(0, 255)
        np.testing.assert_array_equal(g.img_seg, [[256, 256]])
        np.testing.assert_array_equal(labels, [[0, 255]])

    def test_worker_count_does_not_change_proposal_order(self):
        from joblib import parallel_backend

        image = self.image.repeat(6, 0).repeat(6, 1)
        serial = selective_search(image, 'fast', n_jobs=1)
        with parallel_backend('threading'):
            self.assertEqual(serial, selective_search(image, 'fast', n_jobs=2))

    def test_reuse_segmentation_preserves_order_and_random_priorities(self):
        mode = {'colors': ['HSV', 'I'], 'ks': [20, 50], 'sims': ['S', 'CTSF', 'F', 'S']}
        original = self.labels.copy()
        with patch.object(core, 'oversegmentation', return_value=self.labels) as segment:
            runs = [core.selective_search_one(self.image, *s) for s in load_strategy(mode)]
            boxes = [b for batch, _ in runs for b in batch]
            priorities = [p for _, batch in runs for p in batch]
            # Repeated weights also exercise tied priorities across strategies.
            weights = [(i % 7 + 1) / 8 for i in range(len(priorities))]
            weighted = [(p * w, b) for p, w, b in zip(priorities, weights, boxes)]
            segment.reset_mock()
            self.assertEqual(selective_search(self.image, mode, n_jobs=1), list(dict.fromkeys(boxes)))
            self.assertEqual(segment.call_count, 4)
            with patch.object(core, 'random', side_effect=weights) as draw:
                actual = selective_search(self.image, mode, True, n_jobs=1)
            self.assertEqual(draw.call_count, len(weights))
            self.assertEqual(actual, list(dict.fromkeys(b for _, b in sorted(weighted))))
            np.testing.assert_array_equal(self.labels, original)
