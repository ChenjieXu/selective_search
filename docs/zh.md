# 中文快速入门

Selective Search 从图片中找出一组候选区域，适合观察目标检测中的候选框生成过程。它返回坐标，类别和置信度需要另外的模型给出。

![两块色块以及筛选后排在前面的三个候选框](assets/proposals.svg)

## 用两个色块验证安装

从 GitHub 安装 1.2.0，以下两种方式任选一种。

**pip** 在独立的 Python 3.12 环境中运行以下命令。pip 会自动校验 wheel 的 SHA-256。

```sh
python -m pip install "https://github.com/ChenjieXu/selective_search/releases/download/v1.2.0/selective_search-1.2.0-py3-none-any.whl#sha256=28282315f981996e6027c6b670548f5913ce39ebe11a1e6120f0262dbf0b8571"
```

**Conda** 下载 [selective_search-1.2.0-py_0.conda](https://github.com/ChenjieXu/selective_search/releases/download/v1.2.0/selective_search-1.2.0-py_0.conda)，在下载目录运行以下命令。本地包需要先装好依赖。

```sh
conda create -n proposals -c conda-forge python=3.12 pip joblib numpy scikit-image scipy
conda activate proposals
python -m pip hash selective_search-1.2.0-py_0.conda
```

仅当输出的 SHA-256 为 `212025ef7fe6f0d03f9062d0c5fcb8cc4451fa18b7e1c71466cb9a2625f344ec` 时才继续。

```sh
conda install --offline ./selective_search-1.2.0-py_0.conda
```

**验证安装** 两种方式都应通过依赖检查并输出 `1.2.0`。

```sh
python -m pip check
python -I -c "from importlib.metadata import version; import selective_search; print(version('selective-search'))"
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

## 大图和内存

1.2.0 会在同一个颜色空间和尺度下复用初始分割和特征。fast 的 8 个组合需要 4 次分割，quality 的 80 个组合需要 20 次。大图先用 `selective_search(image, mode="fast", n_jobs=1)` 串行处理，内存允许时再试 `n_jobs=2`。默认 `-1` 使用 Joblib 可用的工作进程，数量最多与独立分组数相同。single 始终直接运行。减少进程数无法降低单次分割的内存需求，缩图后记得按原尺寸换算坐标。缩放可能改变候选区域。

## 观察每一步合并

[打开交互演示](https://chenjiexu.github.io/selective_search/merges.html)，拖动滑块查看区域数量、合并分数和新框坐标。深色线表示当前区域边界，绿色框表示最新合并区域的外接框。安装源码后可在仓库根目录运行 `python examples/merges.py`，生成离线文件 `merges.html`。

## 从 1.1.0 升级

旧包在新版 NumPy 与 SciPy 环境中可能出现 `numpy.bool` 类型错误。1.2.0 已修复这个问题。区域大小与填充得分按像素数计算。`rgI` 逐像素计算红、绿分量占比，纯黑像素的占比均为零，亮度取原图灰度值。候选框和排序可能变化。

如果遇到浮点纹理警告，可先检查图像通道与结果，再比对 scikit-image 版本。[参数和排错](guide.md)中还列出了自定义策略和从源码运行测试的方法。

[原始示例](https://github.com/ChenjieXu/selective_search/tree/master/examples) · [问题反馈](https://github.com/ChenjieXu/selective_search/issues)
