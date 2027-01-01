# Selective Search

English | [简体中文](https://github.com/ChenjieXu/selective_search/blob/master/README_CN.md) · [Documentation](https://chenjiexu.github.io/selective_search/) · [Working example](https://chenjiexu.github.io/selective_search/#try-two-shapes)

[![GitHub release](https://img.shields.io/github/v/release/ChenjieXu/selective_search?include_prereleases)](https://github.com/ChenjieXu/selective_search/releases/)
[![PyPI](https://img.shields.io/pypi/v/selective_search)](https://pypi.org/project/selective-search/)
[![Conda](https://img.shields.io/conda/v/chenjiexu/selective_search)](https://anaconda.org/ChenjieXu/selective_search)

[![Tests](https://github.com/ChenjieXu/selective_search/actions/workflows/tests.yml/badge.svg)](https://github.com/ChenjieXu/selective_search/actions/workflows/tests.yml)

Generate candidate boxes from an RGB image without training a model. The algorithm starts with small [image segments](#Felzenszwalb) and [merges neighbouring regions](#Uijlings) by colour, texture, size and fill. Each box defines a crop. Classification and confidence scoring are separate steps.

[Step through the merges](https://chenjiexu.github.io/selective_search/merges.html) or run `python examples/merges.py` after installing from a checkout to create an offline `merges.html`.

## Install 1.2.0

Install 1.2.0 from GitHub using either method below.

**pip** · Run this in a clean Python 3.12 environment. pip verifies the wheel’s SHA-256.

```sh
python -m pip install "https://github.com/ChenjieXu/selective_search/releases/download/v1.2.0/selective_search-1.2.0-py3-none-any.whl#sha256=28282315f981996e6027c6b670548f5913ce39ebe11a1e6120f0262dbf0b8571"
```

**Conda** · Download [selective_search-1.2.0-py_0.conda](https://github.com/ChenjieXu/selective_search/releases/download/v1.2.0/selective_search-1.2.0-py_0.conda). In the download directory, prepare the dependencies for the local package.

```sh
conda create -n proposals -c conda-forge python=3.12 pip joblib numpy scikit-image scipy
conda activate proposals
python -m pip hash selective_search-1.2.0-py_0.conda
```

Continue only if the SHA-256 is `212025ef7fe6f0d03f9062d0c5fcb8cc4451fa18b7e1c71466cb9a2625f344ec`.

```sh
conda install --offline ./selective_search-1.2.0-py_0.conda
```

**Verify** · Both methods should report no broken requirements and print `1.2.0`.

```sh
python -m pip check
python -I -c "from importlib.metadata import version; import selective_search; print(version('selective-search'))"
```

To install from source, run `python -m pip install .` in the 1.2.0 checkout.

### Upgrading from 1.1.0

Version 1.2.0 fixes the `numpy.bool` region-size error, scores size and fill by pixel count, handles near-constant hues and normalizes `rgI` per pixel. Black pixels have zero chromaticity. Boxes and ordering can change. For older results, record the exact commit and dependencies. The [historical source archive](https://github.com/ChenjieXu/selective_search/commit/2379e789b34e3b01e0dbe0d65020ef5c7a44c008) and the PyPI wheel both report 1.1.0 but differ in code.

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

Start with `single` and inspect object coverage. Try `fast` for missed regions. Measure runtime and memory on a small batch before choosing `quality`. For large inputs, `selective_search(image, mode="fast", n_jobs=1)` runs one segmentation at a time. The default `-1` uses available workers, capped at the number of independent colour and scale pairs. Similarity runs reuse the same initial segmentation and features.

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
