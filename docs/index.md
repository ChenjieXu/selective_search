# Selective Search

<p class="hero-copy">Generate candidate regions in an RGB image, filter the boxes and crop pixels with NumPy. This Python package runs without model weights.</p>

[Run the example](#try-two-shapes){ .md-button .md-button--primary }
[中文快速入门](zh.md){ .md-button }

![Two rectangles on a light background and the first three proposed regions, including the whole image](assets/proposals.svg)

A proposal describes a **region**. A large box can cover the entire image, and several boxes may overlap the same object. Use a separate classifier if you need names or confidence scores.

## Install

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

To build locally, follow the [source instructions](guide.md#work-from-source).

Upgrading from 1.1.0 resolves the `numpy.bool` region-size failure seen on recent NumPy and SciPy. Review [changes to the scores and ordering](guide.md#compare-versions) when reproducing old runs.

## Try two shapes

Run this complete script in a Python file. It creates a 144 × 96 pixel image in memory. No image download is needed.

```python
import numpy as np
from selective_search import box_filter, selective_search

image = np.full((96, 144, 3), [238, 243, 251], dtype=np.uint8)
image[16:72, 20:62] = [31, 94, 210]
image[34:82, 84:124] = [243, 142, 42]

boxes = selective_search(image, mode="single", random_sort=False)
proposals = box_filter(boxes, min_size=20, max_ratio=2, topN=8)
print(proposals)

x1, y1, x2, y2 = proposals[0]
crop = image[y1:y2, x1:x2]
assert crop.shape[:2] == (y2 - y1, x2 - x1)
```

On the repository version, the first three filtered proposals in the test run were `(0, 0, 144, 96)`, `(81, 31, 127, 85)` and `(17, 13, 65, 75)`. The diagram shows these three. Counts and boundaries can change across library versions.

**Check your crop.** The second tuple covers 46 × 54 pixels. Read a box as `(left, top, right, bottom)`, with the right and bottom edges excluded. NumPy takes rows before columns, so crop with `image[31:85, 81:127]`. For arbitrary images, check that `proposals` is nonempty before selecting a box.

[Watch the regions merge](https://chenjiexu.github.io/selective_search/merges.html) · [Choose a mode and filter boxes](guide.md) · [Open the notebook](https://github.com/ChenjieXu/selective_search/blob/master/examples/basic_example.ipynb) · [Report an issue](https://github.com/ChenjieXu/selective_search/issues)
