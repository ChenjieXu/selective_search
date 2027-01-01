from copy import copy
from itertools import groupby
from random import random
from typing import Union

from joblib import Parallel, delayed, effective_n_jobs

from .structure import HierarchicalGrouping
from .util import load_strategy, oversegmentation, switch_color_space


def selective_search_one(img, color_space, k, sim_strategy):
    '''
    Selective Search using single diversification strategy
    Parameters
    ----------
        im_orig : ndarray
            Original image
        color_space : string
            Colour Spaces
        k : int
            Threshold parameter for starting regions
        sim_stategy : string
            Combinations of similarity measures

    Returns
    -------
        boxes : list
            Bounding boxes of the regions
        priority: list
            Small priority number indicates higher position in the hierarchy
    '''

    return _search_scale(img, color_space, k, [sim_strategy])[0]


def _search_scale(img, color_space, k, strategies):
    image = switch_color_space(img, color_space)
    labels = oversegmentation(image, k)
    initial = HierarchicalGrouping(image, labels, strategies[0])
    initial.build_regions()
    pairs = initial.adjacent_pairs()
    results = []
    for strategy in strategies:
        # Each hierarchy adds regions without mutating its parents. Keep
        # the initial features and label image shared, but isolate merges.
        grouping = copy(initial)
        grouping.labels = initial.labels.copy()
        grouping.regions = initial.regions.copy()
        grouping.sim_strategy = strategy
        grouping.build_region_pairs(pairs)
        while not grouping.is_empty():
            i, j = grouping.get_highest_similarity()
            grouping.merge_region(i, j, update_mask=False)
            grouping.remove_similarities(i, j)
            grouping.calculate_similarity_for_new_region()
        boxes = list(dict.fromkeys(r['box'] for r in reversed(grouping.regions.values())))
        results.append((boxes, list(range(1, len(boxes) + 1))))
    return results


def selective_search(img, mode: Union[str, dict] = 'single', random_sort=False, *, n_jobs=-1):
    """Generate ordered proposals. Set n_jobs=1 to run multi-scale searches serially."""
    # Group adjacent strategies only, preserving custom order and repeats.
    batches = [(color, k, [s for _, _, s in group])
               for (color, k), group in groupby(load_strategy(mode), key=lambda t: t[:2])]
    # Do not start more worker processes than independent segmentations.
    workers = min(len(batches), effective_n_jobs(n_jobs))
    if workers <= 1:
        vault = [_search_scale(img, *batch) for batch in batches]
    else:
        vault = Parallel(n_jobs=workers)(
            delayed(_search_scale)(img, *batch) for batch in batches
        )

    boxes, priorities = [], []
    for batch_results in vault:
        if batch_results is None:
            raise RuntimeError("Selective search strategy returned no result")
        for proposals, ranks in batch_results:
            boxes.extend(proposals)
            if random_sort:
                priorities.extend(ranks)

    if random_sort:
        # Do pseudo random sorting as in paper
        rand_list = [random() for i in range(len(priorities))]
        priorities = [p * r for p, r in zip(priorities, rand_list)]
        boxes = [b for _, b in sorted(zip(priorities, boxes))]

    # drop duplicates by maintaining order
    boxes = list(dict.fromkeys(boxes))

    return boxes


def box_filter(boxes, min_size=20, max_ratio=None, topN=None):
    proposal = []

    for box in boxes:
        # Calculate width and height of the box
        w, h = box[2] - box[0], box[3] - box[1]

        # Filter for size
        if w < min_size or h < min_size:
            continue

        # Filter for box ratio
        if max_ratio:
            if w / h > max_ratio or h / w > max_ratio:
                continue

        proposal.append(box)

    if topN:
        if topN <= len(proposal):
            return proposal[:topN]
        else:
            return proposal
    else:
        return proposal
