import unittest

import numpy as np
from skimage.segmentation import find_boundaries

from selective_search import measure
from selective_search.structure import HierarchicalGrouping


class AdjacencyTests(unittest.TestCase):
    def test_each_merge_matches_boundary_scan_including_ties(self):
        rng = np.random.default_rng(42)
        for labels in [np.array([[0, 3], [7, 9]]), np.zeros((1, 4), int),
                       np.arange(6).reshape(6, 1), rng.integers(0, 12, (15, 12))]:
            image = rng.integers(0, 256, (*labels.shape, 3), dtype=np.uint8)
            for strategy in ('S', 'CTSF'):
                g = HierarchicalGrouping(image, labels, strategy)
                g.build_regions()
                g.build_region_pairs()
                expected = {}
                while True:
                    for i in g.labels:
                        edge = find_boundaries(g.img_seg == i, mode='outer')
                        for j in np.unique(g.img_seg[edge]).tolist():
                            if i < j:
                                expected[i, j] = measure.calculate_sim(
                                    g.regions[i], g.regions[j], labels.size, strategy)
                    self.assertEqual(list(g.s.items()), list(expected.items()))
                    if not expected:
                        break
                    a, b = sorted(expected, key=expected.__getitem__)[-1]
                    self.assertEqual(g.get_highest_similarity(), (a, b))
                    expected = {pair: score for pair, score in expected.items()
                                if a not in pair and b not in pair}
                    g.merge_region(a, b)
                    g.remove_similarities(a, b)
                    g.calculate_similarity_for_new_region()
