# Selective Search

English | [简体中文](https://github.com/ChenjieXu/selective_search/blob/master/README_CN.md) · [Documentation](https://chenjiexu.github.io/selective_search/) · [Working example](https://chenjiexu.github.io/selective_search/#try-two-shapes)

[![GitHub release](https://img.shields.io/github/v/release/ChenjieXu/selective_search?include_prereleases)](https://github.com/ChenjieXu/selective_search/releases/)
[![PyPI](https://img.shields.io/pypi/v/selective_search)](https://pypi.org/project/selective-search/)
[![Conda](https://img.shields.io/conda/v/chenjiexu/selective_search)](https://anaconda.org/ChenjieXu/selective_search)

[![Tests](https://github.com/ChenjieXu/selective_search/actions/workflows/tests.yml/badge.svg)](https://github.com/ChenjieXu/selective_search/actions/workflows/tests.yml)

Generate candidate boxes from an RGB image without training a model. The algorithm starts with small [image segments](#Felzenszwalb) and [merges neighbouring regions](#Uijlings) by colour, texture, size and fill. Each box defines a crop. Classification and confidence scoring are separate steps.

The checkout identifies itself as `1.1.1.dev0`. The 1.1.0 packages on PyPI and the personal Conda channel predate these fixes.

## Installation

Run `python -m pip install .` from the checkout for the latest fixes. This source revision scores size and fill by pixel count and normalizes `rgI` chromaticity per pixel while preserving original intensity. Black pixels have zero chromaticity. Boxes and ranking can differ from the pinned revision below. Record the commit and dependency versions when comparing results.

Use a fresh Python 3.12 environment. This tested revision includes the region size fix for the `numpy.bool` error seen with PyPI 1.1.0 on recent NumPy and SciPy.

```sh
python -m pip install "https://github.com/ChenjieXu/selective_search/archive/2379e789b34e3b01e0dbe0d65020ef5c7a44c008.zip"
```

Use a separate environment for the pinned archive. Both the older archive and PyPI report `1.1.0`. Record the Git revision when reproducing a result. For a local Conda build, see the [release checklist](https://github.com/ChenjieXu/selective_search/blob/master/RELEASING.md#prepare).

## Quick Start

```python
import numpy as np
from selective_search import box_filter, selective_search

image = np.zeros((96, 144, 3), dtype=np.uint8)
image[16:72, 20:62] = [31, 94, 210]
boxes = selective_search(image, mode="single", random_sort=False)
print(box_filter(boxes, min_size=20, topN=8))
```

A box can span the whole image. Coordinates are `(left, top, right, bottom)` with exclusive right and bottom edges.

## Parameters

Start with `single` and inspect object coverage. Try `fast` for missed regions. Measure runtime and memory on a small batch before choosing `quality`. Each run uses one parameter combination and can return many boxes.

| Mode | Colour spaces | Similarity terms | Initial scales (k) | Runs |
| --- | --- | --- | --- | ---: |
| `single` | HSV | CTSF | 100 | 1 |
| `fast` | HSV, Lab | CTSF, TSF | 50, 100 | 8 |
| `quality` | HSV, Lab, I, rgI, H | CTSF, TSF, F, S | 50, 100, 150, 300 | 80 |

C compares colour, T compares texture, S favours smaller regions and F measures how tightly regions fill their bounding box. Larger k usually produces larger starting regions.

`random_sort=True` randomizes priorities, which affects which boxes survive a `topN` limit. Keep the default `random_sort=False` for reproducible comparisons. See [filters and custom strategies](https://chenjiexu.github.io/selective_search/guide/).

## References

\[1\] <a name="Uijlings"> [J. R. R. Uijlings et al., Selective Search for Object Recognition, IJCV, 2013](https://doi.org/10.1007/s11263-013-0620-5)<br>
\[2\] <a name="Felzenszwalb"> [Felzenszwalb, P. F. et al., Efficient Graph-based Image Segmentation, IJCV, 2004](https://doi.org/10.1023/B:VISI.0000022288.19776.77)<br>
\[3\] <a name='koen'> [Segmentation as Selective Search for Object Recognition](https://www.koen.me/research/selectivesearch/)<br>

[Contributing](https://github.com/ChenjieXu/selective_search/blob/master/CONTRIBUTING.md) · [Private reports](https://github.com/ChenjieXu/selective_search/blob/master/SECURITY.md) · [Releases](https://github.com/ChenjieXu/selective_search/blob/master/RELEASING.md)
