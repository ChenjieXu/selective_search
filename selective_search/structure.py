from heapq import heapify, heappop, heappush
from itertools import count

import numpy as np
from scipy.ndimage import find_objects

from . import measure


class HierarchicalGrouping(object):
    def __init__(self, img, img_seg, sim_strategy):
        self.img = img
        self.sim_strategy = sim_strategy
        self.labels = np.unique(img_seg).tolist()
        # A merged ID can exceed the input dtype even for a tiny image.
        dtype = img_seg.dtype
        if self.labels and dtype.kind in 'iub':
            last_id = self.labels[-1] + len(self.labels) - 1
            if dtype.kind == 'b' or last_id > np.iinfo(dtype).max:
                dtype = np.int64 if last_id <= np.iinfo(np.int64).max else object
        self.img_seg = img_seg.astype(dtype, copy=True)

    def build_regions(self):
        self.regions = {}
        lbp_img = measure.generate_lbp_image(self.img)
        # find_objects treats zero as background. Compact sparse IDs first
        # so a large label cannot allocate an equally large table of slices.
        if not self.labels:
            return
        if (self.img_seg.dtype.kind in 'iu' and self.labels[0] == 0
                and self.labels[-1] == len(self.labels) - 1):
            indexed = self.img_seg + 1
        else:
            indexed = np.searchsorted(self.labels, self.img_seg) + 1
        slices = find_objects(indexed, max_label=len(self.labels))
        del indexed
        for label, bounds in zip(self.labels, slices):
            rows, cols = bounds
            box = (cols.start, rows.start, cols.stop, rows.stop)
            mask = self.img_seg[bounds] == label
            size = mask.sum()
            color_hist = measure.calculate_color_hist(mask, self.img[bounds])
            texture_hist = measure.calculate_texture_hist(mask, lbp_img[bounds])

            self.regions[label] = {
                'size': size,
                'box': box,
                'color_hist': color_hist,
                'texture_hist': texture_hist
            }

    def adjacent_pairs(self):
        # Only horizontal and vertical edges count. Keep the same insertion
        # order as a per-label boundary scan, including equal-score pairs.
        labels = self.img_seg
        pairs = set()
        for left, right in ((labels[:, :-1], labels[:, 1:]),
                            (labels[:-1], labels[1:])):
            different = left != right
            for i, j in zip(left[different].tolist(), right[different].tolist()):
                pairs.add((i, j) if i < j else (j, i))
        return sorted(pairs)

    def build_region_pairs(self, pairs=None):
        self.s = {}
        self._queue = []
        self._sequence = count()
        self._neighbors = {i: set() for i in self.labels}
        for i, j in self.adjacent_pairs() if pairs is None else pairs:
            self._add_pair(i, j)

    def _add_pair(self, i, j):
        pair = (i, j)
        score = measure.calculate_sim(self.regions[i], self.regions[j],
                                      self.img_seg.size, self.sim_strategy)
        self.s[pair] = score
        self._neighbors[i].add(j)
        self._neighbors[j].add(i)
        # Equal scores pick the last inserted pair, as in the stable sort.
        heappush(self._queue, (-score, -next(self._sequence), pair))

    def get_highest_similarity(self):
        if not self.s:
            raise ValueError("No remaining pairs")
        # IDs never repeat. Discard obsolete edges lazily, bounding the heap
        # even when many low-scoring edges are replaced by a single merge.
        if len(self._queue) > 2 * len(self.s):
            self._queue = [entry for entry in self._queue if entry[2] in self.s]
            heapify(self._queue)
        while self._queue[0][2] not in self.s:
            heappop(self._queue)
        return self._queue[0][2]

    def merge_region(self, i, j, *, update_mask=True):

        # generate a unique label and put in the label list
        new_label = self.labels[-1] + 1
        self.labels.append(new_label)

        # merge blobs and update blob set
        ri, rj = self.regions[i], self.regions[j]

        new_size = ri['size'] + rj['size']
        new_box = (min(ri['box'][0], rj['box'][0]),
                   min(ri['box'][1], rj['box'][1]),
                   max(ri['box'][2], rj['box'][2]),
                   max(ri['box'][3], rj['box'][3]))
        value = {
            'box': new_box,
            'size': new_size,
            'color_hist':
                (ri['color_hist'] * ri['size']
                 + rj['color_hist'] * rj['size']) / new_size,
            'texture_hist':
                (ri['texture_hist'] * ri['size']
                 + rj['texture_hist'] * rj['size']) / new_size,
        }

        self.regions[new_label] = value

        if update_mask:
            for label, region in ((i, ri), (j, rj)):
                x, y, right, bottom = region['box']
                crop = self.img_seg[y:bottom, x:right]
                crop[crop == label] = new_label

    def remove_similarities(self, i, j):
        self._merged_neighbors = self._neighbors[i] | self._neighbors[j]
        self._merged_neighbors.difference_update((i, j))
        for old in (i, j):
            for other in self._neighbors.pop(old):
                self._neighbors[other].remove(old)
                del self.s[min(old, other), max(old, other)]
            self.labels.remove(old)

    def calculate_similarity_for_new_region(self):
        i = self.labels[-1]
        self._neighbors[i] = set()
        for j in sorted(self._merged_neighbors):
            self._add_pair(j, i)

    def is_empty(self):
        return not self.s
