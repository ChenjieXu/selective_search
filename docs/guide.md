# Modes and filtering

## From an image file

Read an ordinary RGB image into a three-channel array. Choose an image you can share when preparing a bug report.

```python
from skimage import io
from selective_search import box_filter, selective_search

image = io.imread("scene.jpg")
if image.ndim != 3 or image.shape[2] != 3:
    raise ValueError("Use an RGB image with three channels")
raw = selective_search(image, mode="single", random_sort=False)
kept = box_filter(raw, min_size=20, max_ratio=3, topN=80)
print(len(raw), len(kept))
```

The code expects an array of shape `(height, width, 3)`. Convert grayscale or transparent images to RGB before processing. If your image loader returns BGR, reorder the channels first.

## Choose a strategy

| Mode | Colour spaces | Scales | Similarity combinations | Runs |
| --- | --- | --- | --- | ---: |
| `single` | HSV | 100 | CTSF | 1 |
| `fast` | HSV, Lab | 50, 100 | CTSF, TSF | 8 |
| `quality` | HSV, Lab, I, rgI, H | 50, 100, 150, 300 | CTSF, TSF, F, S | 80 |

Start with `single` and inspect coverage. Try `fast` if important objects are missing. Measure memory and runtime on a small batch before switching to `quality`. These counts describe combinations of parameters. They do not predict the number of boxes. Version 1.2.0 computes initial segments and region features once for each colour and scale pair. The 8 fast combinations use 4 segmentations, and the 80 quality combinations use 20. Each combination keeps its own hierarchy. Regions still use their own histogram ranges.

## Control memory on large images

Use `selective_search(image, mode="fast", n_jobs=1)` to process one scale at a time. Increase to `n_jobs=2` if two simultaneous segmentations fit. The default `-1` uses Joblib's available workers, capped at the number of independent groups. Single mode always runs directly. Limiting workers does not shrink the working memory of an individual segmentation. If the image itself is too large, resize before searching and scale the coordinates back to the original dimensions. Resizing can change the regions.

## Inspect a merge

[Step through a two-shape example](https://chenjiexu.github.io/selective_search/merges.html). The dark lines show the current pixel boundaries. The green rectangle encloses the latest merge. The score combines four similarity terms and is not a class probability. To generate the same standalone file from a checkout after installation, run `python examples/merges.py` and open `merges.html`.

## Compare versions

Compared with 1.1.0, version 1.2.0 uses image area in pixels for size and fill. In `rgI`, each pixel contributes its red and green shares of total intensity (both zero for black) and the grayscale value of the original RGB pixel. Expect some changes to proposals and ordering.

Each letter selects a contribution to the merge score. **C** compares colour histograms, **T** compares texture, **S** favours smaller regions and **F** considers how tightly two regions fit in a bounding box. A custom strategy is the Cartesian product of three lists.

```python
strategy = {"colors": ["HSV"], "ks": [50, 100], "sims": ["CTSF"]}
boxes = selective_search(image, mode=strategy, random_sort=False)
```

See [strategy definitions](https://github.com/ChenjieXu/selective_search/blob/master/selective_search/util.py) and [similarity measures](https://github.com/ChenjieXu/selective_search/blob/master/selective_search/measure.py).

## Filter and rank

| Parameter | Behaviour |
| --- | --- |
| `min_size=20` | Both width and height must be at least 20 pixels. |
| `max_ratio=None` | With a positive limit, a box must satisfy both width ÷ height and height ÷ width. Use a value of at least 1. |
| `topN=None` | A positive limit keeps the first N boxes that pass. Zero disables the limit. |
| `random_sort=False` | The default keeps the ordered proposals and removes exact duplicates. Turning it on can change which boxes survive a limit. |

For a 40 × 20 box, a ratio limit of 2 passes and 1.5 rejects. A limit on the number of boxes cannot reduce the cost of generating the original proposals.

## Troubleshooting

- **Empty list.** Inspect `len(raw)`, reduce `min_size` and temporarily remove `max_ratio`. A small input can be smaller than the size threshold.
- **Many overlapping boxes.** Different boundaries around the same region are expected. Duplicate removal only removes identical tuples.
- **Texture warning.** scikit-image may warn about local binary patterns on floating-point data after colour conversion. Check the actual results on your inputs and record dependency versions before comparing runs.
- **Invalid mode.** Use the lowercase names above. A custom dictionary needs all three keys.

## Work from source

```sh
git clone https://github.com/ChenjieXu/selective_search.git
cd selective_search
python -m pip install .
python -m unittest discover -s tests -v
```

[Source examples](https://github.com/ChenjieXu/selective_search/tree/master/examples) · [Region grouping](https://github.com/ChenjieXu/selective_search/blob/master/selective_search/structure.py) · [Proposal filtering](https://github.com/ChenjieXu/selective_search/blob/master/selective_search/core.py)
