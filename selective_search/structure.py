import numpy as np
from scipy.ndimage import find_objects

from . import measure


class HierarchicalGrouping(object):
    def __init__(self, img, img_seg, sim_strategy):
        self.img = img
        self.sim_strategy = sim_strategy
        self.img_seg = img_seg.copy()
        self.labels = np.unique(self.img_seg).tolist()

    def build_regions(self):
        self.regions = {}
        lbp_img = measure.generate_lbp_image(self.img)
        for label in self.labels:
            mask = self.img_seg == label
            size = mask.sum()
            region_slice = find_objects(mask, max_label=1)[0]
            box = tuple([region_slice[i].start for i in (1, 0)] +
                        [region_slice[i].stop for i in (1, 0)])

            color_hist = measure.calculate_color_hist(mask, self.img)
            texture_hist = measure.calculate_texture_hist(mask, lbp_img)

            self.regions[label] = {
                'size': size,
                'box': box,
                'color_hist': color_hist,
                'texture_hist': texture_hist
            }

    def build_region_pairs(self):
        self.s = {}
        # Only horizontal and vertical edges count. Keep the same insertion
        # order as a per-label boundary scan, including equal-score pairs.
        labels = self.img_seg
        pairs = set()
        for left, right in ((labels[:, :-1], labels[:, 1:]),
                            (labels[:-1], labels[1:])):
            different = left != right
            for i, j in zip(left[different].tolist(), right[different].tolist()):
                pairs.add((i, j) if i < j else (j, i))
        for i, j in sorted(pairs):
            self.s[i, j] = measure.calculate_sim(
                self.regions[i], self.regions[j], labels.size, self.sim_strategy)

    def get_highest_similarity(self):
        # The former stable sort picked the last pair on ties.
        return max(reversed(self.s), key=self.s.__getitem__)

    def merge_region(self, i, j):

        # generate a unique label and put in the label list
        new_label = max(self.labels) + 1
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

        # update segmentation mask
        self.img_seg[self.img_seg == i] = new_label
        self.img_seg[self.img_seg == j] = new_label

    def remove_similarities(self, i, j):

        # Merging cannot introduce a boundary with any other region.
        # Collect both neighborhoods as we discard the incident edges.
        self._merged_neighbors = set()
        for pair in list(self.s):
            if i in pair or j in pair:
                self._merged_neighbors.update(pair)
                del self.s[pair]
        self._merged_neighbors.difference_update((i, j))

        # remove old labels in label list
        self.labels.remove(i)
        self.labels.remove(j)

    def calculate_similarity_for_new_region(self):
        i = max(self.labels)
        for j in sorted(self._merged_neighbors):
            # i is larger than j, so use (j,i) instead
            self.s[(j, i)] = measure.calculate_sim(self.regions[i],
                                                   self.regions[j],
                                                   self.img_seg.size,
                                                   self.sim_strategy)

    def is_empty(self):
        return not self.s
