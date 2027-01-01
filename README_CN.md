# Selective Search

简体中文 | [English](https://github.com/ChenjieXu/selective_search/blob/master/README.md) · [中文手册](https://chenjiexu.github.io/selective_search/zh/) · [参数与筛选](https://chenjiexu.github.io/selective_search/guide/)

[![GitHub release](https://img.shields.io/github/v/release/ChenjieXu/selective_search?include_prereleases)](https://github.com/ChenjieXu/selective_search/releases/)
[![PyPI](https://img.shields.io/pypi/v/selective_search)](https://pypi.org/project/selective-search/)
[![Conda](https://img.shields.io/conda/v/chenjiexu/selective_search)](https://anaconda.org/ChenjieXu/selective_search)

[![Tests](https://github.com/ChenjieXu/selective_search/actions/workflows/tests.yml/badge.svg)](https://github.com/ChenjieXu/selective_search/actions/workflows/tests.yml)

从一张 RGB 图片中生成候选框，无需训练模型。算法先将图像分成小区域，再依据颜色、纹理、大小和空间填充程度合并相邻区域。每个候选框都可以直接用于 NumPy 裁剪。算法不预测类别或置信度。相关方法见[选择性搜索论文](#Uijlings)和[图像分割论文](#Felzenszwalb)。

[逐步查看区域合并](https://chenjiexu.github.io/selective_search/merges.html)。从源码安装后也可以在仓库根目录运行 `python examples/merges.py`，生成可离线查看的 `merges.html`。

## 安装 1.2.0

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

从源码安装时，在 1.2.0 仓库根目录运行 `python -m pip install .`。

### 从 1.1.0 升级

1.2.0 修复了 `numpy.bool` 区域大小错误，按像素数计算大小和填充相似度，处理极窄色相范围，逐像素归一化 `rgI` 色度，纯黑像素的色度为零。候选框和排序可能变化。复现实验时请记录具体提交和依赖版本。[历史源码](https://github.com/ChenjieXu/selective_search/commit/2379e789b34e3b01e0dbe0d65020ef5c7a44c008) 与 PyPI 旧包均显示 1.1.0，两者的代码有差异。

## 快速上手

```python
import numpy as np
from selective_search import box_filter, selective_search

image = np.zeros((96, 144, 3), dtype=np.uint8)
image[16:72, 20:62] = [31, 94, 210]
boxes = selective_search(image, mode="single", random_sort=False)
print(box_filter(boxes, min_size=20, topN=8))
```

第一个框可以覆盖整张图。坐标顺序为 `(左, 上, 右, 下)`，裁剪时不包含右边界和下边界。

## 参数

先用 `single` 看候选框能否覆盖目标。若有遗漏，再尝试 `fast`。使用 `quality` 前建议先测量耗时和内存占用。大图可用 `selective_search(image, mode="fast", n_jobs=1)` 每次处理一组分割。默认 `-1` 使用可用的工作进程，数量最多与独立颜色空间和尺度组合数相同。不同相似度组合复用初始分割和特征。表中的次数是策略组合数量。

| 模式 | 颜色空间 | 相似度组合 | 初始分割尺度 k | 运行次数 |
| --- | --- | --- | --- | ---: |
| `single` | HSV | CTSF | 100 | 1 |
| `fast` | HSV, Lab | CTSF, TSF | 50, 100 | 8 |
| `quality` | HSV, Lab, I, rgI, H | CTSF, TSF, F, S | 50, 100, 150, 300 | 80 |

C 比较颜色，T 比较纹理，S 优先合并较小区域，F 衡量合并后的区域是否紧密填充外接框。较大的 k 通常会产生较大的初始区域。

`random_sort=True` 会打乱候选框的优先级。设置 `topN` 后，排序会影响保留哪些框。复现实验时用默认的 `random_sort=False`。查看[参数说明和自定义策略](https://chenjiexu.github.io/selective_search/guide/)。

## 参考

\[1\] <a name="Uijlings"> [J. R. R. Uijlings et al., Selective Search for Object Recognition, IJCV, 2013](https://doi.org/10.1007/s11263-013-0620-5)<br>
\[2\] <a name="Felzenszwalb"> [Felzenszwalb, P. F. et al., Efficient Graph-based Image Segmentation, IJCV, 2004](https://doi.org/10.1023/B:VISI.0000022288.19776.77)<br>
\[3\] <a name='koen'> [Segmentation as Selective Search for Object Recognition](https://www.koen.me/research/selectivesearch/)<br>

[贡献指南](https://github.com/ChenjieXu/selective_search/blob/master/CONTRIBUTING.md) · [安全反馈](https://github.com/ChenjieXu/selective_search/blob/master/SECURITY.md) · [发布流程](https://github.com/ChenjieXu/selective_search/blob/master/RELEASING.md)
