# 中文快速入门

Selective Search 从图片中找出一组候选区域，适合观察目标检测中的候选框生成过程。它返回坐标，类别和置信度需要另外的模型给出。

![两块色块以及筛选后排在前面的三个候选框](assets/proposals.svg)

## 用两个色块验证安装

建议在单独的 Python 3.12 环境中运行。下方地址固定到已验证的源码提交。PyPI 1.1.0 在新版 NumPy 与 SciPy 环境中可能出现 `numpy.bool` 类型错误，该提交已修复这个问题。

```sh
python -m pip install "https://github.com/ChenjieXu/selective_search/archive/2379e789b34e3b01e0dbe0d65020ef5c7a44c008.zip"
```

下面的脚本会生成一张 144 × 96 像素的 RGB 图，运行时无需下载图片或模型。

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

## 怎样读坐标

例如 `(81, 31, 127, 85)` 表示从左侧第 81 列、顶部第 31 行开始，宽 46 像素、高 54 像素。坐标从零开始，右侧和底部的终点不包含在区域内。NumPy 先写行再写列，对应的切片是 `image[31:85, 81:127]`。

整张图也可能成为一个候选框。同一个色块周围出现多个位置相近的框属于正常现象。不同版本依赖生成的数量和边界可能略有变化。

## 换成自己的图片

1. 用 `skimage.io.imread("scene.jpg")` 读取图片，确认形状为 `(高度, 宽度, 3)`，通道顺序为 RGB。
2. 用 `single` 跑一张小图。如果希望覆盖更多区域，再试 `fast` 或 `quality`。三种模式分别执行 1、8、80 组策略，耗时和内存占用可能明显增加。
3. `min_size` 同时约束宽和高，`max_ratio` 限制长边与短边的比值，`topN` 保留通过筛选的前 N 个框。在取第一个框之前，先检查列表是否为空。

与上方固定版本相比，当前源码在单组策略下直接执行，多组策略仍通过 Joblib 并行运行。区域大小与填充得分按像素数计算。`rgI` 逐像素计算红、绿分量占比，纯黑像素的占比均为零，亮度取原图灰度值。候选框和排序可能变化。

如果遇到浮点纹理警告，可先检查图像通道与结果，再比对 scikit-image 版本。[参数和排错](guide.md)中还列出了自定义策略和从源码运行测试的方法。

[原始示例](https://github.com/ChenjieXu/selective_search/tree/master/examples) · [问题反馈](https://github.com/ChenjieXu/selective_search/issues)
