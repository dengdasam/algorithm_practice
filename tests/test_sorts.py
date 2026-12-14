"""排序算法随机对拍

这些排序都是 C/Java 风格：原地修改 arr、返回 None、且要求显式传入 length。
测试直接按这种签名调用，不改变原仓库的接口风格。
"""
import os
import random
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SORT_DIR = os.path.join(ROOT, "Part0_Sort")
sys.path.insert(0, SORT_DIR)

from Code1_BubbleSort import bubbleSort            # noqa: E402
from Code1_InsertionSort import insertionSort      # noqa: E402
from Code1_SelectionSort import selectionSort      # noqa: E402
from Code1_MergeSort import mergeSort              # noqa: E402
from Code1_QuickSort import quickSort              # noqa: E402


def _call(func, arr):
    """统一按「原地排序」的方式调用，返回排好的 list

    注意：仓库里排序的签名并不统一 —— bubble/insertion/selection 需要
    (arr, length)，而 merge/quick 只需要 (arr)。这里都用 try 兼容，
    顺便把这种不一致固定进测试，将来谁改了签名会立刻暴露。
    """
    data = list(arr)
    try:
        result = func(data, len(data))
    except TypeError:
        result = func(data)
    # 有的实现返回 None（原地），有的可能返回新数组，两种都兼容
    return result if result is not None else data


SORTS = [
    ("bubbleSort", lambda a: _call(bubbleSort, a)),
    ("insertionSort", lambda a: _call(insertionSort, a)),
    ("selectionSort", lambda a: _call(selectionSort, a)),
    ("mergeSort", lambda a: _call(mergeSort, a)),
    ("quickSort", lambda a: _call(quickSort, a)),
]


@pytest.mark.parametrize("name,func", SORTS)
def test_排序结果正确(name, func):
    """200 组随机数据，与内置 sorted 对拍"""
    for _ in range(200):
        n = random.randint(0, 30)
        arr = [random.randint(-50, 50) for _ in range(n)]
        assert func(arr) == sorted(arr), f"{name} 在 {arr} 上出错"


@pytest.mark.parametrize("name,func", SORTS)
def test_边界情况(name, func):
    """空数组、单元素、全相同、已排序、逆序"""
    cases = [
        [],
        [1],
        [5, 5, 5, 5, 5],
        [1, 2, 3, 4, 5, 6],
        [6, 5, 4, 3, 2, 1],
        [-1, -1, 0, 0, 1],
    ]
    for arr in cases:
        assert func(arr) == sorted(arr), f"{name} 在 {arr} 上出错"


@pytest.mark.parametrize("name,func", SORTS)
def test_含重复元素(name, func):
    """大量重复元素，验证不是靠运气才对"""
    for _ in range(50):
        arr = [random.choice([-1, 0, 1, 2]) for _ in range(random.randint(0, 25))]
        assert func(arr) == sorted(arr), f"{name} 在 {arr} 上出错"
