"""pytest 配置：把各个 Part 目录加进 sys.path

仓库里的模块都是「按目录平铺」的（例如 Part0_Sort/Code1_BubbleSort.py），
而且不同 Part 里有同名文件（Code3_*.py 在多个目录都出现），
所以不能全局加 path，只能让每个测试文件自己插入所需目录。
这里只做公共的随机种子固定。
"""
import random

import pytest


@pytest.fixture(autouse=True)
def _fixed_seed():
    """每个测试前固定随机种子，保证失败可复现"""
    random.seed(20240601)
    yield
